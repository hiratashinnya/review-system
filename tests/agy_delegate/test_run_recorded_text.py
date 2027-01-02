"""UT-TC-607-flow-13（外から来た文字列が UTF-8 で表せなくても、run は実行記録と出力を残し、理由は固定の名前になる）。UT-TD-607-flow の 2. と 4. の R14・R15。"""

import json
import os
import unittest
from contextlib import redirect_stdout
from io import BytesIO, TextIOWrapper
from pathlib import Path

from agy_delegate import cli
from tests.agy_delegate.run_flow_case import RunFlowCase
from tests.unit.agy_delegate_fixtures import synthetic_success

RAW, SHOWN = f"日本語 {os.fsdecode(bytes([0xff]))}", "日本語 \\udcff"


class RecordedTextTest(RunFlowCase):
    def reported_run(self, prompt: str, *options) -> tuple[int, dict, dict]:
        """CLI の run を、端末と同じ strict な UTF-8 の標準出力で呼ぶ。終了コード・出力の JSON の1行・実行記録を返す。"""
        output = TextIOWrapper(BytesIO(), encoding="utf-8")
        arguments = ["run", "--workspace", str(self.request.workspace), "--executable", str(self.exe), "--prompt", prompt,
                     "--print-timeout", "1", "--caller-state", "ready", *options]
        with self.replayed_children(), redirect_stdout(output):
            code = cli.main(arguments)
        output.flush()
        report = json.loads(output.buffer.getvalue().decode("utf-8"))
        saved = json.loads((self.records / report["run_id"] / "result.json").read_text(encoding="utf-8"))
        self.assertEqual((report["reasons"], report["workspace_changes"]), (saved["reasons"], saved["workspace_changes"]))
        self.assert_locks_released()
        return code, report, saved

    def test_changed_file_is_recorded_by_the_same_name_as_reported(self):
        """UT-TC-607-flow-13a: run の間に、表せない名前の directory の中で、表せない名前の file が増える・消える・変わる。成功のまま。"""
        place = self.workspace / RAW
        place.mkdir()
        for kind in ("deleted", "modified"):
            (place / f"{kind} {RAW}").write_bytes(b"old")

        def change():
            for kind in ("added", "modified"):
                (place / f"{kind} {RAW}").write_bytes(b"new")
            (place / f"deleted {RAW}").unlink()
        self.boundary.before["model"] = change
        code, report, _ = self.reported_run(self.request.prompt)
        self.assertEqual((code, report["reasons"]), (0, []))
        changes = {item["path"]: item["change"] for item in report["workspace_changes"]}
        self.assertEqual({path: kind for path, kind in changes.items() if "/" in path},
                         {f"{SHOWN}/{kind} {SHOWN}": kind for kind in ("added", "deleted", "modified")})

    def test_collected_image_can_be_opened_from_the_record(self):
        """UT-TC-607-flow-13b: agy が表せない名前の画像を作る。実行記録の path で、回収した画像を開ける。"""
        brain = self.workspace.with_name("brain")
        brain.mkdir()
        prompt = json.dumps({"output": synthetic_success(), "image": str(brain / f"conversation-1/{RAW}.png")})
        code, _, saved = self.reported_run(prompt, "--images", "--brain", str(brain))
        self.assertEqual((code, saved["reasons"], len(saved["artifacts"])), (0, [], 1))
        image = Path(saved["artifacts"][0])
        self.assertEqual((image.name, image.read_bytes()), (f"{SHOWN}.png", b"new"))

    def test_reply_is_recorded_with_its_own_reasons(self):
        """UT-TC-607-flow-13c: agy の応答の各欄が、表せない文字（JSON の escape で届く）か、長すぎる会話 ID を持つ。会話記録も書ける。"""
        denied = [{"action": RAW, "display_name": RAW}]
        for number, (field, value, reasons) in enumerate((
                ("response", RAW, []), ("status", RAW, ["status_not_success"]), ("error", RAW, ["agy_error_present"]),
                ("denied_actions", denied, ["d0_denied_actions"]), ("conversation_id", RAW, ["conversation_id_invalid"]),
                ("conversation_id", "x" * 300, ["conversation_id_invalid"]))):
            with self.subTest(field=field, reasons=reasons):
                reply = synthetic_success(f"case-{number}") | {field: value}
                code, report, saved = self.reported_run(json.dumps({"output": reply}))
                self.assertEqual((code, report["reasons"]), (int(bool(reasons)), reasons))
                self.assertEqual(json.dumps(saved[field]), json.dumps(value).replace("\\udcff", "\\\\udcff"))
                if field != "conversation_id":
                    summary = json.loads((self.records / f"conversation-case-{number}.json").read_text(encoding="utf-8"))
                    self.assertEqual(summary, {name: saved[name] for name in summary})

    def test_text_of_an_exception_is_not_a_reason(self):
        """UT-TC-607-flow-13d: 起動に渡せない文字を持つ依頼と、検証の後に壊れた旧会話記録。例外の文面も、例外そのものも外へ出さない。"""
        for prompt in ("a\0b", "a\ud800b"):
            with self.subTest(prompt=prompt):
                self.assert_failed_without_text(self.run_request(prompt=prompt), prompts=1)
        self.assertEqual(self.run_request().exit_code, 0)
        record = self.records / "conversation-conversation-1.json"
        for broken in (b"{", b"{}", b"[]", b"\xff"):
            with self.subTest(broken=broken):
                success = record.read_bytes()
                self.boundary.after["version"] = lambda: record.write_bytes(broken)
                self.assert_failed_without_text(self.run_request(conversation="conversation-1"), prompts=0)
                record.write_bytes(success)

    def assert_failed_without_text(self, result, prompts: int) -> None:
        self.assertEqual((result.reasons, result.exit_code, result.agy_prompt_launches), (["execution_io_error"], 1, prompts))
        self.assert_recorded(result)
        self.assert_locks_released()


if __name__ == "__main__":
    unittest.main()
