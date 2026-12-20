"""設定の書込と切替の試験の共通の前提（依頼元の配置・global の置き場・呼出しと照合）。試験の支援。

対象は agy_delegate.managed_switch。write_managed_permissions(settings_path, workspace) は現在の分類に依らず
W の管理形を書く（setup apply 用）。switch_managed_permissions は現在がある依頼元の管理形のときだけ W へ切り替える（run 用）。
"""

import json
import os
import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.settings_fixtures import distro_environment, expected_managed_form, native_root, write_settings
from tests.agy_delegate.worktree_layouts import add_linked, make_main

MODULE = "agy_delegate.managed_switch"
CLASSIFY = ("agy_delegate.managed_classification", "classify_global_permissions")
UNVERIFIED = "settings_global_write_unverified"
REAL_REPLACE, REAL_RENAME = os.replace, os.rename


class SwitchCase(unittest.TestCase):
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

    def call(self, name: str):
        function = require_attr(MODULE, name)
        with no_child_processes():
            return reason_set(self, function(self.settings, self.workspace))

    def form(self, path: Path) -> dict:
        require_attr(MODULE, "switch_managed_permissions")
        return expected_managed_form(native_root(path))

    def loaded(self) -> dict:
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def assert_workspace_form(self) -> None:
        result = require_attr(*CLASSIFY)(self.settings)
        self.assertEqual(tuple(result.reasons), ())
        self.assertEqual(result.write_root, self.workspace)

    def assert_document_refused(self, document, expected: set[str]) -> None:
        write_settings(self.settings, document)
        self.assert_refused(expected)

    def assert_refused(self, expected: set[str]) -> None:
        before, entries = file_state(self.settings), self.listing()
        classify = require_attr(*CLASSIFY)
        with no_child_processes():
            result = classify(self.settings)
        reasons = reason_set(self, result.reasons)
        switched = self.call("switch_managed_permissions")
        self.assertEqual(file_state(self.settings), before)
        self.assertEqual(self.listing(), entries)
        self.assertEqual(switched, expected)
        self.assertEqual(reasons, expected)
        self.assertIsNone(result.write_root)

    def assert_other_members(self, original: dict) -> None:
        current = self.loaded()
        current.pop("permissions", None)
        self.assertEqual(current, {key: value for key, value in original.items() if key != "permissions"})

    def listing(self) -> list[str]:
        return sorted(path.name for path in self.settings.parent.iterdir())
