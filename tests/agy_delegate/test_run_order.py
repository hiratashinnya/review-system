"""UT-TC-607-flow-01（検査・設定の書込・起動・記録の順序。I1・I3・I5）。対象は agy_delegate.runner の run。UT-TD-607-flow の 2.。"""

import json
import unittest
from unittest.mock import patch

from agy_delegate import records
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.run_flow_case import RunFlowCase


class RunOrderTest(RunFlowCase):
    def test_each_child_starts_after_its_preconditions(self):
        """UT-TC-607-flow-01a: helper は設定を書く前、版照会と依頼を渡す起動は W の管理形を書いた後。どれも2つの lock の保持中。"""
        original = self.machine.write_managed_global(self.other)
        seen = []
        for kind in ("os", "version", "model"):
            self.boundary.before[kind] = lambda kind=kind: seen.append(
                (kind, self.write_root(), self.is_held(), self.workspace_lock.is_dir()))
        result = self.run_request()
        self.assertEqual(result.classification, "success_candidate", result.reasons)
        self.assertEqual(seen, [("os", self.other, True, True), ("version", self.workspace, True, True),
                                ("model", self.workspace, True, True)])
        for _kind, _argv, options in self.boundary.calls:
            self.assertTrue(options.get("close_fds", True) and not options.get("pass_fds"), "lock の fd を継承しうる")
        self.assertEqual(self.write_root(), self.workspace, "run の後も W の管理形のまま残す")
        before, after = json.loads(original), json.loads(self.global_file.read_text(encoding="utf-8"))
        self.assertEqual({**before, "permissions": None}, {**after, "permissions": None})
        self.assert_locks_released()

    def test_settings_already_managed_for_the_requester_are_not_rewritten(self):
        """UT-TC-607-flow-01b: 既に W の管理形なら書かない（2回目も）。"""
        before = file_state(self.global_file)
        for _repeat in range(2):
            self.assertEqual(self.run_request(prompt=self.new_conversation_prompt()).exit_code, 0)
        self.assertEqual(file_state(self.global_file), before)

    def test_record_is_written_while_the_run_lock_is_held(self):
        """UT-TC-607-flow-01c: 実行記録は run lock の解放前に書く（起動した run も、分類で止まった run も）。"""
        real_write = records._private_write
        for ask in ([], ["read_file(x)"]):
            held = []

            def observe(path, encoded):
                held.append((path.name, self.is_held()))
                return real_write(path, encoded)
            self.machine.write_global(self.form(self.workspace) | {"ask": ask})
            with self.subTest(ask=ask), patch("agy_delegate.records._private_write", observe):
                self.run_request(prompt=self.new_conversation_prompt())
            self.assertIn(("result.json", True), held)
            self.assertNotIn(False, [state for _name, state in held])


if __name__ == "__main__":
    unittest.main()
