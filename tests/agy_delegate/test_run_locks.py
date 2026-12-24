"""UT-TC-607-flow-07（lock を取れない run は待たずに失敗し、返る run は lock をすべて解放する。I5）。UT-TD-607-flow の 2.。"""

import fcntl
import subprocess
import unittest
from dataclasses import replace

from tests.agy_delegate.child_boundary import raising
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.run_flow_case import RUN_ATTEMPT, WORKSPACE_ATTEMPT, RunFlowCase
from tests.agy_delegate.run_lock_case import observed_attempts

NOT_ACQUIRED = {"acquired": False}


class BusyLockTest(RunFlowCase):
    def assert_refused_without_waiting(self, expected, attempts, flock_operations) -> None:
        """1回の試行で止まり、agy を起動せず、設定も記録も書かない。受付時の観測は返す。"""
        original = self.machine.write_managed_global(self.other)
        with observed_attempts() as operations:
            result = self.run_request()
        self.assertEqual(operations, flock_operations)
        self.assert_stopped(result, expected)
        self.assertEqual(result.lock_attempts, attempts)
        self.assertIsNone(result.lock_acquired_utc)
        self.assertIsNotNone(result.settings_sha256_at_accept)
        self.assertIsNotNone(result.write_root_sha256_at_accept)
        self.assertLessEqual(result.accepted_utc, result.finished_utc)
        self.assertEqual(self.global_file.read_bytes(), original)
        self.assert_no_record()

    def test_busy_run_lock_fails_without_waiting_and_releases_the_workspace_lock(self):
        """UT-TC-607-flow-07a: 別の run が run lock を持つ間は agy_run_lock_busy。自分の workspace lock は解放し、保持者の lock は残す。"""
        with self.other_holder():
            self.assert_refused_without_waiting({"agy_run_lock_busy"}, [WORKSPACE_ATTEMPT, RUN_ATTEMPT | NOT_ACQUIRED],
                                                [fcntl.LOCK_EX | fcntl.LOCK_NB])
            self.assertTrue(self.is_held())
            self.assertFalse(self.workspace_lock.exists())
        self.assertEqual(self.run_request().exit_code, 0)

    def test_busy_workspace_lock_fails_without_trying_the_run_lock(self):
        """UT-TC-607-flow-07b: 依頼元の lock が在れば workspace_lock_busy。run lock を試みず、stale でも lock を消さない。"""
        self.workspace_lock.mkdir(parents=True)
        self.assert_refused_without_waiting({"workspace_lock_busy"}, [WORKSPACE_ATTEMPT | NOT_ACQUIRED], [])
        self.assertTrue(self.workspace_lock.is_dir())
        self.workspace_lock.rmdir()
        self.assertEqual(self.run_request().exit_code, 0)

    def test_unusable_run_lock_place_is_not_busy(self):
        """UT-TC-607-flow-07c: run lock の置き場を使えないなら agy_run_lock_unavailable で、同じく何も起動せず書かない。"""
        self.store.chmod(0o755)
        self.assert_refused_without_waiting({"agy_run_lock_unavailable"}, [WORKSPACE_ATTEMPT], [])
        self.assertFalse(self.workspace_lock.exists())


class LockReleaseTest(RunFlowCase):
    def test_every_way_of_ending_releases_both_locks(self):
        """UT-TC-607-flow-07d: 依頼を渡す agy の時間切れ・起動の失敗・中断の後も lock は残らず、次の run が動く。"""
        for error, reason in ((subprocess.TimeoutExpired(["agy"], 1), "process_timeout"),
                              (OSError("private path"), "execution_io_error"), (KeyboardInterrupt(), None)):
            with self.subTest(error=type(error).__name__):
                self.boundary.before["model"] = raising(error)
                if reason is None:
                    with self.assertRaises(KeyboardInterrupt):
                        self.run_request()
                else:
                    result = self.run_request()
                    self.assertIn(reason, result.reasons)
                    self.assertEqual((result.agy_launches, result.agy_prompt_launches), (2, 1))
                    self.assertIsNotNone(result.agy_finished_utc)
                    self.assertEqual(result.settings_sha256_at_exit, result.settings_sha256_at_launch)
                    self.assert_recorded(result)
                self.assert_locks_released()
        self.boundary.before.clear()
        self.assertEqual(self.run_request().exit_code, 0)

    def test_only_the_request_that_meets_a_busy_lock_fails(self):
        """UT-TC-607-flow-07e: 1回の呼出しの複数の依頼で、別の呼出しの lock に当たった依頼だけが失敗し、後の依頼は続けて実行する。"""
        run_in_order = require_attr("agy_delegate.runner", "run_in_order")
        (self.other / "tmp/agy/workspace.lock").mkdir(parents=True)
        first = self.request
        requests = [first, replace(first, workspace=self.other),
                    replace(first, prompt=self.new_conversation_prompt())]
        with self.replayed_children():
            results = run_in_order(requests)
        self.assertEqual([result.reasons for result in results], [[], ["workspace_lock_busy"], []])
        self.assertEqual([result.exit_code for result in results], [0, 1, 0])
        self.assertEqual(self.counts, {"os": 2, "version": 2, "model": 2})


if __name__ == "__main__":
    unittest.main()
