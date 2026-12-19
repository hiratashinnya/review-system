"""UT-TC-607-managed（分類の理由: 上の分類に当たらない差・読めない設定）: UT-TD-607-managed-17f〜17j。

対象は agy_delegate.managed_classification。共通の前提は classification_case.py。
"""

import hashlib
import unittest

from tests.agy_delegate.classification_case import INVALID, MODULE, UNRECOGNIZED, ClassificationCase
from tests.agy_delegate.managed_support import reason_set, require_attr
from tests.agy_delegate.settings_fixtures import expected_managed_form, global_document, native_root, write_settings


class UnrecognizedTest(ClassificationCase):
    def test_unrecognized_differences(self):
        """UT-TC-607-managed-17f: 余分な deny（未知の構文・外・..・//・/**・W の中の別 path）と未知の群・規則。"""
        require_attr(MODULE, "classify_global_permissions")
        native = native_root(self.workspace)
        extras = [f"write_file({native}/../x)", f"write_file({native}//x)", f"write_file({native}/x/**)",
                  "write_file(/outside)", f"write_file({native}/extra)", "fetch(https://example.invalid)",
                  f"read_file({native}/x)"]
        for extra in extras:
            with self.subTest(extra=extra):
                self.assertEqual(self.reasons_for(self.changed("deny", add=[extra])), {UNRECOGNIZED})
        with_group = self.form(self.workspace) | {"defaultMode": ["x"]}
        self.assertEqual(self.reasons_for(with_group), {UNRECOGNIZED})

    def test_unreadable_or_invalid(self):
        """UT-TC-607-managed-17g: 無い・directory・symlink・JSON でない・重複 key・object でない → unreadable_or_invalid。"""
        require_attr(MODULE, "classify_global_permissions")
        target = self.base / "cfg" / "real.json"
        write_settings(target, global_document(self.form(self.workspace)))
        for document in (b"not json", b'{"permissions": {}, "permissions": {}}', b"[]",
                         b'{"permissions": []}', b'{"permissions": "x"}', b"\xff"):
            with self.subTest(document=document):
                write_settings(self.settings, document)
                result = self.classify()
                self.assertEqual(reason_set(self, result.reasons), {INVALID})
                self.assertEqual(result.settings_sha256, hashlib.sha256(document).hexdigest())
        self.settings.unlink()
        for prepare in (lambda: None, self.settings.mkdir, lambda: self.settings.symlink_to(target)):
            with self.subTest(prepare=prepare):
                prepare()
                result = self.classify()
                self.assertEqual(reason_set(self, result.reasons), {INVALID})
                self.assertIsNone(result.write_root)
                if self.settings.is_dir() and not self.settings.is_symlink():
                    self.settings.rmdir()
                elif self.settings.is_symlink():
                    self.settings.unlink()

    def test_other_operations_in_allow(self):
        """UT-TC-607-managed-17h: allow に read_url・execute_url・mcp・unsandboxed の規則を足すと管理形でない（理由名は固定しない）。"""
        require_attr(MODULE, "classify_global_permissions")
        native = native_root(self.workspace)
        for extra in ("read_url(https://example.invalid)", f"read_url({native})", "execute_url(https://example.invalid)",
                      "mcp(example-server)", f"unsandboxed({native})", "unsandboxed(*)"):
            with self.subTest(extra=extra):
                self.assertTrue(self.reasons_for(self.changed("allow", add=[extra])))

    def test_groups_that_are_not_lists(self):
        """UT-TC-607-managed-17i: 群が list でない有効な JSON（文字列・object・null・数）は管理形でない（理由名は固定しない）。"""
        require_attr(MODULE, "classify_global_permissions")
        for group in ("allow", "ask", "deny"):
            for value in ("x", {}, {"rules": []}, None, 1):
                with self.subTest(group=group, value=value):
                    self.assertTrue(self.reasons_for(self.form(self.workspace) | {group: value}))

    def test_requester_in_other_distro_or_with_dot_dot(self):
        """UT-TC-607-managed-17j: 別の distro の N と、.. を含む依頼元 P の管理形は管理形でない（理由名は固定しない）。"""
        require_attr(MODULE, "classify_global_permissions")
        for native in (native_root(self.workspace, "Other.Distro"), native_root(self.workspace, "Test.Distro-2"),
                       native_root(self.base / "wt-b" / ".." / "wt-a"), native_root(self.workspace / "..")):
            with self.subTest(native=native):
                self.assertTrue(self.reasons_for(expected_managed_form(native)))


if __name__ == "__main__":
    unittest.main()
