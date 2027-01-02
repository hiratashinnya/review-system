"""現在の設定の分類の試験の共通の前提（依頼元の配置・global の置き場・分類の呼出し）。試験の支援。

対象は agy_delegate.managed_classification の classify_global_permissions(settings_path)。
結果の属性 reasons・write_root・settings_sha256 を見る。
"""

import unittest
from pathlib import Path

from tests.agy_delegate.classification_reason_inputs import reason_inputs
from tests.agy_delegate.environment_preconditions import checked_temporary_directory
from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.settings_fixtures import (distro_environment, expected_managed_form, global_document,
                                                  native_root, write_settings)
from tests.agy_delegate.worktree_layouts import add_linked, make_main

MODULE = "agy_delegate.managed_classification"


class ClassificationCase(unittest.TestCase):
    def setUp(self):
        self.base = checked_temporary_directory(self)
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

    def assert_reason_inputs(self, branch: str) -> None:
        """classification_reason_inputs.py の枝番 branch の各入力で、理由が認める集合と一致する（切替の 20f と同じ入力）。"""
        require_attr(MODULE, "classify_global_permissions")
        for name, permissions, expected in reason_inputs(self.main, self.base, self.workspace, self.other)[branch]:
            with self.subTest(case=name):
                self.assertEqual(self.reasons_for(permissions), expected)
