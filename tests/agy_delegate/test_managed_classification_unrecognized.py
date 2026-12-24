"""UT-TC-607-managed（分類の理由: 上の分類に当たらない差・読めない設定）: UT-TD-607-managed-17f〜17j。

対象は agy_delegate.managed_classification。共通の前提は classification_case.py。
"""

import hashlib
import unittest

from tests.agy_delegate.classification_case import MODULE, ClassificationCase
from tests.agy_delegate.global_settings_cases import invalid_global_cases, stage_global
from tests.agy_delegate.managed_support import reason_set, require_attr
from tests.agy_delegate.permission_reason_cases import (INVALID, UNRECOGNIZED, invalid_requester_cases, malformed_group_cases,
                                                        nonobject_permissions_documents, other_allow_operations)
from tests.agy_delegate.settings_fixtures import (DISTRO, distro_environment, global_document, native_root,
                                                 without_distro_environment, write_settings)


class UnrecognizedTest(ClassificationCase):
    def test_unrecognized_differences(self):
        """UT-TC-607-managed-17f: 余分な deny、未知の群、allow の省略や read_file・write_file の片方の欠落。"""
        self.assert_reason_inputs("17f")

    def test_unreadable_or_invalid(self):
        """UT-TC-607-managed-17g: 不在・directory・symlink、JSON・UTF-8・重複 key、最上位または permissions の非 object は unreadable_or_invalid。"""
        require_attr(MODULE, "classify_global_permissions")
        target = self.base / "cfg" / "real.json"
        valid = global_document(self.form(self.workspace))
        write_settings(target, valid)
        documents = invalid_global_cases(valid) | nonobject_permissions_documents()
        for name, document in documents.items():
            with self.subTest(case=name):
                stage_global(self.settings, document, target)
                digest = hashlib.sha256(document).hexdigest() if isinstance(document, bytes) else None
                self.assert_invalid(digest)

    def assert_invalid(self, digest):
        result = self.classify()
        self.assertEqual(reason_set(self, result.reasons), {INVALID})
        self.assertIsNone(result.write_root)
        self.assertEqual(result.settings_sha256, digest)

    def test_other_operations_in_allow(self):
        """UT-TC-607-managed-17h: allow に別の操作を足すと管理形でない。理由は J23 の該当集合に限る。"""
        require_attr(MODULE, "classify_global_permissions")
        native = native_root(self.workspace)
        for extra, expected in other_allow_operations(native):
            with self.subTest(extra=extra):
                self.assertEqual(self.reasons_for(self.changed("allow", add=[extra])), expected)

    def test_groups_that_are_not_lists(self):
        """UT-TC-607-managed-17i: 非 list の群と文字列でない群の要素は unrecognized（J23・J39）。"""
        require_attr(MODULE, "classify_global_permissions")
        for case, form, expected in malformed_group_cases(self.form(self.workspace)):
            with self.subTest(case=case):
                self.assertEqual(self.reasons_for(form), expected)

    def test_requester_in_other_distro_or_with_dot_dot(self):
        """UT-TC-607-managed-17j: 別 distro、..、字種 S の外を含む P（既存・不在）、distro の不在・空・S の外を拒否（J23・J37）。"""
        require_attr(MODULE, "classify_global_permissions")
        for case, form, distro, expected in invalid_requester_cases(self.main, self.base, self.workspace):
            with self.subTest(case=case), distro_environment(DISTRO if distro is None else distro):
                self.assertEqual(self.reasons_for(form), expected)
        form = self.form(self.workspace)
        with self.subTest(case="missing-distro"), without_distro_environment():
            self.assertEqual(self.reasons_for(form), {UNRECOGNIZED})


if __name__ == "__main__":
    unittest.main()
