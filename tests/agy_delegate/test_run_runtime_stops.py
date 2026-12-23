"""UT-TC-607-flow-05（Windows helper・実行ファイルの同一性・版照会・版照会の後の再照合で止まる run）。UT-TD-607-flow の 2.。"""

import os
import unittest

from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.run_flow_case import RunFlowCase

RUNNING, MISMATCH = "agy_process_still_running", "executable_identity_mismatch"
CHANGED = "settings_global_changed_during_run"


class WindowsHelperStopTest(RunFlowCase):
    def assert_stopped_before_the_write(self, expected, **launched) -> None:
        """別の依頼元の管理形のまま、設定を書かずに止まり、実行記録を残す。"""
        original = self.machine.write_managed_global(self.other)
        result = self.run_request()
        self.assert_stopped(result, expected, **launched)
        self.assertEqual(self.global_file.read_bytes(), original)
        self.assert_recorded(result)
        self.assert_locks_released()

    def test_residual_process_or_different_executable_stops_before_the_write(self):
        """UT-TC-607-flow-05a: 同じ path の agy が残っている、helper の実行ファイルの SHA-256 が WSL 側と違う、その両方。"""
        running, different = {"agy_process_running": True}, {"executable_sha256": "0" * 64}
        for changes, expected in ((running, {RUNNING}), (different, {MISMATCH}), (running | different, {RUNNING, MISMATCH})):
            with self.subTest(changes=changes):
                self.boundary.counts.update(os=0)
                self.boundary.reply_changes = changes
                self.assert_stopped_before_the_write(expected, os=1)

    def test_unverified_helper_stops_before_the_write(self):
        """UT-TC-607-flow-05b: 応答の値が条件を満たさない・残存の欄が真偽値でない helper の照合は失敗とする。"""
        for changes in ({"ok": False}, {"admin_gateway_candidate_absent": False}, {"gateway_environment_present": True},
                        {"update_disabled_for_child": False}, {"agy_process_running": None}, {"agy_process_running": 0}):
            with self.subTest(changes=changes):
                self.boundary.counts.update(os=0)
                self.boundary.reply_changes = changes
                self.assert_stopped_before_the_write({"windows_binding_unverified"}, os=1)

    @unittest.skipIf(os.geteuid() == 0, "root は権限検査を回避するため")
    def test_executable_without_a_digest_stops_before_any_child(self):
        """UT-TC-607-flow-05c: 実行できても SHA-256 を計算できない（大きすぎる、読めない）実行ファイルでは、子プロセスを起動しない。"""
        for case, change in (("oversize", lambda: os.truncate(self.exe, 2 ** 28 + 1)), ("unreadable", lambda: self.exe.chmod(0o100))):
            with self.subTest(case=case):
                change()
                self.assert_stopped_before_the_write({"executable_identity_unverified"})


class RecheckStopTest(RunFlowCase):
    def assert_prompt_not_sent(self, change, expected) -> None:
        """版照会の後に change が起きた run は、依頼を渡す agy を起動せず、変えられた設定を書き戻さない。"""
        changed = []
        self.boundary.after["version"] = lambda: (change(), changed.append(file_state(self.global_file)))
        self.counts.update(dict.fromkeys(self.counts, 0))
        result = self.run_request()
        self.assertEqual([file_state(self.global_file)], changed)
        self.assert_stopped(result, expected, os=1, version=1)
        self.assertEqual(result.agy_version, "1.4.8")
        self.assert_recorded(result)
        self.assert_locks_released()

    def test_changed_settings_after_the_version_query_stop_the_prompt(self):
        """UT-TC-607-flow-05d: 書いた後の global と bytes が違えば止まる。管理形のままの差と、別の依頼元の管理形も含む。"""
        managed = self.global_file.read_bytes()
        broken = self.form(self.workspace) | {"ask": ["read_file(x)"]}
        for name, change, expected in (
                ("ask", lambda: self.machine.write_global(broken), {CHANGED, "settings_global_ask_present"}),
                ("whitespace", lambda: self.global_file.write_bytes(managed + b"\n"), {CHANGED}),
                ("other-requester", lambda: self.machine.write_managed_global(self.other), {CHANGED}),
                ("unreadable", self.global_file.unlink, {CHANGED, "settings_global_unreadable_or_invalid"})):
            with self.subTest(change=name):
                self.global_file.write_bytes(managed)
                self.assert_prompt_not_sent(change, expected)

    def test_changed_layer_or_executable_after_the_version_query_stops_the_prompt(self):
        """UT-TC-607-flow-05e: 版照会の後の project 層の変化と、版照会の前と違う・大きすぎる・消えた実行ファイルでも止まる。"""
        script = self.exe.read_bytes()
        self.assert_prompt_not_sent(lambda: self.files["project"].write_bytes(b"{}"), {"settings_project_layer_changed"})
        self.machine.record_baseline()
        self.assert_prompt_not_sent(lambda: self.exe.write_bytes(script + b"# updated\n"), {MISMATCH})
        self.assert_prompt_not_sent(lambda: os.truncate(self.exe, 2 ** 28 + 1), {MISMATCH})
        self.exe.write_bytes(script)
        self.assert_prompt_not_sent(self.exe.unlink, {MISMATCH})

    def test_other_version_stops_the_prompt(self):
        """UT-TC-607-flow-05f: 受理版と違う版では、依頼を渡す agy を起動しない。設定は W の管理形のまま残る。"""
        self.machine.write_managed_global(self.other)
        self.exe.write_text(self.exe.read_text(encoding="utf-8").replace("'1.4.8'", "'9.9.9'"), encoding="utf-8")
        result = self.run_request()
        self.assert_stopped(result, {"agy_version_unverified_or_mismatch"}, os=1, version=1)
        self.assertEqual((self.write_root(), result.agy_version), (self.workspace, None))
        self.assert_recorded(result)


if __name__ == "__main__":
    unittest.main()
