"""UT-TC-607-flow-11（照合が例外になる run と、照合の間際に別の run が会話記録を変える run）。UT-TD-607-flow の 2.。"""

import json
import os
import subprocess
import unittest
from unittest.mock import patch

from tests.agy_delegate.child_boundary import raising
from tests.agy_delegate.run_flow_case import RunFlowCase

CHILD_ERRORS = (subprocess.TimeoutExpired(["private path"], 1), OSError("private path"))


class CheckErrorTest(RunFlowCase):
    def test_check_that_times_out_or_does_not_start_stops_by_its_own_reason(self):
        """UT-TC-607-flow-11a: Windows helper と版照会の、時間切れと起動の失敗。実行記録を残し、2つの lock を放し、次の run が動く。"""
        for kind, reason, launched in (("os", "windows_binding_unverified", {"os": 1}),
                                       ("version", "agy_version_unverified_or_mismatch", {"os": 1, "version": 1})):
            for error in CHILD_ERRORS:
                with self.subTest(kind=kind, error=type(error).__name__):
                    self.counts.update(dict.fromkeys(self.counts, 0))
                    self.boundary.before = {kind: raising(error)}
                    result = self.run_request()
                    self.assert_stopped(result, {reason}, **launched)
                    self.assert_recorded(result)
                    self.assert_locks_released()
        self.boundary.before.clear()
        self.assertEqual(self.run_request().exit_code, 0)

    def test_symlinked_executable_without_any_home_stops_by_a_fixed_reason(self):
        """UT-TC-607-flow-11b: HOME も passwd の entry も無ければ、許す symlink かを確かめられない。W の中に何も作らずに止まる。"""
        alias = self.home / ".local/bin/agy"
        alias.parent.mkdir(parents=True)
        alias.symlink_to(self.exe)
        with patch("pathlib.Path.home", side_effect=RuntimeError("private path")):
            result = self.run_request(executable=alias)
        self.assert_stopped(result, {"executable_identity_unverified"})
        self.assertFalse(self.records.exists())


class ConversationCheckTest(RunFlowCase):
    def test_conversation_failed_by_another_run_just_before_the_lock_is_refused(self):
        """UT-TC-607-flow-11c: 旧会話記録の検証は workspace lock の保持の中。取得の間際に別の run が失敗にした会話を継続しない。"""
        self.assertEqual(self.run_request().exit_code, 0)
        record, real_mkdir = self.records / "conversation-conversation-1.json", os.mkdir
        failed = json.dumps(json.loads(record.read_bytes()) | {"classification": "failed", "reasons": ["nonzero_exit"]})

        def fail_then_lock(path, *arguments, **options):
            if os.path.basename(path) == self.workspace_lock.name:
                record.write_text(failed, encoding="utf-8")
            return real_mkdir(path, *arguments, **options)
        self.counts.update(dict.fromkeys(self.counts, 0))
        with patch("os.mkdir", side_effect=fail_then_lock):
            result = self.run_request(conversation="conversation-1")
        self.assert_stopped(result, {"conversation_previous_failure"})
        self.assertEqual(record.read_text(encoding="utf-8"), failed)
        self.assert_locks_released()


if __name__ == "__main__":
    unittest.main()
