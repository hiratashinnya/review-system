"""UT-TC-607-managed（依頼元の受理と本体の作業ツリーの拒否）: UT-TD-607-managed-01〜02。対象は agy_delegate.managed_workspace。

root でない directory と内側の worktree は test_managed_workspace_not_root.py、前提と副作用は
test_managed_workspace_preconditions.py。共通の前提は workspace_case.py。
"""

import unittest

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.workspace_case import CONTAINS, MAIN, MODULE, NOT_LINKED, WorkspaceCase
from tests.agy_delegate.worktree_layouts import add_linked, real_git_layout, real_git_worktree


class AcceptedWorkspaceTest(WorkspaceCase):
    def test_linked_worktree_root_is_accepted(self):
        """UT-TC-607-managed-01a: W/.git が「gitdir: 」で始まる通常 file の linked worktree root は理由なし。"""
        self.assertEqual(self.reasons(self.linked), set())

    def test_adding_unrelated_worktree_does_not_stop(self):
        """UT-TC-607-managed-01b: 外側に別の登録済み worktree（path の文字列が W で始まる兄弟を含む）を足しても理由なし（I7）。"""
        require_attr(MODULE, "workspace_reasons")
        add_linked(self.main, self.base / "wt-b", "wt-b")
        add_linked(self.main, self.base / "deep" / "wt-c", "wt-c")
        add_linked(self.main, self.base / "wt-a-sibling", "wt-a-sibling")
        self.assertEqual(self.reasons(self.linked), set())

    def test_real_git_layout(self):
        """UT-TC-607-managed-01c: 実 git の linked worktree は理由なし。本体は本体と内包の両方の理由。"""
        require_attr(MODULE, "workspace_reasons")
        main, linked = real_git_layout(self.base)
        nested = real_git_worktree(main, main / ".claude" / "worktrees" / "agent-r", "agent-r")
        self.assertEqual(self.reasons(linked), set())
        self.assertEqual(self.reasons(nested), set())
        self.assertEqual(self.reasons(main), {MAIN, CONTAINS})

    def test_linked_worktree_under_main_directory_is_accepted(self):
        """UT-TC-607-managed-01d: 本体の作業ツリーの directory の下（.claude/worktrees/<name>）の linked worktree root も理由なし。"""
        require_attr(MODULE, "workspace_reasons")
        nested = add_linked(self.main, self.main / ".claude" / "worktrees" / "agent-x", "agent-x")
        deeper = add_linked(self.main, self.main / "sub" / "deeper" / "agent-y", "agent-y")
        for workspace in (nested, deeper):
            with self.subTest(workspace=workspace.relative_to(self.base)):
                self.assertEqual(self.reasons(workspace), set())


class MainWorktreeTest(WorkspaceCase):
    def test_main_worktree_is_rejected_with_guidance(self):
        """UT-TC-607-managed-02a: W/.git が directory なら workspace_is_main_worktree と固定の案内。"""
        self.assertEqual(self.reasons(self.main), {MAIN})
        text = self.guidance_text([MAIN])
        for phrase in ("git worktree add", "--workspace", "linked worktree"):
            self.assertIn(phrase, text)
        self.assertNotRegex(text, r"(?:^|[\s'\"(（「])/", "案内に絶対 path を含めない（path を含めない固定文）")

    def test_guidance_is_the_same_fixed_text(self):
        """UT-TC-607-managed-02b: 案内は本体の作業ツリーと root でない directory で同じ固定文。"""
        self.assertEqual(self.guidance_text([MAIN]), self.guidance_text([NOT_LINKED]))
        self.assertEqual(self.guidance_text([MAIN]), self.guidance_text([NOT_LINKED, CONTAINS]))

    def test_main_worktree_containing_worktree_reports_both(self):
        """UT-TC-607-managed-02c: 本体の中に登録済み worktree があれば2つの理由を両方返す。"""
        require_attr(MODULE, "workspace_reasons")
        add_linked(self.main, self.main / ".claude" / "worktrees" / "agent-x", "agent-x")
        self.assertEqual(self.reasons(self.main), {MAIN, CONTAINS})


if __name__ == "__main__":
    unittest.main()
