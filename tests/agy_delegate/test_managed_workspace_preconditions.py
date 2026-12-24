"""UT-TC-607-managed（依頼元の前提と副作用の無さ）: UT-TD-607-managed-05〜06。対象は agy_delegate.managed_workspace。

共通の前提は workspace_case.py。
"""

import unittest
from pathlib import Path

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.working_directory import working_directory
from tests.agy_delegate.workspace_case import MODULE, WorkspaceCase
from tests.agy_delegate.worktree_layouts import (WORKTREE_PATH_POSITIONS, add_linked, linked_worktrees_outside_s,
                                                tree_snapshot)


class UncheckedInputTest(WorkspaceCase):
    def test_inputs_outside_the_precondition_are_not_accepted(self):
        """UT-TC-607-managed-05a: 相対・存在しない・symlink の別名・.. を含む path は受け付けない。"""
        require_attr(MODULE, "workspace_reasons")
        alias = self.base / "alias"
        alias.symlink_to(self.linked)
        for workspace in (Path("wt-a"), self.base / "missing", alias,
                          Path(f"{self.linked}/../wt-a")):
            with self.subTest(workspace=str(workspace)), working_directory(self.base):
                self.assert_invalid_input(workspace)

    def test_unsafe_characters_are_not_accepted(self):
        """UT-TC-607-managed-05b: 祖先・中間・root に字種 S の外の文字を含む W を拒否する。"""
        require_attr(MODULE, "workspace_reasons")
        for position in WORKTREE_PATH_POSITIONS:
            for char, workspace in linked_worktrees_outside_s(self.main, self.base, position):
                with self.subTest(position=position, char=char):
                    self.assert_invalid_input(workspace)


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
