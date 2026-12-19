"""現在の設定の分類の試験の共通の前提（依頼元の配置・global の置き場・分類の呼出し）。試験の支援。

対象は agy_delegate.managed_classification の classify_global_permissions(settings_path)。
結果の属性 reasons・write_root・settings_sha256 を見る。
"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.settings_fixtures import (distro_environment, expected_managed_form, global_document,
                                                  native_root, write_settings)
from tests.agy_delegate.worktree_layouts import add_linked, make_main

MODULE = "agy_delegate.managed_classification"
ASK = "settings_global_ask_present"
TOO_BROAD = "settings_global_allow_too_broad"
COMMAND = "settings_global_command_not_read_only"
CORPUS_MISSING = "settings_global_corpus_deny_missing"
EXECUTION_MISSING = "settings_global_execution_deny_missing"
INSTRUCTION_MISSING = "settings_global_instruction_deny_missing"
UNRECOGNIZED = "settings_global_unrecognized"
INVALID = "settings_global_unreadable_or_invalid"
DENIES_MISSING = frozenset({CORPUS_MISSING, EXECUTION_MISSING, INSTRUCTION_MISSING})
EXTRA_ALLOW_REASONS = frozenset({UNRECOGNIZED, TOO_BROAD})
NON_LIST_REASONS = {
    "allow": EXTRA_ALLOW_REASONS | {INVALID, COMMAND},
    "ask": EXTRA_ALLOW_REASONS | {INVALID},
    "deny": EXTRA_ALLOW_REASONS | {INVALID} | DENIES_MISSING,
}
INVALID_REQUESTER_REASONS = EXTRA_ALLOW_REASONS | {COMMAND} | DENIES_MISSING
MISSING_PERMISSIONS_REASONS = frozenset({INVALID, UNRECOGNIZED, COMMAND}) | DENIES_MISSING


def assert_allowed_reasons(test, actual: set[str], allowed: frozenset[str]) -> None:
    test.assertTrue(actual, "拒否の理由が空")
    test.assertLessEqual(actual, allowed)


class ClassificationCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.main = make_main(self.base / "main")
        self.workspace = add_linked(self.main, self.base / "wt-a", "wt-a")
        self.other = add_linked(self.main, self.base / "wt-b", "wt-b")
        (self.base / "cfg").mkdir()
        self.settings = self.base / "cfg" / "settings.json"
        environment = distro_environment()
        environment.start()
        self.addCleanup(environment.stop)

    def classify(self):
        classify_global_permissions = require_attr(MODULE, "classify_global_permissions")
        with no_child_processes():
            return classify_global_permissions(self.settings)

    def form(self, path: Path) -> dict:
        require_attr(MODULE, "classify_global_permissions")
        return expected_managed_form(native_root(path))

    def changed(self, group: str, remove=(), add=()) -> dict:
        """W の管理形の group から remove を除き add を足した permissions。"""
        form = self.form(self.workspace)
        form[group] = [rule for rule in form[group] if rule not in remove] + list(add)
        return form

    def reasons_for(self, permissions) -> set[str]:
        require_attr(MODULE, "classify_global_permissions")
        write_settings(self.settings, global_document(permissions))
        result = self.classify()
        reasons = reason_set(self, result.reasons)
        if reasons:
            self.assertIsNone(result.write_root, "管理形でないのに write_root がある")
        return reasons
