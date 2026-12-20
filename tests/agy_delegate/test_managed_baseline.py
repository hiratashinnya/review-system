"""UT-TC-607-managed（baseline との照合）: UT-TD-607-managed-24。対象は agy_delegate.managed_baseline。

記録（置き場・形・再記録）は test_managed_baseline_record.py、無い・安全でない baseline は test_managed_baseline_unsafe.py。
private state は一時 home に置く（tests/agy_delegate/private_home.py）。実 home・実 HOME に触れない。
"""

import json
import unittest

from tests.agy_delegate.baseline_case import OTHER_CHANGED, PROJECT_CHANGED, REMOVE, SHARED_CHANGED, BaselineCase
from tests.agy_delegate.global_settings_cases import file_state, invalid_global_cases, stage_global
from tests.agy_delegate.permission_reason_cases import INVALID, absent_or_empty_permissions
from tests.agy_delegate.settings_fixtures import write_settings


class ComparisonTest(BaselineCase):
    def test_match_after_record(self):
        """UT-TC-607-managed-24a: 記録の直後は理由なし。"""
        self.record()
        self.assertEqual(self.reasons(), set())

    def test_permissions_order_and_false_credits_do_not_matter(self):
        """UT-TC-607-managed-24b: permissions だけの変更・鍵の順や空白・useG1Credits:false の削除は一致。"""
        self.record()
        variants = [lambda: self.rewrite_global(permissions={"allow": [], "deny": ["x"]}),
                    lambda: write_settings(self.global_path, json.dumps(
                        dict(reversed(list(self.global_document.items()))), separators=(",", ":")).encode()),
                    lambda: self.rewrite_global(useG1Credits=REMOVE)]
        for change in variants:
            with self.subTest(change=change):
                change()
                self.assertEqual(self.reasons(), set())
        for case, document, _ in absent_or_empty_permissions():
            with self.subTest(case=case):
                write_settings(self.global_path, document)
                self.assertEqual(self.reasons(), set())

    def test_other_member_changes_are_detected(self):
        """UT-TC-607-managed-24c: permissions 以外の変更（値・追加・削除・useG1Credits の true/0/"false"/null）。"""
        self.record()
        for change in ({"model": "別"}, {"added": 1}, {"nested": REMOVE}, {"useG1Credits": True},
                       {"useG1Credits": 0}, {"useG1Credits": "false"}, {"useG1Credits": None}):
            with self.subTest(change=change):
                self.rewrite_global(**change)
                self.assertEqual(self.reasons(), {OTHER_CHANGED})

    def test_project_and_shared_layer_changes(self):
        """UT-TC-607-managed-24d: project・shared の有無か SHA-256 が変われば、それぞれの理由。"""
        self.record()
        write_settings(self.project_path, b"{}")
        self.assertEqual(self.reasons(), {PROJECT_CHANGED})
        self.project_path.unlink()
        write_settings(self.shared_path, b'{"shared": false}\n')
        self.assertEqual(self.reasons(), {SHARED_CHANGED})
        self.shared_path.unlink()
        write_settings(self.project_path, b"{}")
        self.assertEqual(self.reasons(), {PROJECT_CHANGED, SHARED_CHANGED})

    def test_unreadable_global_is_not_a_match(self):
        """UT-TC-607-managed-24e: 壊れた・重複キーのある・読めない global は invalid、記録は不変。"""
        self.record()
        before = file_state(self.baseline_file())
        target = self.global_path.with_name("real.json")
        write_settings(target, self.global_document)
        for name, content in invalid_global_cases(self.global_document).items():
            with self.subTest(case=name):
                stage_global(self.global_path, content, target)
                self.assertEqual(self.reasons(), {INVALID})
                self.assertEqual(file_state(self.baseline_file()), before)

    def test_false_credits_added_after_recording_without_them(self):
        """UT-TC-607-managed-24f: useG1Credits の無い global で記録した後に false を足すと一致、他の値なら変更（両方向）。"""
        self.rewrite_global(useG1Credits=REMOVE)
        self.record()
        for value, expected in ((False, set()), (True, {OTHER_CHANGED}), (0, {OTHER_CHANGED}),
                                ("false", {OTHER_CHANGED}), (None, {OTHER_CHANGED})):
            with self.subTest(useG1Credits=value):
                self.rewrite_global(useG1Credits=value)
                self.assertEqual(self.reasons(), expected)


if __name__ == "__main__":
    unittest.main()
