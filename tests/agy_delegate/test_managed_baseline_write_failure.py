"""UT-TC-607-managed（baseline を書けないとき）: UT-TD-607-managed-36（F-607-122）。

directory の作成・一時 file の書込・置換のどれが失敗しても、record_baseline は path を含まない ValueError を返す。
既存の記録（無ければ不在）を保ち、一時 file を残さない（UT-TD 2.）。private state は一時 home に置く（private_home.py）。
"""

import contextlib
import errno
import unittest
from unittest.mock import patch

from tests.agy_delegate.baseline_case import BaselineCase
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes


@contextlib.contextmanager
def failing(*names):
    """os の関数 names を、空き容量の不足で失敗させる。"""
    with contextlib.ExitStack() as stack:
        for name in names:
            stack.enter_context(patch(f"os.{name}", side_effect=OSError(errno.ENOSPC, "injected")))
        yield


class BaselineWriteFailureTest(BaselineCase):
    def assert_not_recorded(self) -> None:
        """global を変えて記録し直すと ValueError で、baseline の entry と directory の一覧は前と同じ。"""
        record_baseline = self.guarded_record_baseline()
        self.rewrite_global(model="更新")
        with no_child_processes(), self.assertRaises(ValueError) as caught:
            record_baseline(*self.paths())
        self.assertNotIn(str(self.home), str(caught.exception))

    def assert_kept(self, *operations) -> None:
        before, entries = file_state(self.baseline_file()), sorted(self.state_dir.iterdir())
        with failing(*operations):
            self.assert_not_recorded()
        self.assertEqual(file_state(self.baseline_file()), before)
        self.assertEqual(sorted(self.state_dir.iterdir()), entries)

    def test_directory_creation_failure(self):
        """UT-TC-607-managed-36a: 置き場の directory を作れない・作った後に同期できないなら、baseline は無いまま。"""
        for operation in ("mkdir", "fsync"):
            with self.subTest(operation=operation), failing(operation):
                self.assert_not_recorded()
                self.assertFalse(self.baseline_file().exists())

    def test_write_failure_keeps_the_existing_record(self):
        """UT-TC-607-managed-36b: 既存の記録がある置き場で、directory・一時 file・置換の失敗は記録を変えず一時 file を残さない。"""
        self.record()
        for operations in (("mkdir",), ("fsync",), ("replace", "rename")):
            with self.subTest(operations=operations):
                self.assert_kept(*operations)

    def test_write_failure_without_a_record(self):
        """UT-TC-607-managed-36c: 記録がまだ無い置き場と、baseline.json が directory の置き場（置換が失敗する）でも同じ。"""
        self.make_state_dir()
        for operations in (("fsync",), ("replace", "rename")):
            with self.subTest(operations=operations):
                self.assert_kept(*operations)
        self.baseline_file().mkdir()
        with self.subTest(baseline="directory"):
            self.assert_kept()

    def test_unsafe_directory_is_not_repaired(self):
        """UT-TC-607-managed-36d: 置き場の mode が 0700 でなければ、直さずに ValueError で記録を保つ。"""
        self.record()
        self.state_dir.chmod(0o755)
        self.assert_kept()
        self.assertEqual(self.state_dir.stat().st_mode & 0o777, 0o755)


if __name__ == "__main__":
    unittest.main()
