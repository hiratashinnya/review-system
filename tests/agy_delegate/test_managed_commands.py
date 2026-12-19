"""UT-TC-607-managed（読み取り専用コマンドの許可と規則の作り）: UT-TD-607-managed-11・13。対象は agy_delegate.managed_commands。

不許可の形は test_managed_commands_rejected.py（UT-TD-607-managed-12）。共通の前提は command_rule_case.py。
"""

import unittest

from tests.agy_delegate.command_rule_case import (MODULE, N, OTHER_N, CommandRuleCase, listing, search,
                                                  switch_orders)
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.re2_fullmatch import re2_incompatibilities


class AllowedCommandsTest(CommandRuleCase):
    def test_listing_with_every_switch_order(self):
        """UT-TC-607-managed-11a: 一覧は24通りの switch の並びと -LiteralPath '<P>' で許可。"""
        orders = list(switch_orders())
        self.assertEqual(len(orders), 24)
        for switches in orders:
            with self.subTest(switches=switches):
                self.assertTrue(self.allowed(listing(N, switches)))

    def test_paths_inside_workspace(self):
        """UT-TC-607-managed-11b: P は N 自身か N 配下（.git・a..b・空白・日本語・: の要素を含む）。"""
        for suffix in ("", "/a", "/.git", "/a..b/file.txt", "/a b/c", "/日本語/かな/カナ/㐀", "/a:b", "/x...y"):
            with self.subTest(suffix=suffix):
                self.assertTrue(self.allowed(listing(N + suffix)))
                self.assertTrue(self.allowed(search("a", N + suffix)))

    def test_search_terms_and_wildcards(self):
        """UT-TC-607-managed-11c: 検索語は字種 S の1文字以上、-SimpleMatch は0/1回、-Path の最後の要素だけ * ? 可。"""
        for term in ("a", "foo bar", "x.y:z-w/_", "日本語のカナ", "TODO 2"):
            for simple in (False, True):
                with self.subTest(term=term, simple=simple):
                    self.assertTrue(self.allowed(search(term, N + "/src/a.py", simple)))
        for path in (N + "/src/*.py", N + "/src/?.md", N + "/*", N + "/a/b*c?"):
            with self.subTest(path=path):
                self.assertTrue(self.allowed(search("a", path)))

    def test_command_names_constant(self):
        """UT-TC-607-managed-11d: 許可コマンドの名前の定数は Get-ChildItem と Select-String の2つ（文書の照合の正本）。"""
        names = require_attr(MODULE, "READ_ONLY_COMMAND_NAMES")
        self.assertEqual(set(names), {"Get-ChildItem", "Select-String"})


class RuleConstructionTest(CommandRuleCase):
    def test_rules_are_re2_compatible(self):
        """UT-TC-607-managed-13a: 規則は RE2 に無い構文（lookaround・後方参照・\\Z・possessive 等）を使わない。"""
        for rule in self.rules():
            with self.subTest(rule=rule):
                self.assertEqual(re2_incompatibilities(rule), [])

    def test_rules_depend_only_on_native_root(self):
        """UT-TC-607-managed-13b: 規則は N だけから決まり、別の N の配下を許さない。"""
        self.assertEqual(self.rules(), self.rules())
        self.assertNotEqual(self.rules(), self.rules(OTHER_N))
        self.assertFalse(self.allowed(listing(OTHER_N)))
        self.assertFalse(self.allowed(listing(N), OTHER_N))

    def test_native_root_is_escaped(self):
        """UT-TC-607-managed-13c: N の . や - を正規表現の記号として扱わない（別の1文字に替えた path は不可）。"""
        for variant in (N.replace("wsl.localhost", "wslXlocalhost"), N.replace("w.x-1", "wYx-1"),
                        N.replace("Test.Distro", "TestZDistro")):
            with self.subTest(variant=variant):
                self.assertFalse(self.allowed(listing(variant)))
                self.assertFalse(self.allowed(search("a", variant + "/a")))


if __name__ == "__main__":
    unittest.main()
