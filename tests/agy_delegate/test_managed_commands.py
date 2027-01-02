"""UT-TC-607-managed（読み取り専用コマンドの許可と規則の作り）: UT-TD-607-managed-11・13。対象は agy_delegate.managed_commands。

不許可の形は test_managed_commands_rejected.py（UT-TD-607-managed-12）。N として正しくない native は 13d（J34）。
共通の前提は command_rule_case.py。
"""

import unittest

from tests.agy_delegate.command_rule_case import (MODULE, N, OTHER_N, CommandRuleCase, listing, search,
                                                  switch_orders)
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.outside_s_cases import outside_s_characters
from tests.agy_delegate.re2_fullmatch import re2_incompatibilities, re2_matches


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
        """UT-TC-607-managed-13a: 規則は RE2 と意味が違う構文やインライン flag を使わない。"""
        for rule in self.rules():
            with self.subTest(rule=rule):
                self.assertEqual(re2_incompatibilities(rule), [])

    def test_rules_depend_only_on_native_root(self):
        """UT-TC-607-managed-13b: 一覧・検索の各規則を N に束縛し、別の N の対象を許さない。"""
        self.assertEqual(self.rules(), self.rules())
        self.assertNotEqual(self.rules(), self.rules(OTHER_N))
        for root, other in ((N, OTHER_N), (OTHER_N, N)):
            with self.subTest(root=root):
                own = (listing(root), search("a", root + "/a"))
                matches = {tuple(re2_matches(rule, command) for command in own) for rule in self.rules(root)}
                self.assertEqual(matches, {(True, False), (False, True)})
                self.assert_rejected_for_root(other, root)

    def assert_rejected_for_root(self, other, root):
        for command in (listing(other), search("a", other + "/a")):
            self.assertFalse(self.allowed(command, root), command)

    def test_native_root_is_escaped(self):
        """UT-TC-607-managed-13c: wsl.localhost・distro・path 要素の . をそれぞれ別の1文字に替えると一覧にも検索にも一致しない。"""
        for variant in (N.replace("wsl.localhost", "wslXlocalhost"), N.replace("w.x-1", "wYx-1"),
                        N.replace("Test.Distro", "TestZDistro")):
            with self.subTest(variant=variant):
                self.assertFalse(self.allowed(listing(variant)))
                self.assertFalse(self.allowed(search("a", variant + "/a")))

    def test_invalid_native_root_is_rejected(self):
        """UT-TC-607-managed-13d: N として正しくない native（字種 S の外・. と ..・空の distro・path の無い N・別の接頭辞・相対）
        からは規則を作らない（ValueError。J34）。"""
        rules = require_attr(MODULE, "read_only_command_rules")
        prefix = "//wsl.localhost/Test.Distro-1"
        natives = [f"{prefix}/tmp/../x", f"{prefix}/tmp/./x", f"{prefix}/..", prefix, "//wsl.localhost//tmp/x",
                   "C:/Users/x", "tmp/x"]
        parts = N.split("/")
        for char in outside_s_characters():
            for index in range(3, len(parts)):
                natives.append("/".join([*parts[:index], f"a{char}b", *parts[index + 1:]]))
            natives.append(f"//wsl.localhost/a{char}b/tmp/x")
        for native in natives:
            with self.subTest(native=native), self.assertRaises(ValueError):
                rules(native)


if __name__ == "__main__":
    unittest.main()
