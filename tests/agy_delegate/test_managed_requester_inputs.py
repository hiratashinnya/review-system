"""UT-TC-607-managed（依頼元 W を受け取る関数の入力）: UT-TD-607-managed-29。

対象は agy_delegate.managed_permissions の managed_permissions と、agy_delegate.managed_switch の
write_managed_permissions・switch_managed_permissions。不正な W と N を作れない distro は ValueError で断り、書かない（J32）。
共通の前提は switch_case.py。
"""

import unittest
from pathlib import Path

from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.permission_reason_cases import unsafe_distributions
from tests.agy_delegate.settings_fixtures import (distro_environment, global_document, without_distro_environment,
                                                 write_settings)
from tests.agy_delegate.switch_case import MODULE, SwitchCase
from tests.agy_delegate.working_directory import working_directory
from tests.agy_delegate.worktree_layouts import (WORKTREE_PATH_POSITIONS, add_linked, linked_worktrees_outside_s,
                                                tree_snapshot)

WRITERS = ("write_managed_permissions", "switch_managed_permissions")


class RequesterInputTest(SwitchCase):
    def calls(self) -> dict:
        """W を取る3関数を (W) で呼ぶ形にそろえる。書く2関数の settings は self.settings。"""
        generate = require_attr("agy_delegate.managed_permissions", "managed_permissions")
        calls = {"managed_permissions": generate}
        for name in WRITERS:
            calls[name] = lambda workspace, function=require_attr(MODULE, name): function(self.settings, workspace)
        return calls

    def invalid_workspaces(self):
        """依頼元の条件を満たさない W（本体・root でない directory・内包）と、前提の外の W（相対・不在・別名・..・字種 S の外）。"""
        (self.main / "sub").mkdir()
        holder = add_linked(self.main, self.base / "holder", "holder")
        add_linked(self.main, holder / "inner", "inner")
        alias = self.base / "alias"
        alias.symlink_to(self.workspace)
        yield from (("main", self.main), ("not-root", self.main / "sub"), ("contains", holder),
                    ("relative", Path(self.workspace.name)), ("missing", self.base / "missing"), ("alias", alias),
                    ("dot-dot", self.other / ".." / self.workspace.name))
        for position in WORKTREE_PATH_POSITIONS:
            for char, workspace in linked_worktrees_outside_s(self.main, self.base, position):
                yield (position, char), workspace

    def test_invalid_requester_is_refused_without_writing(self):
        """UT-TC-607-managed-29a: 不正な W は3関数とも ValueError。設定（現在は別の P の管理形）・設定の directory・W の中を変えない。"""
        calls = self.calls()
        write_settings(self.settings, global_document(self.form(self.other)))
        before = file_state(self.settings)
        for case, workspace in list(self.invalid_workspaces()):
            directory = self.base / workspace
            inside = tree_snapshot(directory) if directory.is_dir() else None
            for name, call in calls.items():
                with self.subTest(function=name, case=case):
                    with working_directory(self.base), no_child_processes(), self.assertRaises(ValueError):
                        call(workspace)
                    self.assertEqual(file_state(self.settings), before)
                    self.assertEqual(self.listing(), ["settings.json"])
                    if inside is not None:
                        self.assertEqual(tree_snapshot(directory), inside)

    def test_unknown_distribution_is_refused_without_writing(self):
        """UT-TC-607-managed-29b: distro が無い・空・字種 S の外なら write_managed_permissions は ValueError で書かない（15c と同じ入力）。"""
        write = require_attr(MODULE, "write_managed_permissions")
        write_settings(self.settings, global_document(self.form(self.other)))
        before = file_state(self.settings)
        environments = [("absent", without_distro_environment())]
        environments += [(distro, distro_environment(distro)) for distro in unsafe_distributions()]
        for name, environment in environments:
            with self.subTest(distro=name):
                with environment, no_child_processes(), self.assertRaises(ValueError):
                    write(self.settings, self.workspace)
                self.assertEqual(file_state(self.settings), before)
                self.assertEqual(self.listing(), ["settings.json"])

    def test_functions_write_only_the_settings_directory(self):
        """UT-TC-607-managed-29c: 正しい W でも、3関数は W と他の配置に何も作らない。書くのは settings.json の置換だけ（I3）。"""
        calls = self.calls()
        outside = self.tree_outside_settings()
        for name, call in calls.items():
            with self.subTest(function=name):
                write_settings(self.settings, global_document(self.form(self.other)))
                with no_child_processes():
                    call(self.workspace)
                self.assertEqual(self.tree_outside_settings(), outside)
                self.assertEqual(self.listing(), ["settings.json"])

    def tree_outside_settings(self) -> dict:
        return {path: content for path, content in tree_snapshot(self.base).items() if not path.startswith("cfg")}


if __name__ == "__main__":
    unittest.main()
