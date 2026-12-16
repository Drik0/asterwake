"""Exercise the pool move and its recovery with allocation and extent failures."""
import subprocess
import tempfile
import unittest
from pathlib import Path


VKA = Path(__file__).resolve().parents[2] / "gfx/vk_android"


class FileBack(unittest.TestCase):
    def test_copy_over_split_pools(self):
        src = (VKA / "vka_mem.c").read_text()
        hdr = (VKA / "vka_fileback.h").read_text()
        code = r"""
#include "vka_fbcopy.h"
#include <assert.h>
#include <string.h>
static int g_fbmu, g_fb_fd, calls, release_tail, resident;
static uint64_t cleared;
#define pthread_mutex_lock(m) assert(!(*(m))++)
#define pthread_mutex_unlock(m) assert((*(m))-- == 1)
#define mono_ns() 0
#define fr_report() ((void)0)
#define mincore(a,n,v) (assert(!g_fbmu), memset(v, resident, (n)/VKFB_PG), 0)
static void release_pieces(void);
static int vkfb_unwrite(int fd, uint64_t off, uint64_t n) {
    assert(!g_fbmu && !(off % VKFB_PG) && !(n % VKFB_PG));
    uint64_t mask = ((1ULL << (n/VKFB_PG)) - 1) << (off/VKFB_PG);
    assert(!(mask & cleared));
    cleared |= mask;
    calls++;
    if (release_tail) release_pieces();
    return 0;
}
"""
        a = hdr.index("typedef struct { uintptr_t lo, hi; uint64_t off; } vkfb_piece;")
        code += hdr[a:hdr.index("} vkfb_tab;", a)] + "} vkfb_tab;\nstatic vkfb_tab g_fb;\n"
        code += "static void release_pieces(void) { g_fb.n = 0; }\n"
        a = hdr.index("static inline uint64_t vkfb_fresh(")
        code += hdr[a:hdr.index("\n}", a) + 2]
        a = src.index("enum { FR_MIN =")
        code += src[a:src.index("static void fr_report(", a)]
        code += src[src.index("static void fb_fresh("):src.index("static void *fresh_memcpy(")]
        code += r"""
int main(void) {
    const size_t p = VKFB_PG;
    vkfb_piece parts[] = {{p, 9*p, 32*p}, {9*p, 17*p, 0}, {20*p, 28*p, 16*p}};
    g_fb.p = parts;
    g_fb.n = 3;
    // Whole pages only, with adjacent pieces, an unmapped gap and unrelated file offsets.
    fb_fresh(p+1, 64*p, 27*p-2);
    assert(calls == 3 && cleared == 0xfe007f00ffULL);
    assert(g_fr.n == 1 && g_fr.fresh == 22*p && !g_fbmu);
    cleared = calls = 0;
    fb_fresh(17*p, 64*p, 3*p);
    assert(!calls && g_fr.n == 1);
    fb_fresh(9*p, 10*p, 8*p);
    assert(!calls && !g_fbmu);
    fb_fresh(9*p, 64*p, 13*p);
    assert(calls == 1 && cleared == 255 && g_fr.runs.bytes == 2*p);
    cleared = calls = 0;
    resident = 1;
    fb_fresh(p, 64*p, 27*p);
    assert(!calls && !g_fbmu);
    resident = 0;
    release_tail = 1;
    fb_fresh(p, 64*p, 27*p);
    assert(calls == 1 && cleared == 0xff00000000ULL && !g_fbmu);
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "copy"
            subprocess.run(["cc", "-std=gnu11", "-fsanitize=address,undefined", "-Werror",
                            "-I", str(VKA), "-x", "c", "-", "-o", exe], input=code, text=True, check=True)
            subprocess.run([exe], check=True, timeout=10)

    def test_failed_move_preserves_original_bytes(self):
        src = (VKA / "vka_mem.c").read_text()
        hdr = (VKA / "vka_fileback.h").read_text()
        # Simulate two pages and one reserved extent. Use the production recovery
        # path and extent walker, including the final replacement of guest bytes.
        code = r"""
#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/types.h>
#include <unistd.h>
#ifndef SEEK_DATA
#define SEEK_DATA 3
#define SEEK_HOLE 4
#endif
enum { VKFB_PG = 4096, MAXRUN = 1 };
typedef struct { uintptr_t lo, hi; int prot; } vkfb_run, prun;
static unsigned char arena[2 * VKFB_PG];
static int punched, moves, temp, lookup_error, mapped, table_fail, held, g_pl, g_fbmu;
static int allocations;
static void *grow(void *p, size_t n) { return table_fail ? NULL : realloc(p, n); }
static struct { int pools, moved, kept, fails, gone, cut, back, back_fails; } g_fbs;
#define realloc grow
static int fail_move, fail_anon, fail_file;
static void *vkfb_mmap(void *a, size_t n, int flags, int fd, uint64_t off) {
    if (!a) {
        if (fd >= 0 && !mapped) { errno = ENOMEM; return MAP_FAILED; }
        temp++;
        return calloc(1, n);
    }
    if (fd >= 0) assert(!temp);
    if (fd >= 0 ? fail_file : fail_anon) { errno = ENOMEM; return MAP_FAILED; }
    return a;
}
#define munmap(t,n) (temp--, free(t))
#define vkfb_zero_page(a) 0
static off_t extent(int fd, off_t at, int op) {
    if (op == SEEK_HOLE) return VKFB_PG;
    if (!mapped || at >= VKFB_PG) { errno = lookup_error ? lookup_error : ENXIO; return -1; }
    return 0;
}
#define lseek extent
static void *vkfb_mremap_to(void *t, size_t n, uintptr_t lo) {
    if (fail_move) { errno = ENOMEM; return MAP_FAILED; }
    memcpy((void *)lo, t, n);
    munmap(t, n);
    moves++;
    return (void *)lo;
}
#define vkfb_mapped(lo,n) 0
#define vkfb_touched(pm,a,k,tb) memset(tb,1,k)
#define VKFB_DROP (64 << 20)
#define vkfb_drop(...) ((void)0)
"""
        start = hdr.index("static inline int vkfb_move(")
        code += hdr[start:hdr.index("// The copies in the file", start)]
        start = hdr.index("static inline int vkfb_to_file(")
        code += hdr[start:hdr.index("\n}", start) + 2]
        start = hdr.index("static inline int vkfb_to_anon(")
        code += hdr[start:hdr.index("\n}", start) + 2]
        start = hdr.index("typedef struct { uintptr_t lo, hi; uint64_t off; } vkfb_piece;")
        code += hdr[start:hdr.index("\n}", hdr.index("static inline int vkfb_take(", start)) + 2]
        code += r"""
static vkfb_tab g_fb, g_fbk;
#define vkfb_alloc(...) (allocations++,0)
#define pthread_mutex_lock(m) assert(!(*(m))++)
#define pthread_mutex_unlock(m) assert((*(m))-- == 1)
#define nvn_dirty_hold(a,n) (held = 1)
#define nvn_dirty_unhold() (held = 0)
#define fb_runs(l,h,p,np,rr,nr) (*(np)=*(nr)=1,rr[0]=(vkfb_run){l,h},1)
#define fb_keep(n,a) 0
#define swap_begin(a,b) ((void)0)
#define prot_readonly(a,b) ((void)0)
#define prot_apply(a,b) ((void)0)
#define sw_mprotect(a,b,c) ((void)0)
#define plat_mem_name_guest(a,b) ((void)0)
#define swap_end_ok(a) ((void)0)
#define swap_end() ((void)0)
#define g_fb_pm -1
#define vkfb_mark(...) assert(g_pl && g_fbmu && !g_fb.reserved)
#define atomic_store(a,b) ((void)0)
#define atomic_fetch_add(a,b) 0
#define rk_on() 0
#define vkfb_punch(...) (punched++)
#define fb_line(...) ((void)0)
#define VRED(...) ((void)0)
#define VLOGQ(...) ((void)0)
static void run(void) {
    uintptr_t lo = (uintptr_t)arena, hi = lo + sizeof arena;
    size_t size = sizeof arena;
    const void *mem = arena;
    int g_fb_fd = 1, placed = 0, over = 0, kind = 2;
    g_pl = g_fbmu = 1;
    punched = moves = 0;
"""
        a = src.index("    int no_slot = ", src.index("void dm_gfx_pool_fileback("))
        code += src[a:src.index("    if (!r) sync_file_range", a)]
        code += r"""
    assert(!temp && !held && !g_pl && !g_fbmu);
}
static int g_fb_fd = 1, deny_malloc;
#define atomic_load_explicit(...) g_fb.n
#define mono_ns() 0
#define malloc(n) (deny_malloc ? NULL : malloc(n))
#undef vkfb_mark
#define vkfb_mark(...) assert(g_fbmu)
"""
        a = src.index("static int fb_take(")
        code += src[a:src.index("\n}", src.index("static void fb_gone(", a)) + 2]
        code += r"""
int main(void) {
    memset(arena, 0xac, sizeof arena);
    run();  // staging allocation failed before any data reached the file
    for (int i = 0; i < sizeof arena; i++) assert(arena[i] == 0xac);
    assert(!moves && punched == 1);
    assert(!g_fb.n && !g_fb.reserved);
    free(g_fb.p);
    g_fb = (vkfb_tab){0};
    table_fail = mapped = 1;
    run();  // table full, no file or mapping work
    assert(!g_pl && !g_fbmu && !g_fb.n && !g_fb.reserved && !punched);
    assert(allocations == 1 && arena[0] == 0xac);
    table_fail = 0;
    fail_move = fail_anon = fail_file = 1;
    run();  // the guest range could not be restored, preserve the only file copy
    assert(!punched && !g_fb.n && !g_fb.reserved);
    fail_anon = 0;
    run();  // anonymous recovery succeeded
    assert(punched == 1 && !g_fb.n && arena[VKFB_PG] == 0xac);
    fail_anon = 1;
    fail_file = 0;
    run();  // staging has been freed, direct file mapping succeeds
    assert(g_fb.n == 1 && !g_fb.reserved && !punched);
    // A release splits a different piece while the last slot is reserved.
    g_fb.cap = 2;
    g_fb.reserved = 1;
    vkfb_piece cut;
    uintptr_t lo = (uintptr_t)arena;
    uintptr_t end;
    assert(vkfb_take(&g_fb, lo + 1024, lo + 2048, 0, &cut, &end) == 1);
    assert(g_fb.n == 2 && g_fb.cap >= 3 && g_fb.p[1].off == 2048);
    free(g_fb.p);
    vkfb_run rr = {lo, lo + sizeof arena};
    uint64_t copied; int lost;
    lookup_error = EIO;  // extent lookup failed after the first page
    assert(vkfb_to_anon(1, 0, lo, sizeof arena, &rr, 1, &copied, &lost) == -EIO);
    assert(!moves && !temp && arena[VKFB_PG] == 0xac);
    lookup_error = 0;
    assert(vkfb_to_anon(1, 0, lo, sizeof arena, &rr, 1, &copied, &lost) == -ENOMEM);
    assert(lost == 0 && !temp);  // direct mapping kept the range file-backed
    fail_file = 1;
    assert(vkfb_to_anon(1, 0, lo, sizeof arena, &rr, 1, &copied, &lost) == -ENOMEM);
    assert(lost < 0 && !temp);
    fail_move = fail_anon = fail_file = 0;  // valid trailing hole
    memset(arena + VKFB_PG, 0, VKFB_PG);
    assert(!vkfb_to_anon(1, 0, lo, sizeof arena, &rr, 1, &copied, &lost));
    assert(moves == 1 && !temp && copied == VKFB_PG);
    for (int i = 0; i < sizeof arena; i++) assert(arena[i] == (i < VKFB_PG ? 0xac : 0));

    // The old file has a hole in page two. A release under pressure must
    // forget both pages before the guest reuses the same addresses.
    g_fb = (vkfb_tab){0};
    assert(vkfb_tab_add(&g_fb, lo, lo + sizeof arena, 0));
    deny_malloc = table_fail = 1;
    fb_gone(lo, lo + sizeof arena, 0);
    deny_malloc = table_fail = 0;
    memset(arena, 0x73, sizeof arena);
    fb_gone(lo, lo + sizeof arena, 1);
    assert(arena[VKFB_PG] == 0x73);
    assert(g_fb.n == 0 && !g_pl && !g_fbmu);

    // A partial restore needs room for two live ends and the rollback entry.
    assert(vkfb_tab_add(&g_fb, lo, lo + 3 * VKFB_PG, 0));
    g_fb.cap = 2;
    table_fail = 1;
    fb_gone(lo + VKFB_PG, lo + 2 * VKFB_PG, 1);
    assert(g_fb.n == 1 && !g_fb.reserved && g_fb.p[0].hi == lo + 3 * VKFB_PG);
    assert(g_fbs.back_fails == 1);
    // An irreversible release must remove the middle even during allocation failure.
    g_fb.reserved = 1;
    assert(vkfb_take(&g_fb, lo + VKFB_PG, lo + 2 * VKFB_PG, 0, &cut, &end) == 1);
    assert(g_fb.n == 1 && g_fb.reserved == 1 && g_fb.p[0].hi == lo + VKFB_PG);
    assert(cut.off == VKFB_PG && cut.hi == lo + 2 * VKFB_PG && end == lo + 3 * VKFB_PG);
    assert(!vkfb_overlaps(&g_fb, lo + VKFB_PG, lo + 2 * VKFB_PG));
    assert(vkfb_overlaps(&g_fb, lo + 2 * VKFB_PG, lo + 3 * VKFB_PG));
    assert(!vkfb_overlaps(&g_fb, lo + 3 * VKFB_PG, lo + 4 * VKFB_PG));
    g_fb.reserved = 0;
    // Restore failed after detaching. Leave the file entry for the next release.
    lookup_error = EIO;
    fail_move = fail_anon = 1;
    fb_gone(lo, lo + VKFB_PG, 1);
    assert(g_fb.n == 1 && !g_fb.reserved && g_fb.p[0].lo == lo && g_fb.p[0].off == 0);
    assert(g_fbs.back_fails == 2 && !g_pl && !g_fbmu && !temp);
    fb_gone(lo, lo + VKFB_PG, 0);
    assert(!g_fb.n && !g_fb.reserved);
    // A placement can span more than the former fixed list of 16 pieces.
    table_fail = 0;
    for (int i = 0; i < 24; i++) assert(vkfb_tab_add(&g_fb, lo+i*VKFB_PG, lo+(i+1)*VKFB_PG, i*VKFB_PG));
    punched = 0;
    deny_malloc = table_fail = 1;
    fb_placed(lo, lo + 24 * VKFB_PG);
    assert(!g_fb.n && punched == 24 && !g_fbmu);
    free(g_fb.p);
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            src_file = Path(tmp) / "fileback.c"
            src_file.write_text(code)
            exe = src_file.with_suffix("")
            subprocess.run(["cc", "-std=gnu11", "-fsanitize=address,undefined", "-Werror",
                            str(src_file), "-o", exe], check=True)
            subprocess.run([exe], check=True, timeout=10)
