"""baseline の private state を一時 home の下に置く（試験の支援）。

既存の fixture（tests/unit/test_agy_delegate_cohort_fixtures.py）と同じく、passwd の home を一時 directory に
差し替え、祖先（root の所有を要する一時 home より上の directory）の検査だけを外す。HOME は別の囮にする。
書く試験は assert_private_destination で書き先を確かめてから書く（差替えが届かない実装で実 home を書かない）。
"""

import os
import pwd
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from agy_delegate import cohort_paths

REAL_GETPWUID = pwd.getpwuid
REAL_CHECK_DIRECTORY = cohort_paths._check_directory


class PrivateHomeCase(unittest.TestCase):
    """self.home（passwd home）・self.decoy_home（HOME）・self.settings_dir を用意する。"""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name).resolve()
        self.home, self.decoy_home, self.settings_dir = base / "home", base / "decoy", base / "settings"
        for directory in (self.home, self.decoy_home, self.settings_dir):
            directory.mkdir(mode=0o755)
        self.state_dir = self.home / ".local/state/agy-delegate/managed/v1"
        for patcher in (patch("pwd.getpwuid", side_effect=self._getpwuid),
                        patch.object(cohort_paths, "_check_directory", side_effect=self._check),
                        patch.dict(os.environ, {"HOME": str(self.decoy_home)})):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _getpwuid(self, uid):
        real = REAL_GETPWUID(uid)
        fields = {name: getattr(real, name) for name in
                  ("pw_name", "pw_passwd", "pw_uid", "pw_gid", "pw_gecos", "pw_shell")}
        return SimpleNamespace(**fields, pw_dir=str(self.home))

    def _check(self, info, policy):
        if policy != "ancestor":
            REAL_CHECK_DIRECTORY(info, policy)

    def assert_private_destination(self, module) -> None:
        """書く前に、書き先（baseline_path()）が一時 home の下で、実 passwd を import 時に束縛していないことを確かめる。"""
        bound = [key for key, value in vars(module).items() if value is REAL_GETPWUID]
        self.assertEqual(bound, [], "pwd.getpwuid を import 時に束縛している（一時 home の差替えが届かない）")
        destination = Path(module.baseline_path())
        self.assertTrue(destination.is_relative_to(self.home), f"baseline の書き先が一時 home の外: {destination}")

    def make_state_dir(self) -> Path:
        """managed/v1 までを 0700 で作る（.local と state は 0755）。"""
        self.state_dir.mkdir(parents=True)
        for directory in (self.home / ".local", self.home / ".local/state"):
            directory.chmod(0o755)
        for directory in (self.state_dir.parent.parent, self.state_dir.parent, self.state_dir):
            directory.chmod(0o700)
        return self.state_dir
