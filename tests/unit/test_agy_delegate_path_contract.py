"""path_contract の契約検査（管理形の規則に入れる path の字種 S）。"""

import unittest
from dataclasses import replace

from agy_delegate.managed_permissions import managed_form
from tests.agy_delegate.settings_fixtures import native_root
from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic


class PathContractTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)

    def test_path_allowlist_rejects_unicode_quotes_tabs_and_shell_characters(self):
        for character in ('"', "\t", "’", "‘", "“", "”", "(", ")", "%", "\\"):
            with self.subTest(character=character), self.assertRaises(ValueError):
                managed_form(native_root(self.fake.workspace / ("bad" + character + "path")))
        self.assertTrue(managed_form(native_root(self.fake.workspace))["allow"])

    def test_requester_with_an_unsafe_path_never_runs(self):
        requester = self.fake.machine.add_worktree("bad(path)")
        result = run_synthetic(replace(self.fake.request(), workspace=requester))
        self.assertEqual((result.reasons, result.agy_launches), (["permission_path_invalid"], 0))
        self.assertFalse((requester / "tmp").exists())
