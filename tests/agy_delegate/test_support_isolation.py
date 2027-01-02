"""試験の隔離の支援（no_child_processes・baseline の書き先の確認）の自己検査: UT-TD-607-managed-27。

TC ではない（対象 module を使わないので 2a でも通る）。起動の検査は害の無い起動（true）だけを実際に呼ぶ。
"""

import os
import subprocess
import sys
import types
import unittest

from tests.agy_delegate.managed_support import CHILD_PROCESS_TARGETS, REAL_LAUNCHERS, no_child_processes
from tests.agy_delegate.private_home import REAL_GETPWUID, PrivateHomeCase

PROBE = "tests_agy_delegate_probe"
Popen = subprocess.Popen


class ChildProcessGuardTest(unittest.TestCase):
    def test_launches_are_caught(self):
        """UT-TC-607-managed-27a: subprocess（import 時に束縛した Popen を含む）・os.system・os.popen・posix_spawn を捕らえる。"""
        launches = {"subprocess.run": lambda: subprocess.run(["true"], check=False),
                    "bound Popen": lambda: Popen(["true"]), "os.system": lambda: os.system("true"),
                    "os.popen": lambda: os.popen("true"),
                    "os.posix_spawn": lambda: os.posix_spawn("/bin/true", ["true"], dict(os.environ))}
        with no_child_processes(PROBE):
            for name, launch in launches.items():
                with self.subTest(launch=name), self.assertRaisesRegex(AssertionError, "child_process_launched"):
                    launch()
            replaced = [name for name in CHILD_PROCESS_TARGETS if hasattr(os, name)
                        and any(getattr(os, name) is real for real in REAL_LAUNCHERS)]
        self.assertEqual(replaced, [], "fork・exec* 等が差し替わっていない")

    def test_launchers_bound_at_import_are_refused(self):
        """UT-TC-607-managed-27b: import 時に名前で束縛した起動 API（from os import system 等）は、入る前に失敗にする。"""
        for name, value in (("system", os.system), ("forkpty", os.forkpty), ("execv", os.execv)):
            with self.subTest(name=name):
                module = types.ModuleType(f"{PROBE}.bound")
                setattr(module, name, value)
                sys.modules[module.__name__] = module
                self.addCleanup(sys.modules.pop, module.__name__, None)
                with self.assertRaisesRegex(AssertionError, f"child_process_api_bound_at_import.*{name}"):
                    with no_child_processes(PROBE):
                        self.fail("入れてはならない")
                sys.modules.pop(module.__name__)


class PrivateDestinationGuardTest(PrivateHomeCase):
    def test_destination_outside_temporary_home_is_refused(self):
        """UT-TC-607-managed-27c: 書き先が一時 home の外か、実 passwd を import 時に束縛した module は書く前に失敗にする。"""
        inside = types.SimpleNamespace(baseline_path=lambda: self.home / ".local/state/x/baseline.json")
        outside = types.SimpleNamespace(baseline_path=lambda: self.decoy_home / "baseline.json")
        bound = types.SimpleNamespace(baseline_path=inside.baseline_path, getpwuid=REAL_GETPWUID)
        self.assert_private_destination(inside)
        for case, module in (("outside-temporary-home", outside), ("bound-getpwuid", bound)):
            with self.subTest(case=case), self.assertRaises(AssertionError):
                self.assert_private_destination(module)


if __name__ == "__main__":
    unittest.main()
