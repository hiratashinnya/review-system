"""許可コマンドの正規表現を、RE2 と Python で意味がそろう構文に限って評価する。"""

import re
from functools import lru_cache

from tests.agy_delegate.re2_lexemes import (REPETITION_LIMIT, character_class_end, escaped_end, literal,
                                           repetition_token)


def _python_form(pattern: str) -> str:
    output = []
    group_limits = [1]
    index, atom_limit = 0, 1
    while index < len(pattern):
        char = pattern[index]
        end, translated = index + 1, None
        if char in "*+?{":
            end, bound = repetition_token(pattern, index)
            atom_limit *= bound
            if atom_limit > REPETITION_LIMIT:
                raise ValueError(f"入れ子の繰り返しが上限を超える: {pattern[index:end]!r}")
            group_limits[-1] = max(group_limits[-1], atom_limit)
            output.append(pattern[index:end])
            index = end
            continue

        atom_limit = 1
        if char == "\\":
            end = escaped_end(pattern, index, anchors=True)
            if pattern[index:end] == r"\z":
                translated = r"\Z"
        elif char == "[":
            end = character_class_end(pattern, index)
        elif char == "(":
            if pattern.startswith("(?:", index):
                end = index + 3
            elif pattern.startswith("(?", index):
                raise ValueError(f"許可リスト外のグループ: {pattern[index:]!r}")
            group_limits.append(1)
        elif char == ")":
            if len(group_limits) == 1:
                raise ValueError("対応する開き括弧が無い")
            atom_limit = group_limits.pop()
            group_limits[-1] = max(group_limits[-1], atom_limit)
        elif char == "$":
            translated = r"\Z"
        elif char in "]}" or not literal(char):
            raise ValueError(f"許可リスト外の文字: {char!r}")
        output.append(translated if translated is not None else pattern[index:end])
        index = end
    if len(group_limits) != 1:
        raise ValueError("グループが閉じていない")
    return "".join(output)


@lru_cache(maxsize=32)
def _compile(pattern: str) -> re.Pattern:
    return re.compile(_python_form(pattern))


def re2_incompatibilities(pattern: str) -> list[str]:
    """共通構文の外に出た場合は、最初に検出した箇所を返す。"""
    try:
        _compile(pattern)
    except (ValueError, re.error, RecursionError) as exc:
        return [str(exc)]
    return []


def re2_matches(pattern: str, text: str) -> bool:
    """規則の両端の固定を含めて評価するため、RE2 の末尾を再現して search する。"""
    try:
        compiled = _compile(pattern)
    except (ValueError, re.error, RecursionError) as exc:
        raise AssertionError(f"RE2 と互換でない、または意味の変わる構文: {exc}") from exc
    return compiled.search(text) is not None
