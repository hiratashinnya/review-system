"""UT-TC-607-managed（管理形の生成）: UT-TD-607-managed-14〜15。14a の期待は settings_fixtures.py（実装の正規表現・E・G を利用）、14b の deny の期待は CP の固定値。"""

import unittest
from pathlib import Path

from tests.agy_delegate.environment_preconditions import checked_temporary_directory
from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.permission_reason_cases import unsafe_distributions
from tests.agy_delegate.settings_fixtures import (CORPUS, CP_EXECUTION_NON_PACKAGES, CP_INSTRUCTION_PATHS,
                                                  distro_environment, expected_managed_form, native_root,
                                                  without_distro_environment)
from tests.agy_delegate.working_directory import working_directory
from tests.agy_delegate.worktree_layouts import WORKTREE_PATH_POSITIONS, add_linked, linked_worktrees_outside_s, make_main

MODULE = "agy_delegate.managed_permissions"


class ManagedPermissionsCase(unittest.TestCase):
    def setUp(self):
        self.base = checked_temporary_directory(self)
        self.main = make_main(self.base / "main")
        self.workspace = add_linked(self.main, self.base / "wt-a", "wt-a")
        self.other = add_linked(self.main, self.base / "wt-b", "wt-b")
        self.enterContext(distro_environment())

    def generate(self, workspace: Path) -> dict:
        managed_permissions = require_attr(MODULE, "managed_permissions")
        with no_child_processes():
            return managed_permissions(workspace)


class ManagedFormTest(ManagedPermissionsCase):
    def test_groups_and_rules_follow_cp(self):
        """UT-TC-607-managed-14a: allow は read/write と許可コマンド2規則、ask は空、deny は corpus・E・G。"""
        form = self.generate(self.workspace)
        expected = expected_managed_form(native_root(self.workspace))
        self.assertEqual(set(form), {"allow", "ask", "deny"})
        for group in ("allow", "ask", "deny"):
            with self.subTest(group=group):
                self.assertIsInstance(form[group], list)
                self.assertEqual(len(set(form[group])), len(form[group]), "規則の重複")
                self.assertEqual(set(form[group]), set(expected[group]))

    def test_deny_contains_cp_literals(self):
        """UT-TC-607-managed-14b: deny に CP が名指しする corpus・G の7件・E の package 以外の4件がある。"""
        native, deny = native_root(self.workspace), set(self.generate(self.workspace)["deny"])
        for item in {CORPUS} | CP_INSTRUCTION_PATHS | CP_EXECUTION_NON_PACKAGES:
            with self.subTest(item=item):
                self.assertIn(f"write_file({native}/{item})", deny)

    def test_native_root_is_wsl_localhost_form(self):
        """UT-TC-607-managed-14c: N は //wsl.localhost/<WSL_DISTRO_NAME>/<W の path>。"""
        native = native_root(self.workspace)
        allow = self.generate(self.workspace)["allow"]
        self.assertIn(f"read_file({native})", allow)
        self.assertIn(f"write_file({native})", allow)


class DeterminismTest(ManagedPermissionsCase):
    def test_generation_depends_only_on_workspace(self):
        """UT-TC-607-managed-15a: 同じ W から同じ規則。別の W の規則は別の N だけを指す。"""
        first = self.generate(self.workspace)
        self.assertEqual(first, self.generate(self.workspace))
        second = self.generate(self.other)
        own, foreign = native_root(self.other), native_root(self.workspace)
        for rule in second["allow"] + second["deny"]:
            if rule.startswith(("read_file(", "write_file(")):
                argument = rule[rule.index("(") + 1:-1]
                with self.subTest(rule=rule):
                    self.assertTrue(argument == own or argument.startswith(own + "/"))
                    self.assertFalse(argument == foreign or argument.startswith(foreign + "/"))

    def test_unchecked_workspace_is_rejected(self):
        """UT-TC-607-managed-15b: 相対・存在しない・symlink の別名・..・字種 S の外の W は ValueError（他の不正な W は 29a）。"""
        require_attr(MODULE, "managed_permissions")
        alias = self.base / "alias"
        alias.symlink_to(self.workspace)
        for workspace in (Path("wt-a"), self.base / "missing", alias, self.other / ".." / self.workspace.name):
            with self.subTest(workspace=str(workspace)), working_directory(self.base):
                with self.assertRaises(ValueError):
                    self.generate(workspace)
        for position in WORKTREE_PATH_POSITIONS:
            for char, workspace in linked_worktrees_outside_s(self.main, self.base, position):
                with self.subTest(position=position, char=char), self.assertRaises(ValueError):
                    self.generate(workspace)

    def test_unknown_distribution_is_rejected(self):
        """UT-TC-607-managed-15c: distro が無い・空・字種 S の外の文字を含むと N を作れない。"""
        require_attr(MODULE, "managed_permissions")
        with without_distro_environment(), self.assertRaises(ValueError):
            self.generate(self.workspace)
        for distro in unsafe_distributions():
            with self.subTest(distro=distro), distro_environment(distro), self.assertRaises(ValueError):
                self.generate(self.workspace)


if __name__ == "__main__":
    unittest.main()
