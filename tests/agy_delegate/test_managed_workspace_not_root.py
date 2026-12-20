"""UT-TC-607-managed（root でない directory と内側の worktree）: UT-TD-607-managed-03〜04。対象は agy_delegate.managed_workspace。

共通の前提は workspace_case.py。
"""

import unittest

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.workspace_case import CONTAINS, MODULE, NOT_LINKED, WorkspaceCase
from tests.agy_delegate.worktree_layouts import add_linked


class NotLinkedRootTest(WorkspaceCase):
    def test_directory_inside_main_or_linked_worktree(self):
        """UT-TC-607-managed-03a: 本体・linked worktree の中の root でない directory は workspace_not_linked_worktree。"""
        require_attr(MODULE, "workspace_reasons")
        for directory in (self.main / "sub", self.linked / "sub" / "deeper"):
            directory.mkdir(parents=True)
            with self.subTest(directory=directory.relative_to(self.base)):
                self.assertEqual(self.reasons(directory), {NOT_LINKED})
                self.assertIn("git worktree add", self.guidance_text([NOT_LINKED]))

    def test_directory_outside_any_repository(self):
        """UT-TC-607-managed-03b: どの repository にも属さない directory も workspace_not_linked_worktree。"""
        require_attr(MODULE, "workspace_reasons")
        plain = self.base / "plain"
        plain.mkdir()
        self.assertEqual(self.reasons(plain), {NOT_LINKED})

    def test_git_file_without_gitdir_prefix_or_symlink_is_not_root(self):
        """UT-TC-607-managed-03c: .git が別の接頭辞・半角空白の欠落・大文字小文字の違い・symlink なら root として扱わない。"""
        require_attr(MODULE, "workspace_reasons")
        wrong = self.base / "wrong-prefix"
        wrong.mkdir()
        (wrong / ".git").write_text(f"worktree: {self.main / '.git'}\n", encoding="utf-8")
        marker = (self.linked / ".git").read_bytes()
        variants = []
        for name, prefix in (("no-space", b"gitdir:"), ("capitalized", b"Gitdir: ")):
            variants.append(self.base / name)
            variants[-1].mkdir()
            (variants[-1] / ".git").write_bytes(marker.replace(b"gitdir: ", prefix, 1))
        linked_by_symlink = self.base / "symlinked-git"
        linked_by_symlink.mkdir()
        (linked_by_symlink / ".git").symlink_to(self.linked / ".git")
        for directory in (wrong, *variants, linked_by_symlink):
            with self.subTest(directory=directory.name):
                self.assertEqual(self.reasons(directory), {NOT_LINKED})


class ContainsOtherWorktreeTest(WorkspaceCase):
    def test_ancestor_and_descendant_are_judged_one_by_one(self):
        """UT-TC-607-managed-04a: 祖先の root は contains、子孫の root でない directory は not_linked と contains。"""
        require_attr(MODULE, "workspace_reasons")
        inner = add_linked(self.main, self.linked / "sub" / "wt-b", "wt-b")
        self.assertEqual(self.reasons(self.linked), {CONTAINS})
        self.assertEqual(self.reasons(self.linked / "sub"), {NOT_LINKED, CONTAINS})
        self.assertEqual(self.reasons(inner), set())

    def test_directory_holding_worktrees_reports_both(self):
        """UT-TC-607-managed-04b: 登録済み worktree を内側に含む root でない directory は2つの理由。"""
        require_attr(MODULE, "workspace_reasons")
        holder = self.main / ".claude" / "worktrees"
        add_linked(self.main, holder / "agent-y", "agent-y")
        self.assertEqual(self.reasons(holder), {NOT_LINKED, CONTAINS})


if __name__ == "__main__":
    unittest.main()
