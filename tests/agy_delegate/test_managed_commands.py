"""UT-TC-607-managed（読み取り専用コマンドの許可）: UT-TD-607-managed-11〜13。対象は agy_delegate.managed_commands。

規則は RE2 の意味で評価する（tests/agy_delegate/re2_fullmatch.py）。コマンドは2規則のどちらかに全体一致すれば許可。
"""

import itertools
import unittest

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.re2_fullmatch import re2_incompatibilities, re2_matches

MODULE = "agy_delegate.managed_commands"
N = "//wsl.localhost/Test.Distro-1/tmp/w.x-1 y"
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


class RejectedCommandsTest(CommandRuleCase):
    def assert_rejected(self, commands) -> None:
        for command in commands:
            with self.subTest(command=command):
                self.assertFalse(self.allowed(command))

    def test_forms_listed_by_cp(self):
        """UT-TC-607-managed-12a: CP が挙げる形（F-607-33 の形・引用符の無い値・位置引数・..・N 以外・\\ の区切り）。"""
        self.assert_rejected([
            f"Select-String -Pattern a C:/Users/x/secret.txt # -Path '{N}/a'",
            f"Select-String -Pattern a b -Path '{N}/a'", f"Select-String -Pattern a#b -Path '{N}/a'",
            f"Get-ChildItem -LiteralPath {N}/a b", f"Get-ChildItem -LiteralPath {N}",
            f"Get-ChildItem '{N}' -LiteralPath '{N}'", f"Get-ChildItem -LiteralPath '{N}' '{N}/a'",
            listing(N + "/.."), listing(N + "/a/../b"), listing(N + "/./a"), search("a", N + "/../x"),
            listing("C:/Users/x"), listing("//wsl.localhost/Other/tmp/w.x-1 y"), listing(N + "\\a"),
            listing(N + "/a\\b")])

    def test_switch_order_duplicates_and_unknown_parameters(self):
        """UT-TC-607-managed-12b: 並びの違い・重複・-File と -Directory の併用・未知のパラメータ・2つ目の path。"""
        self.assert_rejected([
            listing(N, ("-Recurse", "-Name")), listing(N, ("-Name", "-Name")),
            listing(N, ("-File", "-Directory")), listing(N, ("-Hidden",)),
            f"Get-ChildItem -LiteralPath '{N}' -Force", f"Get-ChildItem -Path '{N}'",
            f"Get-ChildItem -LiteralPath '{N}' -LiteralPath '{N}/a'",
            f"Select-String -Pattern 'a' -Path '{N}/a' -Path '{N}/b'",
            f"Select-String -Path '{N}/a' -Pattern 'a'", search("a", N) + " -SimpleMatch -SimpleMatch",
            f"Select-String -Pattern 'a' -Path '{N}/a' -Encoding 'utf8'", f"Get-Content -LiteralPath '{N}/a'"])

    def test_values_with_characters_outside_s(self):
        """UT-TC-607-managed-12c: ' ; | & < > $ ` 括弧 波括弧 角括弧 , 改行 tab を含む値と、空の検索語。"""
        bad = ["'", ";", "|", "&", "<", ">", "$", "`", "(", ")", "{", "}", "[", "]", ",", "\n", "\t", "*", "?", "#"]
        commands = [search("", N + "/a")]
        for char in bad:
            commands.append(search(f"a{char}b", N + "/a"))
            if char not in "*?":
                commands.append(search("a", f"{N}/a{char}b"))
            commands.append(listing(f"{N}/a{char}b"))
        self.assert_rejected(commands)

    def test_wildcards_outside_last_element_and_siblings(self):
        """UT-TC-607-managed-12d: 中間の要素の *、N 自身への *（兄弟への一致）、N と共通の接頭辞を持つ兄弟。"""
        self.assert_rejected([
            search("a", N + "/*/a.py"), search("a", N + "*"), search("a", N + "?"), listing(N + "/*"),
            listing(N + "2"), listing(N + "-sibling/a"), search("a", N + "z/a"), search("a", N[:-1])])

    def test_anchoring_at_both_ends(self):
        """UT-TC-607-managed-12e: 有効なコマンドの前後に文字を足すと一致しない（末尾の改行を含む）。"""
        valid = [listing(N), search("a", N + "/a")]
        commands = []
        for command in valid:
            commands += [" " + command, command + " ", command + "\n", command + "; Remove-Item x",
                         "x" + command, command + "x", "&" + command, command + "\r"]
        self.assert_rejected(commands)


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
        self.assert_not_allowed_variants([N.replace("wsl.localhost", "wslXlocalhost"),
                                          N.replace("w.x-1", "wYx-1"), N.replace("Test.Distro", "TestZDistro")])

    def assert_not_allowed_variants(self, variants) -> None:
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(self.allowed(listing(variant)))
                self.assertFalse(self.allowed(search("a", variant + "/a")))


if __name__ == "__main__":
    unittest.main()
