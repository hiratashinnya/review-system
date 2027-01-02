"""UT-TC-607-managed（無い・壊れた・安全でない baseline）: UT-TD-607-managed-25。対象は agy_delegate.managed_baseline。

private state は一時 home に置く（tests/agy_delegate/private_home.py）。実 home・実 HOME に触れない。
"""

import os
import unittest

from tests.agy_delegate.baseline_case import MISSING, BaselineCase
from tests.agy_delegate.baseline_corruptions import absent_layer_cases, corrupt_baseline_cases
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.settings_fixtures import write_settings


class MissingOrUnsafeBaselineTest(BaselineCase):
    def test_missing_baseline(self):
        """UT-TC-607-managed-25a: baseline が無い（setup apply の前）なら settings_baseline_missing。"""
        self.assertEqual(self.reasons(), {MISSING})

    def test_corrupt_baseline_content(self):
        """UT-TC-607-managed-25b: 鍵の欠落・余分・重複、型や値の形、exists と sha256 の食い違い、読めない内容は missing のみ。"""
        write_settings(self.project_path, b'{"project": true}\n')
        present = self.record()
        self.assert_corrupt_cases(corrupt_baseline_cases(present))
        self.project_path.unlink()
        self.shared_path.unlink()
        self.assert_corrupt_cases(absent_layer_cases(self.record(), present))

    def assert_corrupt_cases(self, cases):
        self.assertEqual(self.reasons(), set())
        settings = tuple(map(file_state, self.paths()))
        for name, variant in cases:
            with self.subTest(case=name):
                write_settings(self.baseline_file(), variant)
                self.baseline_file().chmod(0o600)
                before = file_state(self.baseline_file())
                self.assertEqual(self.reasons(), {MISSING})
                self.assertEqual(file_state(self.baseline_file()), before)
                self.assertEqual(tuple(map(file_state, self.paths())), settings)

    def test_unsafe_baseline_file_or_directory(self):
        """UT-TC-607-managed-25c: 0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink は使わない。"""
        self.record()
        baseline = self.baseline_file()
        valid = baseline.read_bytes()

        def mode_0644():
            baseline.chmod(0o644)

        def hardlink():
            os.link(baseline, self.state_dir / "second")

        def symlink():
            other = self.settings_dir / "elsewhere.json"
            other.write_bytes(valid)
            other.chmod(0o600)
            baseline.unlink()
            baseline.symlink_to(other)

        def directory_mode():
            self.state_dir.chmod(0o755)

        def ancestor_symlink():
            state = self.home / ".local/state"
            moved = self.home / "moved-state"
            state.rename(moved)
            state.symlink_to(moved)
        for make_unsafe in (mode_0644, hardlink, symlink, directory_mode, ancestor_symlink):
            with self.subTest(case=make_unsafe.__name__):
                make_unsafe()
                self.assertEqual(self.reasons(), {MISSING})
            self.reset_state(valid)

    def reset_state(self, valid: bytes) -> None:
        state = self.home / ".local/state"
        if state.is_symlink():
            state.unlink()
            (self.home / "moved-state").rename(state)
        self.state_dir.chmod(0o700)
        for name in ("second", "baseline.json"):
            path = self.state_dir / name
            if path.is_symlink() or path.exists():
                path.unlink()
        self.baseline_file().write_bytes(valid)
        self.baseline_file().chmod(0o600)


if __name__ == "__main__":
    unittest.main()
