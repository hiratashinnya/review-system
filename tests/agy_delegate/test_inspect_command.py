"""UT-TC-607-flow-09（inspect は書かず、子プロセスも起動せず、依頼元・分類・baseline を報告する）と、CLI の出力の秘匿。"""

import json
import unittest
from contextlib import redirect_stdout
from io import StringIO

from agy_delegate import cli
from agy_delegate.native_paths import text_sha256
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes
from tests.agy_delegate.run_flow_case import RunFlowCase
from tests.agy_delegate.worktree_layouts import tree_snapshot


class InspectCommandTest(RunFlowCase):
    def inspect(self, executable=None) -> tuple[int, dict]:
        """inspect の終了コードと報告。呼出しの前後で、マシン全体の file が変わらないことを確かめる。"""
        request, base = self.request, self.machine.main.parent
        states, tree = {path: file_state(path) for path in self.files.values()}, tree_snapshot(base)
        output = StringIO()
        with no_child_processes(), redirect_stdout(output):
            code = cli.main(["inspect", "--workspace", str(request.workspace),
                             "--executable", str(executable or request.executable)])
        self.assertEqual({path: file_state(path) for path in states}, states)
        self.assertEqual(tree_snapshot(base), tree)
        self.assertFalse(self.lock_file.exists())
        self.assertNotIn(str(base), output.getvalue())
        return code, json.loads(output.getvalue())

    def test_managed_settings_are_reported_with_their_fingerprints(self):
        """UT-TC-607-flow-09a: W か別の依頼元の管理形で baseline と一致すれば managed・終了コード 0。範囲は現在の依頼元で示す。"""
        for requester in (self.workspace, self.other):
            with self.subTest(requester=requester.name):
                raw = self.machine.write_managed_global(requester)
                self.assertEqual(self.inspect(), (0, {
                    "classification": "managed", "reasons": [], "guidance": [],
                    "settings_sha256": text_sha256(raw.decode("utf-8")), "write_root_sha256": text_sha256(str(requester))}))

    def test_every_problem_is_reported_without_writing(self):
        """UT-TC-607-flow-09b: 分類と baseline の理由を全部返し、invalid・終了コード 1。管理形でなければ範囲は null。"""
        raw = self.machine.write_global(self.form(self.workspace) | {"ask": ["read_file(x)"]})
        self.files["project"].unlink()
        code, report = self.inspect()
        self.assertEqual((code, report["classification"]), (1, "invalid"))
        self.assertEqual(set(report["reasons"]), {"settings_global_ask_present", "settings_project_layer_changed"})
        self.assertEqual((report["settings_sha256"], report["write_root_sha256"]), (text_sha256(raw.decode("utf-8")), None))

    def test_unusable_executable_is_reported(self):
        """UT-TC-607-flow-09c: 実行ファイルが無い・配置が違えば、設定の置き場が決まらないので指紋は null。"""
        other_layout = self.workspace / "agy"
        other_layout.write_bytes(self.exe.read_bytes())
        other_layout.chmod(0o700)
        for executable, reason in ((self.workspace / "missing", "executable_unavailable"),
                                   (other_layout, "settings_executable_layout_unsupported")):
            with self.subTest(reason=reason):
                code, report = self.inspect(executable)
                self.assertEqual((code, report["classification"], report["reasons"]), (1, "invalid", [reason]))
                self.assertEqual((report["settings_sha256"], report["write_root_sha256"]), (None, None))


class RunCommandOutputTest(RunFlowCase):
    def test_command_output_has_every_observation_and_no_path(self):
        """UT-TC-607-flow-09d: run の stdout は実行記録と同じ観測の欄を持ち、依頼元・利用者 directory・home の path を含まない。"""
        request, output = self.request, StringIO()
        with self.replayed_children(), redirect_stdout(output):
            self.assertEqual(cli.main(["run", "--workspace", str(request.workspace), "--executable", str(self.exe), "--prompt",
                                       request.prompt, "--print-timeout", "1", "--caller-state", "ready"]), 0)
        report = json.loads(output.getvalue())
        saved = json.loads((self.records / report["run_id"] / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(set(report), set(saved) - {"workspace"})
        hidden = {"response", "error", "workspace"}
        self.assertEqual({key: value for key, value in report.items() if key not in hidden},
                         {key: value for key, value in saved.items() if key not in hidden})
        for path in (self.machine.main.parent, self.home):
            self.assertNotIn(str(path), output.getvalue())


if __name__ == "__main__":
    unittest.main()
