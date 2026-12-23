"""UT-TC-607-lock（run lock の取得と解放）: UT-TD-607-lock-01〜05。対象は agy_delegate.run_lock。

lock は一時 home に置く（tests/agy_delegate/run_lock_case.py）。実 home に触れず、実時間の待機もしない。
"""

import errno
import fcntl
import os
import unittest
from unittest.mock import patch

from tests.agy_delegate.run_lock_case import RunLockCase, observed_attempts

BUSY = "agy_run_lock_busy"
UNAVAILABLE = "agy_run_lock_unavailable"


class RunLockTest(RunLockCase):
    def test_lock_is_exclusive_until_the_run_ends(self):
        """UT-TC-607-lock-01: 置き場が無い状態から取れ、run の間だけ排他で持つ。終わると fd を閉じ、file は空のまま残す。"""
        original = self.home / "original"
        with self.held_run_lock():
            self.assertTrue(self.is_held())
            os.link(self.lock_file, original)  # 消して作り直した file に、同じ inode の番号が付くのを防ぐ
        self.assertFalse(self.is_held())
        self.assertEqual(self.lock_descriptors(), [])
        self.assertTrue(self.lock_file.samefile(original), "run lock の file を作り直している")

    def test_busy_lock_fails_without_waiting(self):
        """UT-TC-607-lock-02: 別の run が保持中なら、1回の試行で agy_run_lock_busy になる。保持者の lock と file は変えず、解放の後は取れる。"""
        with self.held_run_lock():
            pass
        inode = self.lock_file.stat().st_ino
        with self.other_holder() as holder:
            with observed_attempts() as operations:
                self.assertEqual(self.refused_reason(), BUSY)
            self.assertEqual(operations, [fcntl.LOCK_EX | fcntl.LOCK_NB])
            self.assertTrue(self.is_held())
            self.assertEqual(self.lock_descriptors(), [holder])
        with self.held_run_lock():
            self.assertTrue(self.is_held())
        self.assertEqual(self.lock_file.stat().st_ino, inode)

    def test_exception_in_the_run_releases_the_lock(self):
        """UT-TC-607-lock-03: run の中の例外（中断を含む）でも解放し、その例外を lock の理由に変えずに通す。"""
        for error in (BlockingIOError("raised in the run"), KeyboardInterrupt()):
            with self.subTest(error=type(error).__name__):
                with self.assertRaises(type(error)) as caught, self.held_run_lock():
                    raise error
                self.assertIs(caught.exception, error)
                self.assertFalse(self.is_held())
                self.assertEqual(self.lock_descriptors(), [])

    def test_descriptor_is_not_inherited(self):
        """UT-TC-607-lock-04: 保持者の fd は非継承（残った子プロセスが lock を持ち越さない）。"""
        with self.held_run_lock():
            descriptors = self.lock_descriptors()
            self.assertNotEqual(descriptors, [])
            self.assertEqual([item for item in descriptors if os.get_inheritable(item)], [])

    def test_operating_system_failure_is_not_busy(self):
        """UT-TC-607-lock-05a: 置き場を作れない・flock が保持者の有無と関係なく失敗するなら、本体に入らず unavailable。"""
        for target, number in (("os.mkdir", errno.ENOSPC), ("fcntl.flock", errno.ENOLCK)):
            with self.subTest(target=target), patch(target, side_effect=OSError(number, "injected")):
                self.assertEqual(self.refused_reason(), UNAVAILABLE)

    def test_unusable_place_is_not_busy(self):
        """UT-TC-607-lock-05b: 置き場の directory が既存の検査に合わない・run.lock を開けないなら、本体に入らず unavailable。"""
        self.make_state_dir().chmod(0o755)
        self.assertEqual(self.refused_reason(), UNAVAILABLE)
        self.state_dir.chmod(0o700)
        self.lock_file.mkdir()
        self.assertEqual(self.refused_reason(), UNAVAILABLE)


if __name__ == "__main__":
    unittest.main()
