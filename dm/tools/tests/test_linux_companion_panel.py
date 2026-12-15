"""The companion page on a leased second panel on Linux (linux/host/companion_panel.c, drmlease.c): built with the C compiler and run against a panel
in memory (NX_COMPANION_PANEL_TEST) and stand-ins of the host's companion functions (linux/host/test/companion_panel_test.c). Checked: the package is
opened for the panel's upright size and the game's title once the host stops answering "not yet", the runtime is ticked and told at the end that the
page is not shown, the page is on the panel turned by its orientation (the AYN Thor's bottom panel, 1080x1240, Right Side Up), a page the runtime
clears leaves the panel black and a later page is drawn, a page of another shape is fitted and centred with black around it, and touches that wait
reach the runtime one press or release a tick at the page's pixels. A drag of 62 positions that waits keeps its press, its last position and its
release, and the tap after it arrives whole. Of more taps than can wait, whole taps arrive. The touchscreen going away gives one release when the finger was
down and none when it was up, also with every slot of the queue taken. Skipped where there is no Linux, no cc, or no libdrm, wayland-client and SDL3 for pkg-config."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HOST = REPO / 'linux/host'
DEPS = ['libdrm', 'wayland-client', 'sdl3']


def can_build():
    if not (sys.platform.startswith('linux') and shutil.which('cc') and shutil.which('pkg-config')): return False
    return subprocess.run(['pkg-config', '--exists', *DEPS]).returncode == 0


@unittest.skipUnless(can_build(), 'needs Linux, a C compiler and pkg-config with libdrm, wayland-client and sdl3')
class CompanionPanel(unittest.TestCase):
    def test_panel(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = os.path.join(tmp, 'companion_panel_test')
            Path(tmp, 'game_profile.h').write_text('#define DM_GAME_ID "010093801237C000"\n')   # the host build's generated profile header
            dslease = REPO / 'linux/third_party/dslease'
            sources = [HOST / 'test/companion_panel_test.c', HOST / 'companion_panel.c', HOST / 'drmlease.c',
                       *sorted(p for p in (dslease / 'src').glob('*.c') if p.name != 'dsl_vulkan.c'), dslease / 'protocol/drm-lease-v1-protocol.c']
            includes = [tmp, HOST, REPO / 'dm/host', dslease / 'include', dslease / 'protocol', REPO / 'dm/third_party']
            deps = subprocess.run(['pkg-config', '--cflags', '--libs', *DEPS], capture_output=True, text=True, check=True).stdout.split()
            cmd = [  # _GNU_SOURCE as the host build (linux/host/CMakeLists.txt): pthread_setname_np
                   'cc', '-std=gnu11', '-D_GNU_SOURCE', '-O1', '-Wall', '-Werror', '-Wno-unused-function', '-include', 'game_profile.h', '-o', exe,
                   *map(str, sources), *[f'-I{i}' for i in includes], *deps, '-ldl', '-lpthread', '-lm']
            subprocess.run(cmd, check=True)
            run = subprocess.run([exe, os.path.join(tmp, 'panel.png')], capture_output=True, text=True, timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn('companion_panel: ok', run.stdout)


if __name__ == '__main__':
    unittest.main()
