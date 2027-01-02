"""UT-TC-607-flow-06（依頼元の条件を満たさない W では、W の中に何も作らず、子プロセスも設定も lock も触らない）。"""

import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from agy_delegate import cli
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes
from tests.agy_delegate.run_flow_case import NO_LAUNCH, RunFlowCase
from tests.agy_delegate.synthetic_machine import new_request
from tests.agy_delegate.worktree_layouts import add_linked, tree_snapshot

NOT_LINKED = "workspace_not_linked_worktree"


class UnqualifiedRequesterTest(RunFlowCase):
    def setUp(self):
        super().setUp()
        self.main = self.machine.main
        self.base = self.main.parent
        self.machine.write_managed_global(self.other)

    def assert_refused(self, workspace: Path, reason: str, *, guided: bool) -> None:
        """run と inspect の両方が、理由（と案内）だけを返し、W・設定・baseline・lock を変えない。"""
        states = {path: file_state(path) for path in (*self.files.values(), self.store / "baseline.json")}
        tree = tree_snapshot(self.base)
        for command in ("run", "inspect"):
            with self.subTest(command=command):
                report = self.command_report(command, workspace)
                self.assertEqual(report["reasons"], [reason])
                text = "\n".join(report["guidance"])
                self.assertEqual(all(word in text for word in ("git worktree add", "--workspace")), guided)
                self.assertNotIn(str(self.base), json.dumps(report, ensure_ascii=False))
        self.assertEqual({path: file_state(path) for path in states}, states)
        self.assertEqual(tree_snapshot(self.base), tree)
        self.assertFalse(self.lock_file.exists(), "run lock に触れている")

    def command_report(self, command: str, workspace: Path) -> dict:
        """CLI を、子プロセスの起動を失敗にする差替えの下で呼び、終了コード 1 を確かめて JSON の1行を返す。"""
        new_request(workspace=workspace, executable=self.exe, prompt="x")
        arguments = [command, "--workspace", str(workspace), "--executable", str(self.exe)]
        if command == "run":
            arguments += ["--prompt", "x", "--print-timeout", "1", "--caller-state", "ready"]
        output = StringIO()
        with no_child_processes(), redirect_stdout(output):
            self.assertEqual(cli.main(arguments), 1)
        return json.loads(output.getvalue())

    def test_main_worktree_is_refused_with_guidance(self):
        """UT-TC-607-flow-06a: 本体の作業ツリーでは、終了コード 1・理由と案内・子プロセス0で、設定・baseline・記録に触れない。"""
        self.assert_refused(self.main, "workspace_is_main_worktree", guided=True)

    def test_directory_inside_a_worktree_is_refused_with_guidance(self):
        """UT-TC-607-flow-06b: 本体と linked worktree の中の、root でない directory。W/tmp/agy を作らない（I2）。"""
        for parent in (self.main, self.workspace):
            directory = parent / "sub"
            directory.mkdir()
            self.assert_refused(directory, NOT_LINKED, guided=True)

    def test_worktree_containing_another_is_refused(self):
        """UT-TC-607-flow-06c: 他の登録済み worktree を内側に含む linked worktree。"""
        add_linked(self.main, self.workspace / "inner", "inner")
        self.assert_refused(self.workspace, "workspace_contains_other_worktree", guided=False)

    def test_undecidable_workspace_is_refused_by_a_fixed_name(self):
        """UT-TC-607-flow-06d: 検証が例外にする W も例外を外へ出さず、検証の固定の名前を理由にする。存在しない W は workspace_missing。"""
        alias, unstable = self.base / "alias", self.machine.add_worktree("末尾の点.")
        alias.symlink_to(self.workspace, target_is_directory=True)
        self.assert_refused(alias, "permission_path_invalid", guided=False)
        self.assert_refused(self.workspace / ".." / self.workspace.name, "permission_path_invalid", guided=False)
        self.assert_refused(unstable, "workspace_path_unstable_on_windows", guided=False)
        self.assert_refused(self.base / "missing", "workspace_missing", guided=False)
        (self.main / ".git/worktrees" / self.workspace.name / "commondir").unlink()
        self.assert_refused(self.workspace, "worktree_metadata_unreadable", guided=False)

    def test_unready_caller_and_unqualified_requester_are_reported_together(self):
        """UT-TC-607-flow-06e: 事前検査の理由は当たるものを全部返し、案内も付ける。"""
        result = self.run_request(caller_state="stopped", workspace=self.main, prompt="")
        self.assertEqual(set(result.reasons), {"caller_stopped", "workspace_is_main_worktree", "prompt_empty"})
        self.assertTrue(result.guidance)
        self.assertEqual(self.counts, NO_LAUNCH)


if __name__ == "__main__":
    unittest.main()
