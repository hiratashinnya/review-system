"""IT-TC-607-01（呼出元の停止中の非起動。AC U3 (2)・葉 VD-607-agy-delegate）。CLI の main から実行記録までを通す。"""

import json
import unittest
from contextlib import redirect_stdout
from io import StringIO

from agy_delegate import cli
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.run_flow_case import NO_LAUNCH, RunFlowCase
from tests.agy_delegate.worktree_layouts import tree_snapshot


class CallerStoppedTest(RunFlowCase):
    def run_command(self, caller_state: str) -> tuple[int, dict]:
        request = self.request
        output = StringIO()
        with self.replayed_children(), redirect_stdout(output):
            code = cli.main(["run", "--workspace", str(request.workspace), "--executable", str(request.executable),
                             "--prompt", request.prompt, "--print-timeout", "1", "--caller-state", caller_state])
        return code, json.loads(output.getvalue())

    def test_stopped_caller_never_launches_agy(self):
        """IT-TC-607-01: ほかの前提が通常の依頼と同じでも、停止中なら理由を返して失敗し、起動の引数を記録する agy に何も渡らない。"""
        states = {path: file_state(path) for path in self.files.values()}
        tree = tree_snapshot(self.workspace)
        code, report = self.run_command("stopped")
        self.assertEqual((code, report["reasons"]), (1, ["caller_stopped"]))
        self.assertEqual(self.counts, NO_LAUNCH)
        self.assertEqual((report["agy_launches"], report["lock_attempts"], report["conversation_id"]), (0, [], None))
        self.assertEqual(tree_snapshot(self.workspace), tree, "起動の記録か実行記録ができている")
        self.assertEqual({path: file_state(path) for path in states}, states)
        self.assertFalse(self.lock_file.exists())

        code, report = self.run_command("ready")
        self.assertEqual((code, report["reasons"], self.counts["model"]), (0, [], 1))
        launched = json.loads((self.workspace / "launched.json").read_text(encoding="utf-8"))
        self.assertIn(self.request.prompt, launched, "同じ依頼が ready では agy に渡る")


if __name__ == "__main__":
    unittest.main()
