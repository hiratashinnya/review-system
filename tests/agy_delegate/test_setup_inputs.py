"""UT-TC-607-setup-06（依頼元・実行ファイル・引数・run lock で断る setup は、何も書かず、例外を外へ出さない）。UT-TD-607-setup の 2.。"""

import fcntl
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

from agy_delegate import cli
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.run_lock_case import observed_attempts
from tests.agy_delegate.setup_case import SetupCase
from tests.agy_delegate.worktree_layouts import add_linked

MAIN, NOT_LINKED = "workspace_is_main_worktree", "workspace_not_linked_worktree"
APPLY_ARGUMENTS = ("--executable", "--workspace", "--backup", "--backup-sha256")


class SetupInputTest(SetupCase):
    def test_workspace_that_is_not_a_requester_is_refused(self):
        """UT-TC-607-setup-06a: run と同じ条件と理由で断る。本体の作業ツリーと root でない directory には、同じ案内を付ける。"""
        guidance = list(require_attr("agy_delegate.managed_workspace", "workspace_guidance")([MAIN]))
        backup, main, containing = self.back_up(), self.machine.main, self.machine.add_worktree("outer")
        (main / "inside").mkdir()
        add_linked(main, containing / "inner", "inner")
        for name, workspace, reasons, expected_guidance in (
                ("main", main, {MAIN}, guidance), ("inside", main / "inside", {NOT_LINKED}, guidance),
                ("containing", containing, {"workspace_contains_other_worktree"}, []),
                ("missing", main.with_name("none"), {"workspace_missing"}, []),
                ("long-name", main.with_name("x" * 300), {"permission_path_invalid"}, [])):
            with self.subTest(workspace=name):
                report = self.assert_nothing_written(reasons, self.apply, backup, workspace=workspace)
                self.assertEqual(report["guidance"], expected_guidance)
        both = {MAIN, "executable_unavailable"}
        self.assert_nothing_written(both, self.apply, backup, workspace=main, executable=main / "none")

    @unittest.skipIf(os.geteuid() == 0, "root は権限検査を回避するため")
    def test_path_that_cannot_be_reached_is_refused(self):
        """UT-TC-607-setup-06b: 辿る権限の無い directory の下の path と、配置の違う実行ファイル。backup と apply で同じ。"""
        backup, closed, layout = self.back_up(), self.workspace.with_name("closed"), self.workspace.with_name("agy")
        closed.mkdir(mode=0)
        self.addCleanup(closed.chmod, 0o700)
        layout.write_bytes(self.exe.read_bytes())
        layout.chmod(0o700)
        for name, reason in (("workspace", "permission_path_invalid"), ("backup", "settings_backup_unreadable")):
            with self.subTest(option=name):
                self.assert_nothing_written({reason}, self.apply, backup, **{name: closed / "inside"})
        for executable, reason in ((closed / "inside", "executable_unavailable"), (layout.with_name("x" * 300), "executable_unavailable"),
                                   (layout, "settings_executable_layout_unsupported")):
            with self.subTest(executable=executable.name[:10]):
                self.assert_nothing_written({reason}, self.setup_command, "backup", executable=executable)
                self.assert_nothing_written({reason}, self.apply, backup, executable=executable)

    def test_busy_or_unusable_run_lock_is_refused_without_waiting(self):
        """UT-TC-607-setup-06c: 別の run が run lock を持つなら1回の試行で断り、保持者の lock を残す。放された後は適用できる。"""
        backup = self.back_up()
        self.make_state_dir()
        with self.other_holder(), observed_attempts() as operations:
            self.assert_nothing_written({"agy_run_lock_busy"}, self.setup_command, "apply", workspace=self.workspace,
                                        backup=backup["backup_path"], backup_sha256=backup["sha256"])
            self.assertEqual(operations, [fcntl.LOCK_EX | fcntl.LOCK_NB])
            self.assertTrue(self.is_held())
        self.state_dir.chmod(0o755)
        self.assert_nothing_written({"agy_run_lock_unavailable"}, self.apply, backup)
        self.state_dir.chmod(0o700)
        self.assertEqual(self.apply(backup)["reasons"], [])

    def test_missing_argument_is_an_argument_error(self):
        """UT-TC-607-setup-06d: 操作か必須の引数が欠けるか、設定の path を渡す引数があれば、終了コード 2 で何も書かない。"""
        def pairs(names):
            return [part for name in names for part in (name, str(self.exe))]
        cases = [[], ["backup"], ["backup", *pairs(["--executable", "--settings"])]]
        cases += [["apply", *pairs(name for name in APPLY_ARGUMENTS if name != missing)] for missing in APPLY_ARGUMENTS]
        before = self.machine_entries()
        for arguments in cases:
            with self.subTest(arguments=arguments), redirect_stdout(StringIO()) as output, redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as caught:
                    cli.main(["setup", *arguments])
                self.assertEqual((caught.exception.code, output.getvalue()), (2, ""))
        self.assertEqual(self.machine_entries(), before)


if __name__ == "__main__":
    unittest.main()
