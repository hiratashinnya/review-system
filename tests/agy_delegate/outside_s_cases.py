"""コマンドの値と依頼元の path で共通に使う、字種 S の外の文字。"""

import string

from agy_delegate.permission_rules import SAFE_PATH

NON_ASCII_OUTSIDE_S = ("\u00a0\u2013\u2014\u2015\ufeff\U00020000\U00020bb7\U0002a6d6"
                       + "".join(map(chr, range(0x2018, 0x201F)))
                       + "".join(map(chr, range(0x3000, 0x3040)))
                       + "".join(map(chr, range(0xFF01, 0xFF5F))))


def outside_s_characters() -> list[str]:
    """字種 S（SAFE_PATH）の外の ASCII 記号・制御文字と非 ASCII の試験文字。"""
    characters = [c for c in string.punctuation if c not in "/_.:-"] + list("\n\t\r\x0b\x0c")
    characters += list(NON_ASCII_OUTSIDE_S)
    inside = [c for c in characters if SAFE_PATH.fullmatch(c)]
    if inside:
        raise AssertionError(f"S の中の文字を S の外として選んだ: {inside}")
    return characters
