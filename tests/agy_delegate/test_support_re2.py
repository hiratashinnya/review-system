"""TD-28。コマンド規則を評価する支援の自己検査。"""

import unittest

from tests.agy_delegate.re2_fullmatch import re2_incompatibilities, re2_matches


class Re2SupportTest(unittest.TestCase):
    def assert_rejected_patterns(self, patterns):
        for pattern in patterns:
            with self.subTest(pattern=pattern):
                self.assertTrue(re2_incompatibilities(pattern))
                with self.assertRaises(AssertionError):
                    re2_matches(pattern, "a")

    def test_rejects_repetition_outside_subset(self):
        """28a: 下限の欠落・上限超過・入れ子・数字表記・連続・possessive を拒む。"""
        self.assert_rejected_patterns((
            "a{,255}", "a{,}", "a{1,4096}", "a{1001}", "a{2,1001}", "a{1001,}",
            "(?:a{100}){11}", "(?:a{100}|b){0,11}", "(?:(a{100})){11}", "a{2,1}",
            "a{1, 2}", "a{01}", "a{１}", "a{}", "a{-2}", "a**", "a*+",
            "a++", "a?+", "a{2}+", "a{2,}+", "a{1,2}+", "a*??", "a?{2}",
        ))

    def test_rejects_groups_and_flags_outside_subset(self):
        """28b: フラグ・名前付き捕捉・lookaround・コメント・条件分岐などを拒む。"""
        self.assert_rejected_patterns((
            "(?>a)", "(?#comment)a", "(?P<n>a)(?P=n)", "(?<name>a)", "(?P<n>a)",
            "(?'n'a)", "(?|a|b)", "(?R)", "(?=a)a", "(?!a)b", "(?<=a)b", "(?<!a)b",
            "(a)?(?(1)a|b)", "(?m)a", "(?x)a", "(?m:a)", "(?-s:a)", "(?i-m:a)",
            "(?i)a", "(?s)a", "(?U)a", "(?a)a", "(?u:a)", "(?L:a)", "(?im-sx:a)",
            "(", "a)",
        ))

    def test_rejects_escapes_and_classes_outside_subset(self):
        """28c: 意味が異なる escape・文字 class・集合演算を拒む。"""
        self.assert_rejected_patterns((
            r"(a)\1", r"\0", r"\123", r"\x41", r"\x{41}", r"\C", r"\Q..\E",
            r"\pN", r"\p{Greek}", r"\P{Greek}", r"\N{LATIN CAPITAL LETTER A}",
            r"\Z", r"\G", r"\b", r"\B", r"\d", r"\D", r"\s", r"\S", r"\w", r"\W",
            r"\a", r"\t", r"\n", r"\r", r"\f", r"\v", r"\u0041", r"\U00000041",
            r"\g<1>", r"\k<n>", r"\q", r"\あ", "a\\", r"[\A]", r"[\z]", r"[\d]",
            "[[:alpha:]]", "[[:^alpha:]]", "[a[b]]", "[a&&b]", "[a--b]", "[a||b]",
            "[a~~b]", "[]]", "[]", "[^]", "[abc", "[z-a]", "a]", "a}",
        ))

    def test_accepts_common_tokens_and_preserves_end_of_text(self):
        """28d: 許可した字句・境界値・両端固定・escape の意味を確かめる。"""
        examples = (
            ("^A$", "A", True), ("^A$", "A\n", False), ("^A$", "xA", False),
            (r"\A(A|B)\z", "B", True), (r"\A(A|B)\z", "B\n", False),
            (r"^\.\-\/\ \(\?\+\{\}\\$", ".-/ (?+{}\\", True),
            (r"^[A-Za-z0-9 /_.:\-ぁ-ゟァ-ヿ㐀-䶿一-鿿]+$", "日本語/㐀-a 1", True),
            (r"^[^'\/][\[\]$()&]$", "a$", True), (r"^[^'\/][\[\]$()&]$", "/$", False),
            (r"^[a\&\&b]$", "&", True), (r"^\(\?m\)$", "(?m)", True),
            ("^[a(?x)]+$", "(?x)", True), ("^.$", "\n", False), ("^.$", "\r", True),
            (r"^a*?b+?c??d{0}e{2}?f{1,}?g{1,2}?$", "abceeffgg", True),
            ("a", "xab", True),
        )
        for pattern, value, expected in examples:
            with self.subTest(pattern=pattern, value=value):
                self.assertEqual(re2_incompatibilities(pattern), [])
                self.assertEqual(re2_matches(pattern, value), expected)
        limits = (("^(?:a{100}){10}$", 1000, True), ("^(?:a{100}){0,10}$", 900, True),
                  ("^a{1000,}$", 1001, True), ("^a{1000}$", 999, False), ("^a{1,1000}$", 1001, False))
        for pattern, count, expected in limits:
            with self.subTest(pattern=pattern, repetitions_of_a=count):
                self.assertEqual(re2_incompatibilities(pattern), [])
                self.assertEqual(re2_matches(pattern, "a" * count), expected)
