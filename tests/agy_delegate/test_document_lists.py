"""UT-TC-607-docs-01: 利用者向け文書の3つの一覧が、実装の定数と集合として一致する。

文書の中の一覧の見つけ方と書き方は UT-TD-607-docs の 1. の契約。一覧の外の文章は見ない。
"""

import re
import unittest
from pathlib import Path

from tests.agy_delegate.managed_support import require_attr

REPO_ROOT = Path(__file__).resolve().parents[2]
README = "agy_delegate/README.md"
DELEGATE = ".ai/agents/agy-delegate.md"
SKILL = ".ai/skills/agy-delegate/SKILL.md"
LISTED_NAME = re.compile(r"`([^`\n]+)`")
SEPARATORS = re.compile(r"[\s\-*+|:・、,。]*")


def listed_names(text: str, constant: str) -> list[str]:
    """constant の BEGIN と END の目印の間に並ぶ名前（書かれた順。重複も残す）。1つの一覧に決まらなければ AssertionError。"""
    begins, ends = (list(re.finditer(rf"<!--\s*{edge}\s+{re.escape(constant)}\s*-->", text)) for edge in ("BEGIN", "END"))
    if not begins and not ends:
        raise AssertionError(f"implementation_missing: 文書に一覧の目印が無い: {constant}")
    if len(begins) != 1 or len(ends) != 1 or begins[0].end() > ends[0].start():
        raise AssertionError(f"目印の BEGIN と END が、この順に1つずつでない: {constant}")
    body = text[begins[0].end():ends[0].start()]
    if not SEPARATORS.fullmatch(LISTED_NAME.sub("", body)):
        raise AssertionError(f"目印の間に、バッククォートで囲んだ名前と区切りのほかの文字がある: {constant}")
    return LISTED_NAME.findall(body)


class DocumentListsTest(unittest.TestCase):
    def test_read_only_commands(self):
        """UT-TC-607-docs-01a: 許可する読み取り専用コマンドの一覧（README）。"""
        self.assert_listed("agy_delegate.managed_commands", "READ_ONLY_COMMAND_NAMES", README)

    def test_execution_surface(self):
        """UT-TC-607-docs-01b: 書かせられない実行面 E の一覧（README と担当の共通本文）。"""
        self.assert_listed("agy_delegate.managed_surfaces", "EXECUTION_SURFACE_PATHS", README, DELEGATE)

    def test_agent_instructions(self):
        """UT-TC-607-docs-01c: 書かせられない指示文 G の一覧（README と、担当と呼出元の共通本文）。"""
        self.assert_listed("agy_delegate.managed_surfaces", "AGENT_INSTRUCTION_PATHS", README, DELEGATE, SKILL)

    def assert_listed(self, module: str, attribute: str, *documents: str):
        """重複も違いとして数えるので、並べ替えた列で比べる。"""
        expected = sorted(require_attr(module, attribute))
        for document in documents:
            with self.subTest(document=document):
                text = (REPO_ROOT / document).read_text(encoding="utf-8")
                self.assertEqual(sorted(listed_names(text, f"{module}.{attribute}")), expected)


if __name__ == "__main__":
    unittest.main()
