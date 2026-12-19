"""hook の shell script を、閉包の計算に要る範囲で単純コマンドへ分ける（試験の支援）。"""

import re

HEREDOC_OPERATOR = re.compile(r"(?<!<)<<(-?)[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")
HEREDOC_TOKEN = re.compile(r"__HEREDOC_([0-9]+)__")
SEPARATORS = "\n;&|()"


class ShellFormError(ValueError):
    """閉包を求められない shell の形（未終端の heredoc や引用など）。"""


def simple_commands(text: str) -> list[tuple[list[str], list[str]]]:
    """(引用を外した語の列, その単純コマンドに付いた heredoc の本文の列) を出現順に返す。"""
    source, bodies = _extract_heredocs(text)
    found: list[tuple[list[str], list[int]]] = []
    _parse(source, found)
    return [(words, [bodies[index] for index in refs]) for words, refs in found]


def _extract_heredocs(text: str) -> tuple[str, list[str]]:
    lines, kept, bodies, position = text.split("\n"), [], [], 0
    while position < len(lines):
        line, pending = lines[position], []
        position += 1
        if not line.lstrip().startswith("#"):
            def mark(match, pending=pending):
                pending.append((match.group(3), match.group(1) == "-"))
                return f" __HEREDOC_{len(bodies) + len(pending) - 1}__ "
            line = HEREDOC_OPERATOR.sub(mark, line)
        kept.append(line)
        for tag, strip_tabs in pending:
            body = []
            while True:
                if position >= len(lines):
                    raise ShellFormError(f"heredoc_unterminated:{tag}")
                candidate = lines[position]
                position += 1
                if (candidate.lstrip("\t") if strip_tabs else candidate) == tag:
                    break
                body.append(candidate)
            bodies.append("\n".join(body))
    return "\n".join(kept), bodies


def _parse(source: str, found: list) -> None:
    state = {"words": [], "refs": [], "word": None, "discard": False}
    index = 0
    while index < len(source):
        char = source[index]
        if char in " \t":
            _end_word(state)
        elif char in SEPARATORS:
            _end_command(state, found)
        elif char == "#" and state["word"] is None:
            index = _line_end(source, index) - 1
        elif char in "<>":
            index = _redirection(source, index, state) - 1
        else:
            piece, index = _word_piece(source, index, found)
            state["word"] = (state["word"] or "") + piece
            continue
        index += 1
    _end_command(state, found)


def _word_piece(source: str, index: int, found: list) -> tuple[str, int]:
    char = source[index]
    if char == "\\":
        if source.startswith("\\\n", index):
            return "", index + 2
        return source[index + 1:index + 2], index + 2
    if char == "'":
        end = source.find("'", index + 1)
        if end < 0:
            raise ShellFormError("single_quote_unterminated")
        return source[index + 1:end], end + 1
    if char == '"':
        return _double_quoted(source, index + 1, found)
    if char == "$" or char == "`":
        return _expansion(source, index, found)
    return char, index + 1


def _double_quoted(source: str, index: int, found: list) -> tuple[str, int]:
    text = ""
    while index < len(source):
        char = source[index]
        if char == '"':
            return text, index + 1
        if char == "\\" and source[index + 1:index + 2] in ('"', "\\", "$", "`"):
            text, index = text + source[index + 1], index + 2
        elif char in "$`":
            piece, index = _expansion(source, index, found)
            text += piece
        else:
            text, index = text + char, index + 1
    raise ShellFormError("double_quote_unterminated")


def _expansion(source: str, index: int, found: list) -> tuple[str, int]:
    if source.startswith("$((", index):
        end = matching_close(source, index + 1)
        return source[index:end + 1], end + 1
    if source.startswith("$(", index):
        end = matching_close(source, index + 1)
        _parse(source[index + 2:end], found)
        return source[index:end + 1], end + 1
    if source.startswith("${", index):
        end = matching_close(source, index + 1)
        _nested_substitutions(source[index + 2:end], found)
        return source[index:end + 1], end + 1
    if source[index] == "`":
        end = source.find("`", index + 1)
        if end < 0:
            raise ShellFormError("backquote_unterminated")
        _parse(source[index + 1:end], found)
        return source[index:end + 1], end + 1
    return "$", index + 1


def _nested_substitutions(inner: str, found: list) -> None:
    start = inner.find("$(")
    while start >= 0:
        end = matching_close(inner, start + 1)
        _parse(inner[start + 2:end], found)
        start = inner.find("$(", end + 1)


def matching_close(source: str, index: int) -> int:
    """source[index] の開き括弧（( か {）に対応する閉じ括弧の位置。引用の中は数えない。"""
    opening = source[index]
    closing = ")" if opening == "(" else "}"
    depth, position, quote = 0, index, None
    while position < len(source):
        char = source[position]
        if char == "\\" and quote != "'":
            position += 2
            continue
        if quote:
            quote = None if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == opening:
            depth += 1
        elif char == closing:
            depth -= 1
            if depth == 0:
                return position
        position += 1
    raise ShellFormError("bracket_unterminated")


def _line_end(source: str, index: int) -> int:
    end = source.find("\n", index)
    return len(source) if end < 0 else end


def _redirection(source: str, index: int, state: dict) -> int:
    if state["word"] is not None and state["word"].isdigit():
        state["word"] = None
    _end_word(state)
    while index < len(source) and source[index] in "<>&":
        index += 1
    if source[index - 1] == "&":
        while index < len(source) and (source[index].isdigit() or source[index] == "-"):
            index += 1
        return index
    state["discard"] = True
    return index


def _end_word(state: dict) -> None:
    word, state["word"] = state["word"], None
    if word is None:
        return
    token = HEREDOC_TOKEN.fullmatch(word)
    if token:
        state["refs"].append(int(token.group(1)))
    elif state["discard"]:
        state["discard"] = False
    else:
        state["words"].append(word)


def _end_command(state: dict, found: list) -> None:
    _end_word(state)
    if state["words"] or state["refs"]:
        found.append((state["words"], state["refs"]))
    state["words"], state["refs"], state["discard"] = [], [], False
