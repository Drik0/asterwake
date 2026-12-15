// Compiled inside the pinned NUP importer. Keep just the original index and
// package metadata alongside NX. Rebuild extents by digest, including files
// shadowed by updates. Never extract paths supplied by the game.
use super::*;

pub(crate) fn convert(
    nup: &Path, nx: &Path, index: &Path, restore: bool, limits: &ImportLimits, options: &WriterOptions,
) -> Result<(), WriterError> {
    if restore {
        rebuild(index, nx, nup, limits, options)?;
    }
    // Verify both actual payloads (not just the two manifests) before the
    // caller can commit either direction. Never allow skipped add-ons here.
    check_nup(nup, nx, false, limits, options)?;
    if !restore {
        let mut input = File::open(nup)?;
        let (toc, _) = read_toc(&mut input, limits)?;
        let available = crate::recipe::archive_digests(nx, options)?;
        if toc.files.iter().any(|f| !available.contains(&(f.size, f.sha256))) {
            return Err(bad("NX cannot restore every NUP file"));
        }
        let mut out = File::create_new(index)?;
        let mut header = [0u8; SUPERBLOCK];
        input.rewind()?;
        input.read_exact(&mut header)?;
        let end = u64_at(&header, 8) + u64_at(&header, 16);
        input.rewind()?;
        copy_exact(&mut input, &mut out, end)?;
        for p in &toc.packages {
            input.seek(SeekFrom::Start(p.meta_offset))?;
            copy_exact(&mut input, &mut out, p.meta_size as u64)?;
        }
        out.sync_all()?;
    }
    cancelled(&options.cancellation)
}

fn copy_exact(input: &mut File, output: &mut File, size: u64) -> Result<(), WriterError> {
    if io::copy(&mut input.take(size), output)? != size {
        return Err(bad("Incomplete NUP metadata"));
    }
    Ok(())
}

fn rebuild(
    index: &Path, nx: &Path, output: &Path, limits: &ImportLimits, options: &WriterOptions,
) -> Result<(), WriterError> {
    let mut input = File::open(index)?;
    let mut header = [0u8; SUPERBLOCK];
    input.read_exact(&mut header)?;
    // Validate against the recorded original length, without a sparse file.
    let (toc, _) = read_toc_with_length(&mut input, limits, u64_at(&header, 64))?;
    input.rewind()?;
    let mut prefix = vec![0; u64_at(&header, 8) as usize + u64_at(&header, 16) as usize];
    input.read_exact(&mut prefix)?;
    let table = &mut prefix[u64_at(&header, 8) as usize..];
    let mut out = File::create_new(output)?;
    let blob = (u64_at(&header, 8) + table.len() as u64 + 15) & !15;
    out.seek(SeekFrom::Start(blob))?;
    for (i, p) in toc.packages.iter().enumerate() {
        // Even a zero-length metadata range must point inside the rebuilt file.
        let at = 0x30 + i * PACKAGE + 32;
        table[at..at + 8].copy_from_slice(&out.stream_position()?.to_le_bytes());
        copy_exact(&mut input, &mut out, p.meta_size as u64)?;
    }
    if input.stream_position()? != input.metadata()?.len() {
        return Err(bad("Unexpected NUP index data"));
    }

    let known = crate::recipe::archive_files(nx, options)?;
    let mut archive = File::open(nx)?;
    let mut decoder = zstd::bulk::Decompressor::new()?;
    decoder.set_parameter(zstd::zstd_safe::DParameter::WindowLogMax(20))?;
    let mut stored = Vec::new();
    let mut logical = Vec::new();
    let mut seen = BTreeMap::new();
    let start = 0x30 + toc.packages.len() * PACKAGE + toc.dirs.len() * DIRECTORY;
    options.progress.add_total(toc.files.iter().map(|f| f.size).sum());
    for (i, f) in toc.files.iter().enumerate() {
        cancelled(&options.cancellation)?;
        if f.size == 0 { continue; }
        let key = (f.size, f.sha256);
        let (offset, size, codec) = if let Some(extent) = seen.get(&key) {
            *extent
        } else {
            let file = known.get(&key).ok_or_else(|| bad("Missing NUP file in NX"))?;
            let offset = (out.stream_position()? + 15) & !15;
            out.seek(SeekFrom::Start(offset))?;
            let mut stream = |dest: &mut dyn Write| -> Result<(), WriterError> {
                for b in &file.blocks {
                    cancelled(&options.cancellation)?;
                    archive.seek(SeekFrom::Start(b.offset))?;
                    stored.resize(b.stored_size as usize, 0);
                    archive.read_exact(&mut stored)?;
                    match b.codec {
                        0 if b.stored_size == b.logical_size => dest.write_all(&stored)?,
                        1 => {
                            logical.resize(b.logical_size as usize, 0);
                            if decoder.decompress_to_buffer(&stored, &mut logical[..])? != logical.len() {
                                return Err(bad("NX block size mismatch"));
                            }
                            dest.write_all(&logical)?;
                        }
                        _ => return Err(bad("Invalid NX block")),
                    }
                }
                Ok(())
            };
            if f.codec == 1 {
                let mut encoder = zstd::stream::write::Encoder::new(&mut out, 3)?;
                encoder.set_pledged_src_size(Some(f.size))?;
                stream(&mut encoder)?;
                encoder.finish()?;
            } else {
                stream(&mut out)?;
            }
            let extent = (offset, out.stream_position()? - offset, f.codec);
            seen.insert(key, extent);
            extent
        };
        let at = start + i * FILE;
        table[at+16..at+24].copy_from_slice(&offset.to_le_bytes());
        table[at+24..at+32].copy_from_slice(&size.to_le_bytes());
        table[at+64] = codec;
        options.progress.add_done(f.size);
    }
    let digest = crate::hash::sha256(table);
    prefix[24..56].copy_from_slice(&digest);
    prefix[56..64].copy_from_slice(&blob.to_le_bytes());
    prefix[64..72].copy_from_slice(&out.stream_position()?.to_le_bytes());
    out.rewind()?;
    out.write_all(&prefix)?;
    out.sync_all()?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::import::synthetic_nup::{addon, base, build, update, Node};

    const APP: u64 = 0x0400_0000_0000_1000;

    #[test]
    fn round_trip() {
        for compressed in [false, true] {
            let dir = std::env::temp_dir().join(format!("aw-restore-{}-{compressed}", std::process::id()));
            fs::create_dir(&dir).unwrap();
            let nup = dir.join("game.nup");
            let nx = dir.join("game.nx");
            let index = dir.join("game.nx.index");
            let mut game = base(APP);
            let files = game.romfs.as_mut().unwrap();
            files.push(Node::File("empty", vec![]));
            files.push(Node::File("repeat", vec![7; 5000]));
            files.push(Node::File("big", vec![8; 3 << 20]));
            let mut patch = update(APP, 65536, 0);
            patch.meta.clear();
            let mut original = build(&[game, patch], compressed);
            // Valid empty metadata at EOF. Repacking shortens this container.
            original.extend_from_slice(&[0; 65536]);
            let end = (original.len() as u64).to_le_bytes();
            original[64..72].copy_from_slice(&end);
            let offset = SUPERBLOCK + 0x30 + PACKAGE + 32;
            original[offset..offset + 8].copy_from_slice(&end);
            let toc_end = SUPERBLOCK + u64_at(&original, 16) as usize;
            let digest = crate::hash::sha256(&original[SUPERBLOCK..toc_end]);
            original[24..56].copy_from_slice(&digest);
            fs::write(&nup, &original).unwrap();
            let run = |cmd: &str, extra: &[&str]| {
                let mut args = vec![cmd.into(), nup.display().to_string(), nx.display().to_string()];
                if matches!(cmd, "restore-nup" | "index-nup") { args.push(index.display().to_string()); }
                args.extend(extra.iter().map(|s| s.to_string()));
                args.push("--frontend".into());
                crate::cli::run(args, None, Some(Default::default()))
            };
            run("pack-nup", &["--platform", "switch2", "--no-trail", "--skip-dlc"]).unwrap();
            run("index-nup", &[]).unwrap();
            assert!(index.metadata().unwrap().len() < 64 * 1024);
            assert!(run("restore-nup", &[]).is_err()); // never overwrite
            assert_eq!(fs::read(&nup).unwrap(), original);
            fs::remove_file(&nup).unwrap();
            run("restore-nup", &[]).unwrap();
            run("check-nup", &[]).unwrap();
            assert!(nup.metadata().unwrap().len() < original.len() as u64);

            let mut bad_index = fs::read(&index).unwrap();
            bad_index[SUPERBLOCK + 5] ^= 1;
            fs::write(&index, bad_index).unwrap();
            fs::remove_file(&nup).unwrap();
            assert!(run("restore-nup", &[]).is_err());
            assert!(nx.is_file());
            fs::remove_file(&index).unwrap();
            fs::write(&nup, build(&[base(APP), update(APP, 65536, 0), addon(APP)], compressed)).unwrap();
            assert!(run("index-nup", &[]).is_err());
            assert!(!index.exists());
            fs::remove_dir_all(&dir).unwrap();
        }
    }
}
