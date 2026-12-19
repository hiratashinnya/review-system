"""UT-TC-607-managed（setup apply 用の書込）: UT-TD-607-managed-19。対象は agy_delegate.managed_switch の write_managed_permissions。

共通の前提は switch_case.py。
"""

import unittest

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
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
        original = global_document(None)
        write_settings(self.settings, original)
        self.assertEqual(self.call("write_managed_permissions"), set())
        self.assert_workspace_form()
        self.assert_other_members(original)

    def test_write_does_not_touch_broken_json(self):
        """UT-TC-607-managed-19c: JSON でない global には書かない（理由を返すか ValueError。bytes は不変）。"""
        write = require_attr(MODULE, "write_managed_permissions")
        raw = write_settings(self.settings, b'{"permissions": ')
        try:
            with no_child_processes():
                reasons = write(self.settings, self.workspace)
            self.assertTrue(reason_set(self, reasons))
        except ValueError:
            pass
        self.assertEqual(self.settings.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
