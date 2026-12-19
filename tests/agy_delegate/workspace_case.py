"""依頼元の検証の試験の共通の前提（本体と linked worktree の配置・理由と案内の取得）。試験の支援。

対象は agy_delegate.managed_workspace。全試験は最初に require_attr で対象を取る。
"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.worktree_layouts import add_linked, make_main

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
