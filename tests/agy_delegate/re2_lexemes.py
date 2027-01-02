"""RE2 と Python に共通して使える文字・文字 class・繰り返しの字句。"""

import re
import string

from agy_delegate.permission_rules import SAFE_PATH

ESCAPABLE_PUNCTUATION = frozenset(string.punctuation + " ")
CLASS_OPERATORS = ("&&", "--", "||", "~~")
COUNTED = re.compile(r"\{(0|[1-9][0-9]{0,3})(?:,(0|[1-9][0-9]{0,3})?)?\}")
REPETITION_LIMIT = 1000


def literal(character: str) -> bool:
    return " " <= character <= "~" or SAFE_PATH.fullmatch(character) is not None


def escaped_end(pattern: str, start: int, *, anchors: bool = False) -> int:
    char = pattern[start + 1:start + 2]
    if char not in ESCAPABLE_PUNCTUATION and not (anchors and char in ("A", "z")):
        raise ValueError(f"許可リスト外の escape: {pattern[start:start + 2]!r}")
    return start + 2


def character_class_end(pattern: str, start: int) -> int:
    index = start + 1
    if pattern[index:index + 1] == "^":
        index += 1
    first = index
    while index < len(pattern):
        char = pattern[index]
        if char == "]" and index > first:
            return index + 1
        if char == "\\":
            index = escaped_end(pattern, index)
            continue
        if char in "[]" or pattern.startswith(CLASS_OPERATORS, index) or not literal(char):
            raise ValueError(f"許可リスト外の文字 class: {pattern[start:index + 2]!r}")
        index += 1
    raise ValueError("文字 class が閉じていない")


def repetition_token(pattern: str, start: int) -> tuple[int, int]:
    if pattern[start] == "{":
        match = COUNTED.match(pattern, start)
        if not match:
            raise ValueError(f"許可リスト外の繰り返し: {pattern[start:]!r}")
        minimum, upper = int(match[1]), match[2]
        maximum = minimum if upper is None else int(upper)
        if not minimum <= maximum <= REPETITION_LIMIT:
            raise ValueError(f"繰り返しの範囲が不正: {match[0]!r}")
        end, bound = match.end(), maximum
    else:
        end, bound = start + 1, 1
    if pattern[end:end + 1] == "?":
        end += 1
    if end < len(pattern) and pattern[end] in "*+?{":
        raise ValueError(f"繰り返しが連続: {pattern[start:end + 1]!r}")
    return end, bound
