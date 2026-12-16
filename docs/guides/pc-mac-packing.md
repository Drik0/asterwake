# Preparing a game on a PC or a Mac

Each game is prepared once: its code is rewritten for Android and its shaders are translated for Vulkan. The result is
the game's **pack**. A computer does this much faster than the phone: a Mac prepares Donkey Kong Bananza
(`040074A01BF12000`) in about 10-15 minutes. Back to the [guides](README.md).

## 1. Get the packer

Get this repository from [GitHub](https://github.com/Link-248/asterwake) (clone it, or download it). The packer is in its `scripts` folder:

- **Windows:** `scripts\bananative.bat`. New and not yet tested on a real PC — please report how it goes.
- **Mac:** `scripts/bananative.command`. Tested.

## 2. First start

Double-click the packer (or run it in a terminal). The first time, it asks for a folder for its tools and installs them
there by itself: Python, the shader tools and the .NET runtime, about 400 MB. The drive with your dumps is a good
place. If you already have a working environment, it uses that one. Later starts open the window right away.

## 3. Prepare the game

1. In the window, pick your game: **.nup file…** or **Dump folder…** (the folder with `base/`). The window shows what
   it found and checks its tools.
2. Click **Prepare**. The progress bar follows the code rewrite, the shader split and the shader build. **Stop** ends
   it; the next run goes on from where it stopped.
3. When it is done, the pack is in `<title ID>-work/android-pack` next to the game folder, for example
   `Switch2/040074A01BF12000-work/android-pack` (about 250-400 MB). **Show pack** opens it.

The same from the command line:

```sh
scripts/bananative.command pack /path/to/Switch2/DonkeyKongBananza     # Mac
scripts\bananative.bat pack D:\Switch2\DonkeyKongBananza               # Windows
```

## 4. Get the pack onto the phone

Copy the game folder to the phone as well (the app reads the game from it), for example to `Switch2/DonkeyKongBananza`.
Then either:

- **Copy the pack beside the game:** copy `android-pack` to the phone as
  `Switch2/040074A01BF12000-work/android-pack`, next to the game folder. Only `android-pack`: the rest of the `-work`
  folder stays on the computer. Then, in the app, tap **Add game** and pick the game folder: the app finds the pack and
  the game is ready to play.
- **Or import it:** copy the `android-pack` folder anywhere on the phone. In the app, tap **Add game** and pick the
  game folder. The app asks **Prepare …?**: tap **Import pack…** › **A pack folder (with pack.tsv and shaders/)** and
  pick the folder. The app copies the pack into its own storage, so you can delete the copied folder afterwards.

For a game that is already on the list, the game's ⋯ button › **Import pack…** does the same. **A .zip file (made by
Export pack…)** takes a pack exported from another phone ([Packs and app updates](packs-and-updates.md)).

The app also offers **Use an existing pack…** in the same question: it uses a pack folder where it is, without copying.

## Play from an NXFormat archive on Android

**Performance** and **Storage · NX** show a suggestion for an eligible NUP. The app checks compression in
the active version’s game data without decoding any assets. When a compressed file expands to at least 64 MiB,
the default NUP reader can write it to a temporary file. NX may help with small reads from that file.
Original uncompressed data is already directly readable. The suggestion never converts a game or changes its source.
It does not measure load times, frame rate or RAM.

Switching tabs on the same game reuses the result. Asterwake remembers the assessment across restarts.
Reopening the game page checks the original archive header, pack version and build details. For on-disk
games it also checks neighboring archive names, sizes and modification times in case an update changed.
If those inputs change, Asterwake checks the index again. Playback still validates the selected files independently.

For a prepared single-program game copied into the app, open **Storage · NX → Convert to NX on this device**.
**This replaces the original NUP in app storage.** Asterwake checks the converted game against the source before
deleting the NUP. It keeps the prepared pack, saves and a small index for rebuilding the NUP. Keep the app open
and leave room for both files temporarily. The final size depends on the game. NX playback may stutter.

Use **Convert back to NUP** to rebuild and verify the NUP before the app deletes the NX and its index.
The game files are checked by hash. Compression and layout can change, so keep a separate backup if you need
the exact original container. Convert back before preparing the game again. Replacement requires a complete
pack and a single self-contained NUP without add-ons or separate updates.

A file opened in place or chosen with the Android file picker stays under your control. If both formats are
available, **Original format** and **NX** select the playback source. For older app conversions, **Keep only NX**
checks the existing archive before removing the app’s NUP copy. For an external original, follow the prompt
to move it yourself after verification. To return to an external NUP, put the original back in place and
select **Remove NX selection**. Asterwake checks it before removing its own NX copy.

On a computer, convert the NUP with
[NXConvert](https://github.com/fab918/nxformat/releases):

```sh
nxconvert pack-nup Game.nup Game.nx --platform switch2 --no-trail
```

Keep the original game on its existing card. Open **Storage → Game data source → Choose NX archive…** and select
the converted file. Asterwake checks the version, module build IDs, and any game-specific RomFS markers before it
uses the archive. At launch the
game reads RomFS directly from NX. The compiled pack, saves, and any add-ons linked from the original game still
use the card's existing paths. Keep the original available. **Prepare again** uses the original game files
if the pack needs rebuilding. Archives need materialized RomFS
and ExeFS paths, as made by `pack-nup` or `pack-tree`.

## Import an NXFormat archive

To use your own decrypted `.nx` archive, install the NXConvert CLI (1.0.4 or later) and put `nxconvert` on your PATH.
Keep enough free space for the extracted game. [NXConvert releases](https://github.com/fab918/nxformat/releases)

```sh
python3 scripts/import_nx.py /path/to/Game.nx /path/to/Game
```

Use a new output folder. An archive with several applications produces one dump folder for each application under it.
Select the resulting dump in the desktop packer, or copy it to the phone and select it in **Add game**.

## If it fails

- The window's log and its tool check say what is missing. `scripts/bananative.command check` (or
  `scripts\bananative.bat check`) checks the tools again.
- Open an issue as described in [Troubleshooting](troubleshooting.md), with the packer's log.
