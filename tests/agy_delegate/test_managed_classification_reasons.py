"""UT-TC-607-managed（分類の理由: ask・allow・command・corpus・E・G）: UT-TD-607-managed-17a〜17e。

対象は agy_delegate.managed_classification。共通の前提は classification_case.py。
"""

import unittest

from tests.agy_delegate.classification_case import MODULE, ClassificationCase
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.permission_reason_cases import (ASK, COMMAND, CORPUS_MISSING, EXECUTION_MISSING,
                                                        INSTRUCTION_MISSING, TOO_BROAD, additional_file_targets)
from tests.agy_delegate.settings_fixtures import CORPUS, native_root


class ReasonTest(ClassificationCase):
    def test_ask_present(self):
        """UT-TC-607-managed-17a: ask が空でなければ settings_global_ask_present。"""
        native = native_root(self.workspace)
        self.assertEqual(self.reasons_for(self.changed("ask", add=[f"read_file({native})"])), {ASK})

    def test_allow_too_broad(self):
        """UT-TC-607-managed-17b: 対象が複数（W の中の部分 path を含む）・read と write の対象が違う・条件を満たさない既存 directory。"""
        native, other = native_root(self.workspace), native_root(self.other)
        cases = [("two-roots", self.changed("allow", add=[f"read_file({other})", f"write_file({other})"]), {TOO_BROAD}),
                 ("split-roots", self.changed("allow", remove=[f"write_file({native})"],
                                              add=[f"write_file({other})"]), {TOO_BROAD})]
        cases += [(extra, self.changed("allow", add=[extra]), expected)
                  for extra, expected in additional_file_targets(native)]
        (self.main / "sub").mkdir()
        cases += [(path, self.form(path), {TOO_BROAD}) for path in (self.main, self.base, self.main / "sub")]
        for name, permissions, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(self.reasons_for(permissions), expected)

    def test_command_not_read_only(self):
        """UT-TC-607-managed-17c: command の規則が管理形の2規則と違う（余分・欠落・改変）。"""
        commands = [rule for rule in self.form(self.workspace)["allow"] if rule.startswith("command(")]
        broad = "command(regex:^Get-ChildItem.*$)"
        for permissions in (self.changed("allow", add=["command(regex:.*)"]),
                            self.changed("allow", remove=commands[:1]),
                            self.changed("allow", remove=commands[:1], add=[broad])):
            with self.subTest(allow=len(permissions["allow"])):
                self.assertEqual(self.reasons_for(permissions), {COMMAND})

    def test_corpus_deny_missing(self):
        """UT-TC-607-managed-17d: 依頼元の doc-system-v2/nodes の deny が無ければ settings_global_corpus_deny_missing。"""
        rule = f"write_file({native_root(self.workspace)}/{CORPUS})"
        self.assertEqual(self.reasons_for(self.changed("deny", remove=[rule])), {CORPUS_MISSING})
        form = self.form(self.workspace)
        del form["deny"]
        self.assertEqual(self.reasons_for(form), {CORPUS_MISSING, EXECUTION_MISSING, INSTRUCTION_MISSING})

    def test_each_execution_and_instruction_deny_missing(self):
        """UT-TC-607-managed-17e: E の各要素・G の各要素の deny を1つずつ外すと、それぞれの理由。"""
        require_attr(MODULE, "classify_global_permissions")
        execution = require_attr("agy_delegate.managed_surfaces", "EXECUTION_SURFACE_PATHS")
        instruction = require_attr("agy_delegate.managed_surfaces", "AGENT_INSTRUCTION_PATHS")
        native = native_root(self.workspace)
        for items, reason in ((execution, EXECUTION_MISSING), (instruction, INSTRUCTION_MISSING)):
            for item in items:
                with self.subTest(item=item):
                    permissions = self.changed("deny", remove=[f"write_file({native}/{item})"])
                    self.assertEqual(self.reasons_for(permissions), {reason})


if __name__ == "__main__":
    unittest.main()
