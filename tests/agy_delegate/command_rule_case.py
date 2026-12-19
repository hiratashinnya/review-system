"""読み取り専用コマンドの許可の試験の共通の前提（コマンドの組立てと規則の評価）。試験の支援。

対象は agy_delegate.managed_commands。規則は RE2 の意味で評価する（tests/agy_delegate/re2_fullmatch.py）。
コマンドは2規則のどちらかに全体一致すれば許可。
"""

import itertools
import string
import unittest

from agy_delegate.permission_rules import SAFE_PATH
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.re2_fullmatch import re2_matches

MODULE = "agy_delegate.managed_commands"
N = "//wsl.localhost/Test.Distro-1/tmp/w.x-1 y"
OTHER_N = "//wsl.localhost/Test.Distro-1/tmp/other"
SWITCHES = ("-Name", "-Recurse", "-File", "-Directory", "-Force")
NON_ASCII_OUTSIDE_S = (" –—―﻿\U00020000\U00020bb7\U0002a6d6"
                       + "".join(map(chr, range(0x2018, 0x201F)))
                       + "".join(map(chr, range(0x3000, 0x3040)))
                       + "".join(map(chr, range(0xFF01, 0xFF5F))))


def listing(path: str, switches=()) -> str:
    return " ".join(["Get-ChildItem", *switches, f"-LiteralPath '{path}'"])


def search(term: str, path: str, simple: bool = False) -> str:
    return f"Select-String -Pattern '{term}' -Path '{path}'" + (" -SimpleMatch" if simple else "")


def switch_orders():
    """-Name -Recurse -File -Directory -Force をこの順で各0/1回、-File と -Directory は併用しない（24通り）。"""
    for chosen in itertools.product((False, True), repeat=len(SWITCHES)):
        selected = tuple(name for name, use in zip(SWITCHES, chosen) if use)
        if not ("-File" in selected and "-Directory" in selected):
            yield selected


def outside_s_characters() -> list[str]:
    """字種 S（CP のとおり SAFE_PATH と同じ集合）の外の文字。ASCII の記号・制御文字と、

    PowerShell が引用符（U+2018〜U+201E）・空白・ダッシュとして扱う文字、全角、CJK の記号、拡張 B を含む。
    """
    characters = [c for c in string.punctuation if c not in "/_.:-"] + list("\n\t\r\x0b\x0c")
    characters += list(NON_ASCII_OUTSIDE_S)
    inside = [c for c in characters if SAFE_PATH.fullmatch(c)]
    if inside:
        raise AssertionError(f"S の中の文字を S の外として選んだ: {inside}")
    return characters


class CommandRuleCase(unittest.TestCase):
    def setUp(self):
        self.rules()  # 対象を最初に取る（未実装なら subTest ごとでなく試験ごとに1件の implementation_missing）

    def rules(self, native: str = N) -> list[str]:
        rules = require_attr(MODULE, "read_only_command_rules")(native)
        self.assertIsInstance(rules, (tuple, list))
        self.assertEqual(len(rules), 2)
        return list(rules)

    def allowed(self, command: str, native: str = N) -> bool:
        return any(re2_matches(rule, command) for rule in self.rules(native))

    def assert_rejected(self, commands) -> None:
        rules = self.rules()
        for command in commands:
            with self.subTest(command=command):
                self.assertFalse(any(re2_matches(rule, command) for rule in rules))
