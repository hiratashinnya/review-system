"""UT-TC-607-managed（setup apply 用の書込）: UT-TD-607-managed-19。対象は agy_delegate.managed_switch の write_managed_permissions。

共通の前提は switch_case.py。
"""

import unittest

from tests.agy_delegate.global_settings_cases import file_state, invalid_global_cases, stage_global
from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.permission_reason_cases import INVALID, absent_or_empty_permissions
from tests.agy_delegate.settings_fixtures import global_document, write_settings
from tests.agy_delegate.switch_case import MODULE, SwitchCase


class WriteTest(SwitchCase):
    def test_write_replaces_only_permissions(self):
        """UT-TC-607-managed-19a: 管理形でない元の設定からでも W の管理形を書き、permissions 以外の値を変えない。"""
        require_attr(MODULE, "write_managed_permissions")
        original = global_document({"allow": ["read_file(C:/)"], "ask": ["x"], "deny": []}, extra={"k": [1]})
        write_settings(self.settings, original)
        self.assertEqual(self.call("write_managed_permissions"), set())
        self.assert_workspace_form()
        self.assert_other_members(original)

    def test_write_without_permissions_member(self):
        """UT-TC-607-managed-19b: permissions の無い global にも書ける（他のメンバは変えない）。"""
        require_attr(MODULE, "write_managed_permissions")
        for case, original, _ in absent_or_empty_permissions():
            with self.subTest(case=case):
                write_settings(self.settings, original)
                self.assertEqual(self.call("write_managed_permissions"), set())
                self.assert_workspace_form()
                self.assert_other_members(original)

    def test_write_does_not_touch_broken_json(self):
        """UT-TC-607-managed-19c: 壊れた・重複キーのある・読めない global に書かない。"""
        write = require_attr(MODULE, "write_managed_permissions")
        valid = global_document(self.form(self.workspace))
        target = self.settings.with_name("real.json")
        write_settings(target, valid)
        target_before = file_state(target)
        for name, content in invalid_global_cases(valid).items():
            with self.subTest(case=name):
                stage_global(self.settings, content, target)
                before, entries = file_state(self.settings), self.listing()
                try:
                    with no_child_processes():
                        reasons = write(self.settings, self.workspace)
                except ValueError:
                    pass
                else:
                    self.assertEqual(reason_set(self, reasons), {INVALID})
                self.assertEqual(file_state(self.settings), before)
                self.assertEqual(self.listing(), entries)
                self.assertEqual(file_state(target), target_before)


if __name__ == "__main__":
    unittest.main()
