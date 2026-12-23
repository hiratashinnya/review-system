"""UT-TC-607-flow-08（会話の継続の印の位置。I10・F-607-60）。UT-TD-607-flow の 2.。"""

import contextlib
import json
import os
import unittest
from unittest.mock import patch

from tests.agy_delegate.child_boundary import raising
from tests.agy_delegate.run_flow_case import RunFlowCase

IDENTITY = "conversation-1"
IN_PROGRESS = "conversation_continuation_in_progress"


class ContinuationMarkTest(RunFlowCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.run_request().exit_code, 0)
        self.record = self.records / f"conversation-{IDENTITY}.json"
        self.success = self.record.read_bytes()
        self.managed, self.script, self.unreadable = self.global_file.read_bytes(), self.exe.read_bytes(), self.workspace / "unreadable"

    def continue_conversation(self):
        self.counts.update(dict.fromkeys(self.counts, 0))
        return self.run_request(conversation=IDENTITY)

    @contextlib.contextmanager
    def cause(self, action):
        """action で止まる原因を作り、抜けるときに、設定・実行ファイル・差替えを正常に戻す。"""
        action()
        yield
        self.global_file.write_bytes(self.managed)
        self.exe.write_bytes(self.script)
        self.unreadable.unlink(missing_ok=True)
        self.boundary.after, self.boundary.reply_changes = {}, {}
        with contextlib.suppress(FileNotFoundError):
            self.workspace_lock.rmdir()

    def causes(self):
        """葉 CP の operational_verification の (1)〜(6) と、起動の前の差分の観測の失敗: 原因・理由・起動した子プロセス・実行記録の有無。"""
        if os.geteuid():  # root は権限検査を回避するので、読めない file を置けない
            yield self.cause(lambda: self.unreadable.touch(mode=0)), "workspace_snapshot_incomplete", {"os": 1}, True
        yield self.other_holder(), "agy_run_lock_busy", {}, False
        yield self.cause(self.workspace_lock.mkdir), "workspace_lock_busy", {}, False
        yield (self.cause(lambda: self.machine.write_global(self.form(self.workspace) | {"ask": ["read_file(x)"]})),
               "settings_global_ask_present", {}, True)
        yield (self.cause(lambda: self.boundary.reply_changes.update(agy_process_running=True)),
               "agy_process_still_running", {"os": 1}, True)
        yield (self.cause(lambda: self.exe.write_bytes(self.script.replace(b"'1.4.8'", b"'9.9.9'"))),
               "agy_version_unverified_or_mismatch", {"os": 1, "version": 1}, True)
        yield (self.cause(lambda: self.boundary.after.update(version=lambda: self.global_file.write_bytes(self.managed + b"\n"))),
               "settings_global_changed_during_run", {"os": 1, "version": 1}, True)

    def test_run_stopped_before_the_prompt_keeps_the_conversation(self):
        """UT-TC-607-flow-08a: どこで止まっても旧会話記録は変わらず、印も新しい会話記録もできず、原因を除けば同じ ID で継続できる。"""
        for cause, reason, launched, recorded in self.causes():
            with self.subTest(reason=reason):
                earlier = {path.name for path in self.records.iterdir()}
                with cause:
                    stopped = self.continue_conversation()
                self.assert_stopped(stopped, {reason}, **launched)
                self.assertEqual(self.record.read_bytes(), self.success)
                self.assertEqual({path.name for path in self.records.iterdir()} - earlier,
                                 {stopped.run_id} if recorded else set())
                if recorded:
                    self.assert_recorded(stopped)
                resumed = self.continue_conversation()
                self.assertEqual((resumed.reasons, resumed.exit_code, self.counts["model"]), ([], 0, 1))
                self.success = self.record.read_bytes()

    def test_mark_is_written_right_before_the_prompt(self):
        """UT-TC-607-flow-08b: 版照会の時点では旧記録のまま、依頼を渡す起動の時点では印が1つある。"""
        seen = []
        for kind in ("os", "version", "model"):
            self.boundary.before[kind] = lambda: seen.append(json.loads(self.record.read_bytes()))
        self.assertEqual(self.continue_conversation().exit_code, 0)
        self.assertEqual([record["classification"] for record in seen], ["success_candidate"] * 2 + ["failed"])
        self.assertEqual([record["reasons"] for record in seen], [[], [], [IN_PROGRESS]])

    def test_failure_after_the_mark_refuses_the_next_continuation(self):
        """UT-TC-607-flow-08c: 依頼を渡す agy の起動そのものが失敗したら旧記録は失敗になり、次の継続を拒む。"""
        self.boundary.before["model"] = raising(OSError("private path"))
        failed = self.continue_conversation()
        self.assertEqual((failed.reasons, failed.agy_prompt_launches), (["execution_io_error"], 1))
        self.boundary.before.clear()
        self.assertEqual(json.loads(self.record.read_bytes())["classification"], "failed")
        self.assert_stopped(self.continue_conversation(), {"conversation_previous_failure"})

    def test_failed_mark_starts_no_prompt(self):
        """UT-TC-607-flow-08d: 印を書けなければ依頼を渡す agy を起動せず、旧記録も変わらない。"""
        with patch("agy_delegate.conversation_continuation._atomic_private_write", side_effect=OSError("private path")):
            failed = self.continue_conversation()
        self.assert_stopped(failed, {"execution_io_error"}, os=1, version=1)
        self.assertEqual(self.record.read_bytes(), self.success)
        self.assertEqual(self.continue_conversation().exit_code, 0)


if __name__ == "__main__":
    unittest.main()
