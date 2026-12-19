"""UT-TC-607-managed（管理形の分類と副作用）: UT-TD-607-managed-16・18。対象は agy_delegate.managed_classification。

各理由は test_managed_classification_reasons.py と test_managed_classification_unrecognized.py（UT-TD-607-managed-17）。
"""

import hashlib
import unittest
from unittest.mock import patch

from tests.agy_delegate.classification_case import (ASK, CORPUS_MISSING, EXECUTION_MISSING, INSTRUCTION_MISSING,
                                                    MISSING_PERMISSIONS_REASONS, MODULE, ClassificationCase,
                                                    assert_allowed_reasons)
from tests.agy_delegate.managed_support import reason_set, require_attr
from tests.agy_delegate.settings_fixtures import CORPUS, global_document, native_root, write_settings
from tests.agy_delegate.worktree_layouts import add_linked


class ManagedFormTest(ClassificationCase):
    def test_workspace_form_is_managed(self):
        """UT-TC-607-managed-16a: W の管理形は理由なし、write_root は W、settings_sha256 は bytes の SHA-256。"""
        raw = write_settings(self.settings, global_document(self.form(self.workspace)))
        result = self.classify()
        self.assertEqual(tuple(result.reasons), ())
        self.assertEqual(result.write_root, self.workspace)
        self.assertEqual(result.settings_sha256, hashlib.sha256(raw).hexdigest())

    def test_other_or_missing_requester_form_is_managed(self):
        """UT-TC-607-managed-16b: 別の依頼元 P の管理形も管理形（P は条件を満たす root か、存在しない directory）。"""
        require_attr(MODULE, "classify_global_permissions")
        for requester in (self.other, self.base / "gone" / "wt-z"):
            with self.subTest(requester=requester.name):
                write_settings(self.settings, global_document(self.form(requester)))
                result = self.classify()
                self.assertEqual(tuple(result.reasons), ())
                self.assertEqual(result.write_root, requester)

    def test_groups_compare_as_sets(self):
        """UT-TC-607-managed-16c: 規則の重複・並びの違い・ask の省略は同じ管理形として扱う。"""
        form = self.form(self.workspace)
        variant = {"allow": list(reversed(form["allow"])) + form["allow"][:1],
                   "deny": list(reversed(form["deny"])) + form["deny"][-1:]}
        self.assertEqual(self.reasons_for(variant), set())
        self.assertEqual(self.classify().write_root, self.workspace)

    def test_missing_or_empty_permissions_are_not_managed(self):
        """UT-TC-607-managed-16d: permissions が無い・空の global は管理形ではなく、読めた bytes の SHA-256 を返す。"""
        require_attr(MODULE, "classify_global_permissions")
        for document in (global_document(None), global_document({})):
            with self.subTest(document=sorted(document)):
                raw = write_settings(self.settings, document)
                result = self.classify()
                assert_allowed_reasons(self, reason_set(self, result.reasons), MISSING_PERMISSIONS_REASONS)
                self.assertIsNone(result.write_root)
                self.assertEqual(result.settings_sha256, hashlib.sha256(raw).hexdigest())


class CombinedAndSideEffectTest(ClassificationCase):
    def test_all_reasons_are_returned(self):
        """UT-TC-607-managed-18a: 複数に当たれば全部を返す。"""
        native = native_root(self.workspace)
        form = self.form(self.workspace)
        form["ask"] = [f"read_file({native})"]
        form["deny"] = [rule for rule in form["deny"]
                        if rule not in (f"write_file({native}/{CORPUS})", f"write_file({native}/.git)",
                                        f"write_file({native}/AGENTS.md)")]
        self.assertEqual(self.reasons_for(form),
                         {ASK, CORPUS_MISSING, EXECUTION_MISSING, INSTRUCTION_MISSING})

    def test_classification_reads_only(self):
        """UT-TC-607-managed-18b: 分類は書かない（bytes・mtime・inode・directory の中身が不変）。子プロセスなし。"""
        require_attr(MODULE, "classify_global_permissions")
        for document in (global_document(self.form(self.workspace)), b"not json"):
            with self.subTest(kind=type(document).__name__):
                raw = write_settings(self.settings, document)
                before = self.settings.stat()
                self.classify()
                after = self.settings.stat()
                self.assertEqual(self.settings.read_bytes(), raw)
                self.assertEqual((before.st_ino, before.st_mtime_ns), (after.st_ino, after.st_mtime_ns))
                self.assertEqual(sorted(p.name for p in self.settings.parent.iterdir()), ["settings.json"])

    def test_time_and_new_worktrees_do_not_change_result(self):
        """UT-TC-607-managed-18c: 時刻の経過と worktree の追加だけでは結果が変わらない（I7）。"""
        write_settings(self.settings, global_document(self.form(self.workspace)))
        with patch("time.time", return_value=4102444800.0), patch("time.time_ns", return_value=4102444800 * 10**9):
            later = self.classify()
        add_linked(self.main, self.base / "wt-new", "wt-new")
        self.assertEqual(tuple(later.reasons), ())
        self.assertEqual(self.classify().write_root, self.workspace)


if __name__ == "__main__":
    unittest.main()
