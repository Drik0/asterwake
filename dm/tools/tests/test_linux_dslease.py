"""dslease (linux/third_party/dslease), the leased-panel library of the aarch64 Linux host: its tests that need no hardware, built with its own Makefile
in a copy of the folder and run. rotate_test: a picture turned for each panel orientation. touch_test: a press and a release that arrive in one read are
two changes. revoke_test: a lease that ends keeps its fd while a panel waits for a flip, and the wait ends on an fd that is hung up or closed. Skipped
where there is no Linux, C compiler, make, or libdrm and wayland-client for pkg-config."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DSLEASE = Path(__file__).resolve().parents[3] / 'linux/third_party/dslease'
TESTS = ['rotate_test', 'touch_test', 'revoke_test']


def can_build():
    if not (sys.platform.startswith('linux') and all(shutil.which(tool) for tool in ('cc', 'make', 'pkg-config'))): return False
    return subprocess.run(['pkg-config', '--exists', 'libdrm', 'wayland-client']).returncode == 0


@unittest.skipUnless(can_build(), 'needs Linux, a C compiler, make and pkg-config with libdrm and wayland-client')
class Dslease(unittest.TestCase):
    def test_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'dslease'
            shutil.copytree(DSLEASE, tree)
            subprocess.run(['make', '-s', *[f'tests/{t}' for t in TESTS]], cwd=tree, check=True)
            for t in TESTS:
                run = subprocess.run([str(tree / 'tests' / t)], capture_output=True, text=True, timeout=60)
                self.assertEqual(run.returncode, 0, f'{t}: {run.stdout}{run.stderr}')


if __name__ == '__main__':
    unittest.main()
