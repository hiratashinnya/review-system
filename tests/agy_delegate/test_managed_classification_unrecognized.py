"""UT-TC-607-managed（分類の理由: 上の分類に当たらない差・読めない設定）: UT-TD-607-managed-17f〜17j。

対象は agy_delegate.managed_classification。共通の前提は classification_case.py。
"""

import hashlib
import unittest

from tests.agy_delegate.classification_case import (ASK, EXTRA_ALLOW_REASONS, INVALID, INVALID_REQUESTER_REASONS,
                                                    MODULE, NON_LIST_REASONS, UNRECOGNIZED,
                                                    ClassificationCase, assert_allowed_reasons)
from tests.agy_delegate.global_settings_cases import (UNREADABLE_CASES, duplicate_permissions_documents,
                                                      stage_global)
from tests.agy_delegate.managed_support import reason_set, require_attr
from tests.agy_delegate.settings_fixtures import (command_rules, expected_managed_form, global_document,
                                                  native_root, write_settings)
from tests.agy_delegate.worktree_layouts import linked_worktrees_outside_s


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
        valid = global_document(self.form(self.workspace))
        write_settings(target, valid)
        documents = {"syntax": b"not json", "top-level": b"[]", "list": b'{"permissions": []}',
                     "string": b'{"permissions": "x"}', "encoding": b"\xff"}
        documents.update(duplicate_permissions_documents(valid))
        for name, document in documents.items():
            with self.subTest(case=name):
                stage_global(self.settings, document, target)
                self.assert_invalid(hashlib.sha256(document).hexdigest())
        for case in UNREADABLE_CASES:
            with self.subTest(case=case):
                stage_global(self.settings, case, target)
                self.assert_invalid(None)

    def assert_invalid(self, digest):
        result = self.classify()
        self.assertEqual(reason_set(self, result.reasons), {INVALID})
        self.assertIsNone(result.write_root)
        self.assertEqual(result.settings_sha256, digest)

    def test_other_operations_in_allow(self):
        """UT-TC-607-managed-17h: allow に別の操作を足すと管理形でない。理由は J23 の該当集合に限る。"""
        require_attr(MODULE, "classify_global_permissions")
        native = native_root(self.workspace)
        for extra in ("read_url(https://example.invalid)", f"read_url({native})", "execute_url(https://example.invalid)",
                      "mcp(example-server)", f"unsandboxed({native})", "unsandboxed(*)"):
            with self.subTest(extra=extra):
                assert_allowed_reasons(self, self.reasons_for(self.changed("allow", add=[extra])),
                                       EXTRA_ALLOW_REASONS)

    def test_groups_that_are_not_lists(self):
        """UT-TC-607-managed-17i: 群が list でない JSON は管理形でない。理由は群と値ごとに J23 の範囲に限る。"""
        require_attr(MODULE, "classify_global_permissions")
        for group in ("allow", "ask", "deny"):
            for value in ("x", {}, {"rules": []}, None, 1):
                with self.subTest(group=group, value=value):
                    allowed = NON_LIST_REASONS[group]
                    if group == "ask" and value:
                        allowed = allowed | {ASK}
                    assert_allowed_reasons(self, self.reasons_for(self.form(self.workspace) | {group: value}), allowed)

    def test_requester_in_other_distro_or_with_dot_dot(self):
        """UT-TC-607-managed-17j: 別 distro、..、字種 S の外を含む P は管理形でない。理由は J23 の範囲に限る。"""
        require_attr(MODULE, "classify_global_permissions")
        for native in (native_root(self.workspace, "Other.Distro"), native_root(self.workspace, "Test.Distro-2"),
                       native_root(self.base / "wt-b" / ".." / "wt-a"), native_root(self.workspace / "..")):
            with self.subTest(native=native):
                assert_allowed_reasons(self, self.reasons_for(expected_managed_form(native)), INVALID_REQUESTER_REASONS)
        for char, requester in linked_worktrees_outside_s(self.main, self.base):
            with self.subTest(char=char):
                native = native_root(requester)
                try:
                    commands = command_rules(native)
                except ValueError:
                    commands = command_rules(native_root(self.workspace))
                permissions = expected_managed_form(native, commands=commands)
                assert_allowed_reasons(self, self.reasons_for(permissions), INVALID_REQUESTER_REASONS)


if __name__ == "__main__":
    unittest.main()
