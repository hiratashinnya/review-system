"""読み取り専用コマンドの許可の試験の共通の前提（コマンドの組立てと規則の評価）。試験の支援。

対象は agy_delegate.managed_commands。規則は RE2 の意味で評価する（tests/agy_delegate/re2_fullmatch.py）。
コマンドは2規則のどちらかに全体一致すれば許可。
"""

import itertools
import unittest

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.re2_fullmatch import re2_matches

MODULE = "agy_delegate.managed_commands"
N = "//wsl.localhost/Test.Distro-1/tmp/scope/w.x-1 y"
OTHER_N = "//wsl.localhost/Test.Distro-1/tmp/other"
SWITCHES = ("-Name", "-Recurse", "-File", "-Directory", "-Force")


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

    def assert_rejected(self, commands, native: str = N) -> None:
        rules = self.rules(native)
        for command in commands:
            with self.subTest(command=command):
                self.assertFalse(any(re2_matches(rule, command) for rule in rules))
