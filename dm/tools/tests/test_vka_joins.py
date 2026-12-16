"""Replay overlapping buffer requests with the renderer's submission queue."""
from pathlib import Path
import subprocess
import tempfile
import unittest


VKA = Path(__file__).resolve().parents[2] / "gfx/vk_android"


class JoinQueue(unittest.TestCase):
    def test_adjacent_buffers(self):
        src = (VKA / "vka_mem.c").read_text()
        code = r"""
#include <assert.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>
#include "vka_place.h"
#define M (1ULL<<20)
#define VLOGQ(...) ((void)0)
#define VRED(...) ((void)0)
static pthread_mutex_t g_pmu = PTHREAD_MUTEX_INITIALIZER, g_pl = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t g_lzcv = PTHREAD_COND_INITIALIZER;
typedef struct { uintptr_t lo, hi; int refs, fd_alias; } seg_t;
"""
        code += src[src.index("typedef struct { uintptr_t *lo;"):src.index("static int place_ref(")]
        code += r"""
typedef struct { uint64_t id; int lazy; seglist segs; } pool_ent;
static pool_ent g_pool[2];
static int g_npool, g_nsg, idle, reject, calls, errors;
static seg_t g_sg[3];
static struct { uint64_t max_alloc; } V;
static uint64_t bytes, cap;
static uint64_t join_cap(void) { return cap; }
static int contiguous_segs_due(void) { return 0; }
static uint64_t mono_ns(void) { return 0; }
static void vka_up_flush(void) {}
static int vka_queue_idle(void) { return idle; }
static pthread_rwlock_t g_rw = PTHREAD_RWLOCK_INITIALIZER;
static int exported;
static void sg_insert(seg_t *s) {
    int i = 0;
    while (i < g_nsg && g_sg[i].lo < s->lo) i++;
    memmove(g_sg+i+1, g_sg+i, (g_nsg-i) * sizeof *g_sg);
    g_sg[i] = *s; g_nsg++;
}
"""
        finish = src[src.index("static void join_finish(", src.index("// The table and the pools' lists after a join")):src.index("// Joining parts on a driver without")]
        code += "\n".join(line for line in finish.splitlines() if "if (V.bda)" not in line)
        code += r"""
static int combine(int a, int b, int alias) {
    for (int i = a; i <= b; i++) assert(g_sg[i].fd_alias == alias);
    assert(idle && a < b && b < g_nsg);
    if (reject && b-a == 2) { errors++; return 0; }
    bytes += g_sg[b].hi - g_sg[a].lo;
    calls++;
    exported += alias;
    int count = b-a+1;
    seg_t s = g_sg[a], *old = malloc(count * sizeof *old);
    memcpy(old, g_sg+a, count * sizeof *old);
    s.hi = g_sg[b].hi;
    memmove(g_sg+a, g_sg+b+1, (g_nsg-b-1) * sizeof *g_sg);
    g_nsg -= count;
    join_finish(&s, old, count);
    return 1;
}
#define join(a,b) combine(a,b,0)
#define join_alias(a,b) combine(a,b,1)
"""
        code += src[src.index("enum { NJOIN"):src.index("static uint64_t join_cap(")]
        code += src[src.index("static int join_queue("):src.index("typedef struct { uint64_t gen; uintptr_t a, e;")]
        code += src[src.index("static uint64_t g_join_idle_ns;"):src.index("// The live memory pools (")]
        code += r"""
static void setup(uint64_t mid, uint64_t end) {
    assert(!g_njoin && !atomic_load(&g_join_n));
    g_npool = 1;
    static uintptr_t starts[4];
    starts[0] = 0; starts[1] = 16*M; starts[2] = mid;
    g_pool[0] = (pool_ent){1,1,{starts,3,4}};
    exported = 0;
    g_nsg = 3;
    g_sg[0] = (seg_t){0,16*M,1};
    g_sg[1] = (seg_t){16*M,mid,1};
    g_sg[2] = (seg_t){mid,end,1};
    cap = 256*M; V.max_alloc = 0;
    calls = errors = reject = bytes = 0;
    idle = 1;
}
static void run(void) {
    assert(join_queue(1, 1, 20*M, "first"));
    assert(join_queue(1, 20*M, 50*M, "second"));
    vka_mem_join_due();
}
int main(void) {
    // Joining the first two must keep exactly one reference to the shared tail.
    setup(32*M,64*M);
    uintptr_t tail[2] = {32*M};
    g_pool[g_npool++] = (pool_ent){2,1,{tail,1,2}}; g_sg[2].refs = 2;
    assert(join_queue(1, 1, 20*M, "prefix"));
    vka_mem_join_due();
    assert(g_pool[0].segs.n == 2 && sl_has(&g_pool[0].segs,0) && sl_has(&g_pool[0].segs,32*M));
    assert(g_sg[1].refs == 2 && g_pool[1].segs.n == 1 && tail[0] == 32*M);
    assert(join_queue(1, 20*M, 50*M, "shared"));
    vka_mem_join_due();
    assert(g_sg[0].refs == 2 && g_pool[0].segs.n == 1 && g_pool[1].segs.n == 1 && tail[0] == 0);
    // An in-progress placement may have grown its list before it had to release the lock.
    setup(32*M,64*M);
    seglist placing = {0}, retiring = {0};
    sl_work a, b;
    sl_begin(&a, &placing); sl_begin(&b, &retiring);
    sl_add(&placing, 16*M); sl_add(&placing, 32*M); sl_add(&placing, 90*M);
    sl_add(&retiring, 16*M);
    g_sg[1].refs = 3; g_sg[2].refs = 2;
    assert(join_queue(1, 1, 20*M, "shared"));
    vka_mem_join_due();
    assert(g_sg[0].refs == 3 && placing.n == 3 && sl_has(&placing, 0) && !sl_has(&placing, 16*M));
    assert(retiring.n == 1 && retiring.lo[0] == 0);
    sl_end(&a); assert(g_sl_work == &b && !b.next);
    sl_end(&b); assert(!g_sl_work);
    free(placing.lo); free(retiring.lo);
    for (int alias = 0; alias <= 1; alias++) {
        setup(32*M, 0x47c6000);
        for (int i = 0; i < 3; i++) g_sg[i].fd_alias = alias;
        assert(join_queue(1, 0x300, 0x136d300, "first"));
        assert(join_queue(1, 0x136d300, 0x47c5a00, "second"));
        idle = 0; vka_mem_join_due(); assert(!calls && g_njoin == 2);
        idle = 1; vka_mem_join_due();
        assert(calls == 1 && bytes == 0x47c6000 && g_nsg == 1);
        assert(exported == alias);
        setup(48*M, 0xd5b6000);
        for (int i = 0; i < 3; i++) g_sg[i].fd_alias = alias;
        assert(join_queue(1, 0x2900, 0x2ec4900, "first"));
        assert(join_queue(1, 0x2ec4900, 0xd5b5380, "second"));
        vka_mem_join_due();
        assert(calls == 1 && bytes == 0xd5b6000 && g_nsg == 1);
        assert(exported == alias);
    }
    setup(32*M,64*M); cap = 40*M; run();
    assert(calls == 1 && g_sg[0].hi == 32*M);
    setup(32*M,64*M); V.max_alloc = 40*M; run();
    assert(calls == 1 && g_sg[0].hi == 32*M);
    setup(32*M,64*M); reject = 1; run();
    assert(errors == 1 && calls == 2 && bytes == 96*M && g_nsg == 1);
    setup(32*M,64*M); g_sg[2].refs = 2; run();
    assert(calls == 2 && g_nsg == 1);
    setup(32*M,64*M); g_sg[2].fd_alias = 1; run();
    assert(calls == 1 && g_nsg == 2);
    setup(32*M,64*M); g_sg[2].lo++; run();
    assert(calls == 1 && g_nsg == 2);
    setup(32*M,64*M);
    assert(join_queue(1, 1, 20*M, "first"));
    assert(join_queue(2, 20*M, 50*M, "gone"));
    vka_mem_join_due();
    assert(calls == 1 && bytes == 32*M && !g_njoin);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / "joins"
            subprocess.run(["cc", "-std=gnu11", "-I", str(VKA), "-pthread",
                            "-fsanitize=address,undefined", "-x", "c", "-", "-o", str(exe)],
                           input=code, text=True, check=True)
            subprocess.run([str(exe)], check=True)
