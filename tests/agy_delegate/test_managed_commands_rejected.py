"""UT-TC-607-managed（読み取り専用コマンドの不許可）: UT-TD-607-managed-12。対象は agy_delegate.managed_commands。

共通の前提は command_rule_case.py。字種 S の外の文字は outside_s_cases.py。
"""

import unittest

from tests.agy_delegate.command_rule_case import N, CommandRuleCase, listing, search
from tests.agy_delegate.outside_s_cases import outside_s_characters

SEPARATORS = ("  ", "\t", " \t", "\u00a0", "\u3000", "")


class RejectedCommandsTest(CommandRuleCase):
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
        """UT-TC-607-managed-12c: S の外の文字（二重引用符・PowerShell が引用符とみなす U+2018〜U+201E・全角・拡張 B 等）を含む値と、空の検索語。"""
        commands = [search("", N + "/a")]
        for char in outside_s_characters():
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
        commands = []
        for command in (listing(N), search("a", N + "/a")):
            commands += [" " + command, command + " ", command + "\n", command + "; Remove-Item x",
                         "x" + command, command + "x", "&" + command, command + "\r"]
        self.assert_rejected(commands)

    def test_separators_and_simple_match_position(self):
        """UT-TC-607-managed-12f: 要素の区切りは半角空白1つ（二重・tab・NBSP・全角空白・欠落は不可）、-SimpleMatch は最後だけ。"""
        commands = []
        for sep in SEPARATORS:
            commands += [f"Get-ChildItem{sep}-LiteralPath '{N}'", f"Get-ChildItem -Name{sep}-LiteralPath '{N}'",
                         f"Get-ChildItem -LiteralPath{sep}'{N}'", f"Select-String{sep}-Pattern 'a' -Path '{N}/a'",
                         f"Select-String -Pattern{sep}'a' -Path '{N}/a'",
                         f"Select-String -Pattern 'a'{sep}-Path '{N}/a'",
                         f"Select-String -Pattern 'a' -Path{sep}'{N}/a'",
                         f"Select-String -Pattern 'a' -Path '{N}/a'{sep}-SimpleMatch"]
        commands += [f"Select-String -Pattern 'a' -SimpleMatch -Path '{N}/a'",
                     f"Select-String -SimpleMatch -Pattern 'a' -Path '{N}/a'",
                     f"Select-String -Pattern 'a' -SimpleMatch -Path '{N}/a' -SimpleMatch"]
        self.assert_rejected(commands)


if __name__ == "__main__":
    unittest.main()
