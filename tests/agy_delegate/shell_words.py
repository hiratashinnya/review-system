"""hook の shell script を閉包の計算に要る範囲で単純コマンドへ分ける（試験の支援。heredoc・括弧・語の組立ては shell_*.py）。"""

from tests.agy_delegate.shell_brackets import line_end, matching_close
from tests.agy_delegate.shell_command_state import end_command, end_word, new_state, redirection
from tests.agy_delegate.shell_form_error import ShellFormError
from tests.agy_delegate.shell_heredocs import extract_heredocs

SEPARATORS = "\n;&|()"


def simple_commands(text: str) -> list[tuple[list[str], list[str]]]:
    """(引用を外した語の列, その単純コマンドに付いた heredoc の本文の列) を出現順に返す。注釈は # で始まる1語の列にする。"""
    source, bodies = extract_heredocs(text)
    found: list[tuple[list[str], list[int]]] = []
    _parse(source, found)
    return [(words, [bodies[index] for index in refs]) for words, refs in found]


def _parse(source: str, found: list) -> None:
    state, index = new_state(), 0
    while index < len(source):
        char = source[index]
        if char in " \t":
            end_word(state)
        elif char in SEPARATORS:
            end_command(state, found)
        elif char == "#" and state["word"] is None:
            found.append(([source[index:line_end(source, index)]], []))
            index = line_end(source, index) - 1
        elif char in "<>":
            index = redirection(source, index, state) - 1
        else:
            piece, index = _word_piece(source, index, found)
            state["word"] = (state["word"] or "") + piece
            continue
        index += 1
    end_command(state, found)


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
