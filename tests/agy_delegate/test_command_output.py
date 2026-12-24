"""UT-TC-607-flow-16（stdout が日本語を表せなくても閉じていても、CLI の inspect と run は報告を、--help は使い方を、例外にせず返す）。UT-TD-607-flow の 1.5・2.。"""

import json
import unittest
from contextlib import redirect_stdout

from agy_delegate import cli
from agy_delegate.managed_workspace import workspace_guidance
from tests.agy_delegate.encoded_output import EncodedOutput
from tests.agy_delegate.run_flow_case import NO_LAUNCH, RunFlowCase

MAIN = "workspace_is_main_worktree"
RUN_OPTIONS = ("--print-timeout", "1", "--caller-state", "ready")


class CommandOutputTest(RunFlowCase):
    def exit_code(self, stdout, command: str, workspace, *options: str) -> int:
        """stdout を差し替えて CLI を呼ぶ。None は、閉じた標準出力で起動した Python と同じ。"""
        with self.replayed_children(), redirect_stdout(stdout):
            return cli.main([command, "--workspace", str(workspace), "--executable", str(self.exe), *options])

    def reports(self, output: EncodedOutput) -> list[dict]:
        return [json.loads(line) for line in output.getvalue().splitlines()]

    def test_refused_request_reports_its_reason_and_guidance(self):
        """UT-TC-607-flow-16a: 本体の作業ツリーへの inspect と、2件の依頼の run。ASCII の stdout でも、依頼ごとに1行の JSON で理由と案内を返す。"""
        refused = ([MAIN], list(workspace_guidance([MAIN])))
        for command, options, requests in (("inspect", (), 1), ("run", (*RUN_OPTIONS, "--prompt", "x", "--prompt", "y"), 2)):
            with self.subTest(command=command):
                output = EncodedOutput("ascii")
                self.assertEqual(self.exit_code(output, command, self.machine.main, *options), 1)
                self.assertEqual([(report["reasons"], report["guidance"]) for report in self.reports(output)], [refused] * requests)
        self.assertEqual(self.counts, NO_LAUNCH)

    def test_changed_file_is_reported_by_its_own_name(self):
        """UT-TC-607-flow-16b: agy が日本語の名前の file を作る。stdout が表せないか別の文字に変える名前も、読めば同じ名前に戻る。表せる名前はそのまま出す。"""
        for encoding, name, shown in (("ascii", "一覧.txt", False), ("cp932", "第1\N{WAVE DASH}3章.txt", False), ("cp932", "表.txt", True),
                                      ("utf-8", "第4\N{WAVE DASH}6章.txt", True)):
            with self.subTest(encoding=encoding, name=name):
                self.boundary.before["model"] = (self.workspace / name).touch
                output = EncodedOutput(encoding)
                code = self.exit_code(output, "run", self.workspace, *RUN_OPTIONS, "--prompt", self.new_conversation_prompt())
                [report] = self.reports(output)
                self.assertEqual((code, report["reasons"]), (0, []))
                self.assertIn({"path": name, "change": "added"}, report["workspace_changes"])
                self.assertEqual(name in output.getvalue(), shown)

    def test_help_is_shown(self):
        """UT-TC-607-flow-16c: UTF-8 の stdout では説明文をそのまま出す。ASCII の stdout では、日本語だけを escape にした同じ使い方を出す。"""
        shown = {}
        for encoding in ("utf-8", "ascii"):
            output = EncodedOutput(encoding)
            with redirect_stdout(output), self.assertRaises(SystemExit) as ended:
                cli.main(["--help"])
            self.assertEqual(ended.exception.code, 0)
            shown[encoding] = output.getvalue()
        self.assertIn("agy を、設定と実行環境を検査してから起動する", shown["utf-8"])
        self.assertEqual(shown["ascii"], shown["utf-8"].encode("ascii", "backslashreplace").decode("ascii"))

    def test_closed_stdout_does_not_change_the_exit_code(self):
        """UT-TC-607-flow-16d: stdout が閉じていても、inspect と run の終了コードは理由だけで決まり、run は実行記録を残す。"""
        self.assertEqual(self.exit_code(None, "inspect", self.machine.main), 1)
        self.assertEqual(self.exit_code(None, "inspect", self.workspace), 0)
        self.assertEqual(self.exit_code(None, "run", self.workspace, *RUN_OPTIONS, "--prompt", self.request.prompt), 0)
        self.assertEqual(len(list(self.records.glob("*/result.json"))), 1)


if __name__ == "__main__":
    unittest.main()
