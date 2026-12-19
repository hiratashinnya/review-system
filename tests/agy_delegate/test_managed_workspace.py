"""UT-TC-607-managed（依頼元の検証）: UT-TD-607-managed-01〜06。対象は agy_delegate.managed_workspace。

設計は agy_delegate/verify/designs/UT-TD-607-managed.md。全試験は最初に require_attr で対象を取る。
"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.worktree_layouts import add_linked, make_main, real_git_layout, tree_snapshot

MODULE = "agy_delegate.managed_workspace"
MAIN = "workspace_is_main_worktree"
NOT_LINKED = "workspace_not_linked_worktree"
CONTAINS = "workspace_contains_other_worktree"


class WorkspaceCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.main = make_main(self.base / "main")
        self.linked = add_linked(self.main, self.base / "wt-a", "wt-a")

    def reasons(self, workspace: Path) -> set[str]:
        workspace_reasons = require_attr(MODULE, "workspace_reasons")
        with no_child_processes():
            return reason_set(self, workspace_reasons(workspace))

    def guidance_text(self, reasons) -> str:
        guidance = require_attr(MODULE, "workspace_guidance")(tuple(reasons))
        self.assertIsInstance(guidance, (tuple, list))
        self.assertTrue(guidance, "本体の作業ツリー・root でない directory には案内が要る")
        for line in guidance:
            self.assertIsInstance(line, str)
        return "\n".join(guidance)

    def assert_not_accepted(self, workspace) -> None:
        workspace_reasons = require_attr(MODULE, "workspace_reasons")
        try:
            with no_child_processes():
                reasons = workspace_reasons(workspace)
        except ValueError:
            return
        self.assertTrue(reason_set(self, reasons), f"前提を満たさない依頼元を受け付けた: {workspace}")


class AcceptedWorkspaceTest(WorkspaceCase):
    def test_linked_worktree_root_is_accepted(self):
        """UT-TC-607-managed-01a: W/.git が「gitdir: 」で始まる通常 file の linked worktree root は理由なし。"""
        self.assertEqual(self.reasons(self.linked), set())

    def test_adding_unrelated_worktree_does_not_stop(self):
        """UT-TC-607-managed-01b: 外側に別の登録済み worktree を足しても理由なし（I7 の worktree の追加）。"""
        require_attr(MODULE, "workspace_reasons")
        add_linked(self.main, self.base / "wt-b", "wt-b")
        add_linked(self.main, self.base / "deep" / "wt-c", "wt-c")
        self.assertEqual(self.reasons(self.linked), set())

    def test_real_git_layout(self):
        """UT-TC-607-managed-01c: 実 git の linked worktree は理由なし、本体は workspace_is_main_worktree。"""
        require_attr(MODULE, "workspace_reasons")
        main, linked = real_git_layout(self.base)
        self.assertEqual(self.reasons(linked), set())
        self.assertIn(MAIN, self.reasons(main))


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
        """UT-TC-607-managed-03c: .git が「gitdir: 」で始まらない file や symlink なら root として扱わない。"""
        require_attr(MODULE, "workspace_reasons")
        wrong = self.base / "wrong-prefix"
        wrong.mkdir()
        (wrong / ".git").write_text(f"worktree: {self.main / '.git'}\n", encoding="utf-8")
        linked_by_symlink = self.base / "symlinked-git"
        linked_by_symlink.mkdir()
        (linked_by_symlink / ".git").symlink_to(self.linked / ".git")
        for directory in (wrong, linked_by_symlink):
            with self.subTest(directory=directory.name):
                self.assertIn(NOT_LINKED, self.reasons(directory))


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


class UncheckedInputTest(WorkspaceCase):
    def test_inputs_outside_the_precondition_are_not_accepted(self):
        """UT-TC-607-managed-05a: 相対・存在しない・symlink の別名・.. を含む path は受け付けない。"""
        require_attr(MODULE, "workspace_reasons")
        alias = self.base / "alias"
        alias.symlink_to(self.linked)
        for workspace in (Path("wt-a"), self.base / "missing", alias,
                          Path(f"{self.linked}/../wt-a")):
            with self.subTest(workspace=str(workspace)):
                self.assert_not_accepted(workspace)

    def test_unsafe_characters_are_not_accepted(self):
        """UT-TC-607-managed-05b: 字種 S の外の文字を含む linked worktree root は受け付けない。"""
        require_attr(MODULE, "workspace_reasons")
        for index, name in enumerate(("a'b", "a;b", "a$b", "a#b")):
            workspace = add_linked(self.main, self.base / name, f"unsafe-{index}")
            with self.subTest(name=name):
                self.assert_not_accepted(workspace)


class NoSideEffectTest(WorkspaceCase):
    def test_validation_creates_nothing_and_launches_nothing(self):
        """UT-TC-607-managed-06a: 検証の前後で配置の木が同じ（W/tmp・lock・記録を作らない）。子プロセスなし。"""
        require_attr(MODULE, "workspace_reasons")
        add_linked(self.main, self.linked / "nested", "nested")
        (self.main / "sub").mkdir()
        before = tree_snapshot(self.base)
        for workspace in (self.main, self.main / "sub", self.linked, self.base):
            self.reasons(workspace)
        self.assertEqual(tree_snapshot(self.base), before)


if __name__ == "__main__":
    unittest.main()
