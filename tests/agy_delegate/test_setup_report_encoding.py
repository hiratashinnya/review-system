"""UT-TC-607-setup-08（setup の報告は、stdout の符号化で表せない文字を含んでも1行の JSON で返り、その値のまま適用できる）。UT-TD-607-setup の 2.。"""

import contextlib
import os
import unittest
from io import BytesIO, TextIOWrapper
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.setup_case import SetupCase, sha256

MAIN = "workspace_is_main_worktree"


class EncodedOutput(TextIOWrapper):
    """実際の stdout と同じく、encoding で表せない文字を書くと UnicodeEncodeError になる出力先（StringIO はどの文字も受ける）。"""

    def __init__(self, encoding: str):
        written = BytesIO()
        super().__init__(written, encoding=encoding)
        self.written = written

    def getvalue(self) -> str:
        self.flush()
        return self.written.getvalue().decode(self.encoding)


class SetupReportEncodingTest(SetupCase):
    @contextlib.contextmanager
    def stdout_encoded_in(self, encoding: str):
        """setup_command の出力先を EncodedOutput にする。作った順の list を渡す（先頭が、最初の呼出しの stdout）。"""
        outputs = []

        def new_output():
            outputs.append(EncodedOutput(encoding))
            return outputs[-1]
        with patch("tests.agy_delegate.setup_case.StringIO", side_effect=new_output):
            yield outputs

    def move_home(self, name: bytes) -> None:
        """passwd の home の名前を name に変え、前提が持つ home の下の path も合わせる。書く前に、保全の置き場も確かめる。"""
        moved = self.home.with_name(os.fsdecode(name))
        self.home.rename(moved)
        for place in ("state_dir", "lock_file", "backup_dir", "baseline_file"):
            setattr(self, place, moved / getattr(self, place).relative_to(self.home))
        self.home = moved
        self.assertEqual(require_attr("agy_delegate.setup_backup", "backup_directory")(), self.backup_dir)

    def test_reported_backup_can_be_applied_whatever_the_home_is_called(self):
        """UT-TC-607-setup-08a: home の名前に UTF-8 でない byte があるか、stdout が日本語を表せなくても、報告の path と SHA-256 で適用できる。表せる path はそのまま出す。"""
        for name, home, encoding, shown in (("not-utf-8", "保全-".encode() + b"\xff", "utf-8", False),
                                            ("ascii-stdout", "保全".encode(), "ascii", False),
                                            ("japanese", "保全-2".encode(), "utf-8", True)):
            with self.subTest(case=name), self.stdout_encoded_in(encoding) as outputs:
                self.move_home(home)
                saved = self.back_up()
                path = Path(saved["backup_path"])
                self.assertEqual((path.parent, sha256(path.read_bytes())), (self.backup_dir, saved["sha256"]))
                self.assertEqual(saved["backup_path"] in outputs[0].getvalue(), shown)
                self.assertEqual(self.apply(saved)["reasons"], [])

    def test_guidance_is_reported_on_a_stdout_without_japanese(self):
        """UT-TC-607-setup-08b: stdout が日本語を表せなくても、依頼元で断った apply は、理由と案内を返す。"""
        guidance = list(require_attr("agy_delegate.managed_workspace", "workspace_guidance")([MAIN]))
        saved = self.back_up()
        with self.stdout_encoded_in("ascii") as outputs:
            report = self.assert_nothing_written({MAIN}, self.apply, saved, workspace=self.machine.main)
        self.assertEqual((report["guidance"], len(outputs)), (guidance, 2))


if __name__ == "__main__":
    unittest.main()
