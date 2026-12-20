"""UT-TC-607-managed（run の切替）: UT-TD-607-managed-20。対象は agy_delegate.managed_switch の switch_managed_permissions。

書込（setup apply 用）は test_managed_switch_write.py、置換と読み直しは test_managed_switch_replacement.py。
"""

import unittest

from tests.agy_delegate.global_settings_cases import file_state, invalid_global_cases, stage_global
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.permission_reason_cases import (ASK, COMMAND, INVALID, UNRECOGNIZED, absent_or_empty_permissions,
                                                        additional_file_targets, invalid_requester_cases,
                                                        malformed_group_cases, nonobject_permissions_documents,
                                                        other_allow_operations)
from tests.agy_delegate.settings_fixtures import (DISTRO, credit_variants, distro_environment, global_document,
                                                  native_root, normalized_managed_form, without_distro_environment,
                                                  write_settings)
from tests.agy_delegate.switch_case import MODULE, SwitchCase


class SwitchTest(SwitchCase):
    def test_switch_from_other_requester(self):
        """UT-TC-607-managed-20a: 別の依頼元（存在しない P を含む）の管理形から W へ切り替え、permissions 以外（useG1Credits の各値）は変えない。"""
        require_attr(MODULE, "switch_managed_permissions")
        for requester in (self.other, self.base / "gone" / "wt-z"):
            for credits, original in credit_variants(global_document(self.form(requester))):
                with self.subTest(requester=requester.name, useG1Credits=credits):
                    write_settings(self.settings, original)
                    self.assertEqual(self.call("switch_managed_permissions"), set())
                    self.assert_workspace_form()
                    self.assert_other_members(original)

    def test_switch_does_not_write_when_already_workspace_form(self):
        """UT-TC-607-managed-20b: 既に W の管理形（allow・deny の並び・重複、ask の省略を含む）なら2回とも書かない。"""
        form = normalized_managed_form(self.form(self.workspace))
        raw = write_settings(self.settings, global_document(form))
        before = self.settings.stat()
        for _ in range(2):
            self.assertEqual(self.call("switch_managed_permissions"), set())
        after = self.settings.stat()
        self.assertEqual(self.settings.read_bytes(), raw)
        self.assertEqual((before.st_ino, before.st_mtime_ns), (after.st_ino, after.st_mtime_ns))

    def test_switch_refuses_unmanaged_settings(self):
        """UT-TC-607-managed-20c: 現在が管理形でなければ書かず、distro の不在（J37）も分類と同じ理由を返す。"""
        valid = global_document(self.form(self.other))
        asking = valid["permissions"] | {"ask": ["read_file(C:/)"]}
        broad = self.form(self.other)
        broad["allow"].append("command(regex:.*)")
        for permissions, reason in ((asking, ASK), (broad, COMMAND)):
            with self.subTest(reason=reason):
                self.assert_document_refused(global_document(permissions), {reason})
        for case, document, expected in absent_or_empty_permissions():
            with self.subTest(case=case):
                self.assert_document_refused(document, expected)
        for case, form, expected in malformed_group_cases(self.form(self.workspace)):
            with self.subTest(case=case):
                self.assert_document_refused(global_document(form), expected)
        for case, form, distro, expected in invalid_requester_cases(self.main, self.base, self.workspace):
            with self.subTest(case=case), distro_environment(DISTRO if distro is None else distro):
                self.assert_document_refused(global_document(form), expected)
        with self.subTest(case="missing-distro"), without_distro_environment():
            self.assert_document_refused(valid, {UNRECOGNIZED})
        target = self.settings.with_name("real.json")
        write_settings(target, valid)
        target_before = file_state(target)
        invalid = invalid_global_cases(valid) | nonobject_permissions_documents()
        for name, content in invalid.items():
            with self.subTest(case=name):
                stage_global(self.settings, content, target)
                self.assert_refused({INVALID})
                self.assertEqual(file_state(target), target_before)

    def test_switch_refuses_workspace_form_with_extra_allow(self):
        """UT-TC-607-managed-20e: W の管理形に余分な allow（別の操作・W の中の部分 path）を足した設定でも、書かずに理由を返す。"""
        require_attr(MODULE, "switch_managed_permissions")
        native = native_root(self.workspace)
        cases = [*other_allow_operations(native), *additional_file_targets(native)]
        for extra, expected in cases:
            with self.subTest(extra=extra):
                form = self.form(self.workspace)
                form["allow"].append(extra)
                self.assert_document_refused(global_document(form), expected)

    def test_second_switch_after_writing_is_noop(self):
        """UT-TC-607-managed-20d: 切り替えた後の2回目の切替は書かない。"""
        require_attr(MODULE, "switch_managed_permissions")
        write_settings(self.settings, global_document(self.form(self.other)))
        self.call("switch_managed_permissions")
        first = self.settings.stat()
        self.assertEqual(self.call("switch_managed_permissions"), set())
        self.assertEqual(first.st_ino, self.settings.stat().st_ino)
        self.assertEqual(first.st_mtime_ns, self.settings.stat().st_mtime_ns)


if __name__ == "__main__":
    unittest.main()
