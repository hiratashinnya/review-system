"""許可コマンドの正規表現を、RE2 と Python で意味が同じ構文に限って RE2 の意味で評価する（試験の支援）。

RE2 の $ は（複数行の指定が無ければ）文字列の末尾だけに一致する。Python の $ は末尾の改行の前にも
一致するので、評価の前に $ と \\z を \\Z へ読み替え、re.search で判定する（先頭と末尾の固定は規則の側に要る）。
"""

import re

UNSUPPORTED_GROUPS = ("(?=", "(?!", "(?<=", "(?<!", "(?>", "(?#", "(?P=", "(?(")
UNSUPPORTED_ESCAPES = set("ZGuUNpPwWdDsSbB123456789")
POSSESSIVE = re.compile(r"(?<!\\)[*+?}]\+")
INLINE_FLAGS = re.compile(r"\(\?(?:[A-Za-z]+(?:-[A-Za-z]+)?|-[A-Za-z]+)[:)]")


def re2_incompatibilities(pattern: str) -> list[str]:
    """RE2 に無い構文と、RE2 と Python で意味が変わる構文（\\w 等の Unicode の扱い）を挙げる。"""
    found = [group for group in UNSUPPORTED_GROUPS if group in pattern]
    if POSSESSIVE.search(pattern):
        found.append("possessive")
    index, in_class = 0, False
    while index < len(pattern):
        if pattern[index] == "\\" and index + 1 < len(pattern):
            if pattern[index + 1] in UNSUPPORTED_ESCAPES or ord(pattern[index + 1]) >= 128:
                found.append("\\" + pattern[index + 1])
            index += 2
        else:
            char = pattern[index]
            if char == "[" and not in_class:
                in_class = True
                index += 1
                if pattern[index:index + 1] == "^":
                    index += 1
                if pattern[index:index + 1] == "]":
                    index += 1
                continue
            if char == "]" and in_class:
                in_class = False
            if char == "(" and not in_class and (flag := INLINE_FLAGS.match(pattern, index)):
                found.append(flag.group())
            index += 1
    return found


def _python_form(pattern: str) -> str:
    out, index, in_class = [], 0, False
    while index < len(pattern):
        char = pattern[index]
        if char == "\\" and index + 1 < len(pattern):
            escaped = pattern[index:index + 2]
            out.append("\\Z" if escaped == "\\z" and not in_class else escaped)
            index += 2
            continue
        if char == "[" and not in_class:
            in_class = True
        elif char == "]" and in_class:
            in_class = False
        out.append("\\Z" if char == "$" and not in_class else char)
        index += 1
    return "".join(out)


def re2_matches(pattern: str, text: str) -> bool:
    """規則がコマンド全体に一致するか（RE2 の意味）。互換でない構文なら AssertionError。"""
    problems = re2_incompatibilities(pattern)
    if problems:
        raise AssertionError(f"RE2 と互換でない、または意味の変わる構文: {problems}")
    return re.search(_python_form(pattern), text) is not None
