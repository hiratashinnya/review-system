"""通常の run が、検査を差し替えない production の経路を通り、未知の設定では依頼を渡す agy を起動しない。"""

import json

from tests.agy_delegate.settings_fixtures import native_root
from tests.unit.agy_runtime_cohort_fixture import RuntimeCohortFixture

NO_CHILD = {"os": 0, "version": 0, "model": 0}


class RuntimeCohortTests(RuntimeCohortFixture):
    def global_with(self, **groups) -> str:
        """管理形の各群に規則を足した global。"""
        document = json.loads(self.files["global"].read_text(encoding="utf-8"))
        for group, rules in groups.items():
            document["permissions"][group] += rules
        return json.dumps(document, ensure_ascii=False)

    def test_supported_snapshot_runs_without_runtime_mock(self):
        result = self.run_request()
        self.assertEqual(result.classification, "success_candidate", result.reasons)
        self.assertEqual(self.counts, {"os": 1, "version": 1, "model": 1})
        self.assertTrue((self.workspace / "launched.json").exists())

    def test_unknown_snapshot_extra_allow_ask_and_invalid_json_are_child_zero(self):
        global_file, shared = self.files["global"], self.files["shared"]
        original = global_file.read_bytes()
        for payload, reason in (
                ("{", "settings_global_unreadable_or_invalid"),
                ('{"permissions":{},"permissions":{}}', "settings_global_unreadable_or_invalid"),
                (self.global_with(allow=["command(regex:.*private-rule-marker)"]), "settings_global_command_not_read_only"),
                (self.global_with(ask=["write_file(private-rule-marker)"]), "settings_global_ask_present")):
            with self.subTest(reason=reason, payload=payload[:40]):
                global_file.write_text(payload, encoding="utf-8")
                result = self.run_request()
                self.assertIn(reason, result.reasons)
                self.assertNotEqual(result.exit_code, 0)
                self.assertEqual(self.counts, NO_CHILD)
                for private in ("private-rule-marker", str(self.profile), str(self.home)):
                    self.assertNotIn(private, repr(result.reasons))
                self.assertEqual(global_file.read_text(encoding="utf-8"), payload)
        global_file.write_bytes(original)
        shared.write_text('{"userSettings":{"new_policy":true}}', encoding="utf-8")
        self.assertEqual(self.run_request().reasons, ["settings_shared_layer_changed"])
        self.assertEqual(self.counts, NO_CHILD)

    def test_unready_caller_does_not_even_probe_os(self):
        before = self.files["global"].read_bytes()
        for state, reason in (("stopped", "caller_stopped"), (None, "caller_state_unverified"),
                              ("unknown", "caller_state_unverified")):
            with self.subTest(state=state):
                result = self.run_request(caller_state=state)
                self.assertEqual((result.reasons, result.lock_attempts), ([reason], []))
        self.assertEqual(self.counts, NO_CHILD)
        self.assertEqual(self.files["global"].read_bytes(), before)
        self.assertFalse((self.workspace / "tmp").exists())
        self.assertFalse((self.store / "run.lock").exists())

    def test_changes_after_version_prevent_prompt_and_do_not_mutate_bad_input(self):
        changed = '{"permissions":{"allow":["command(regex:.*)"]}}'
        self.boundary.after["version"] = lambda: self.files["global"].write_text(changed, encoding="utf-8")
        result = self.run_request()
        self.assertNotEqual(result.exit_code, 0)
        self.assertEqual(self.counts, {"os": 1, "version": 1, "model": 0})
        self.assertEqual(self.files["global"].read_text(encoding="utf-8"), changed)

    def test_windows_change_is_rejected_with_os_child_distinct_from_agy(self):
        self.boundary.after["os"] = lambda: self.files["project"].write_text('{"id":"changed"}', encoding="utf-8")
        result = self.run_request()
        self.assertEqual(result.reasons, ["settings_project_layer_changed"])
        self.assertEqual((self.counts["os"], self.counts["model"]), (1, 0))

    def test_unobserved_native_command_allow_starts_no_child(self):
        rule = f"command(regex:^Get-ChildItem -Name '{native_root(self.workspace)}'$)"
        self.files["global"].write_text(self.global_with(allow=[rule]), encoding="utf-8")
        self.assertEqual(self.run_request().reasons, ["settings_global_command_not_read_only"])
        self.assertEqual(self.counts, NO_CHILD)
