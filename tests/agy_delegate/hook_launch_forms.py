"""hook の script と command から、python3 の起動と別 script の起動・読込を取り出す（試験の支援）。

返す launch は (種類, 値, 出所)。種類は module・python_code・python_file・shell_file・shell_text。
problem は CP の「閉包を求められない」場合の番号 (1)〜(5) を先頭に付けた文字列。
"""

import re
from pathlib import Path

from tests.agy_delegate.shell_paths import evaluate_path, record_assignment
from tests.agy_delegate.shell_words import ShellFormError, simple_commands

PREFIX_WORDS = {"exec", "!", "if", "then", "do", "else", "elif", "while", "until",
                "time", "nohup", "setsid", "{", "}"}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
VARIABLE_ONLY = re.compile(r"\$\{?[A-Za-z_][A-Za-z0-9_]*\}?")
PYTHON_VALUE_OPTIONS = {"-W", "-X"}


def shell_launches(text: str, root: Path, script: Path | None, origin: str):
    """script の本文（または hook の command 文字列）から (launches, problems) を返す。"""
    launches, problems, variables = [], [], {}
    try:
        commands = simple_commands(text)
    except ShellFormError as error:
        return [], [f"(3) {origin}: shell を解析できない（{error}）"]
    for words, heredocs in commands:
        if script is not None and record_assignment(words, root, script, variables):
            continue
        launch = command_words(words)
        if launch is None:
            continue
        context = (root, script, variables, origin, heredocs)
        found, issues = _classify(launch, context)
        launches.extend(found)
        problems.extend(issues)
    return launches, problems


def command_words(words: list[str]) -> list[str] | None:
    """前置き（代入・exec・timeout・$limiter 等）を外した語の列。存在の確認だけなら None。"""
    index = 0
    while index < len(words):
        word = words[index]
        if word in PREFIX_WORDS or ASSIGNMENT.match(word):
            index += 1
        elif word == "timeout":
            index += 1
            while index < len(words) and words[index].startswith("-"):
                index += 2 if words[index] in ("-k", "-s") else 1
            index += 1
        elif word == "env":
            index += 1
            while index < len(words) and (words[index].startswith("-") or ASSIGNMENT.match(words[index])):
                index += 1
        elif word == "command":
            if index + 1 < len(words) and words[index + 1] in ("-v", "-V"):
                return None
            index += 1
        elif VARIABLE_ONLY.fullmatch(word) and index + 1 < len(words):
            index += 1
        else:
            return words[index:]
    return None


def _classify(words: list[str], context):
    root, script, variables, origin, heredocs = context
    head = words[0]
    name = head.rsplit("/", 1)[-1] if "$" not in head else ""
    if name in ("python3", "python"):
        return _python(words, context)
    if name in ("bash", "sh"):
        return _shell(words, context)
    if head in ("source", ".") and len(words) > 1:
        return _script_path(words[1], context, "shell_file")
    if "/" in head:
        return _script_path(head, context, None)
    return [], []


def _python(words, context):
    root, script, variables, origin, heredocs = context
    args, index = words[1:], 0
    while index < len(args) and args[index].startswith("-") and args[index] not in ("-", "-m", "-c"):
        index += 2 if args[index] in PYTHON_VALUE_OPTIONS else 1
    if index < len(args) and args[index] == "-m" and index + 1 < len(args):
        return [("module", args[index + 1], origin)], []
    if index >= len(args) or args[index] == "-":
        if heredocs:
            return [("python_code", heredocs[0], origin)], []
        return [], [f"(1) {origin}: 標準入力から読む python3 の本文を特定できない: {words}"]
    if args[index] == "-c" or args[index] == "-m":
        return [], [f"(1) {origin}: (a)〜(d) に当たらない python3 の起動: {words}"]
    return _script_path(args[index], context, "python_file")


def _shell(words, context):
    root, script, variables, origin, heredocs = context
    args, index = words[1:], 0
    while index < len(args) and args[index].startswith(("-", "+")) and args[index] not in ("-", "-c"):
        index += 2 if args[index] in ("-o", "+o") else 1
    if index < len(args) and args[index] == "-c":
        return [], [f"(3) {origin}: 文字列で渡す shell の本文は辿れない: {words}"]
    if index >= len(args) or args[index] == "-":
        return ([("shell_text", heredocs[0], origin)], []) if heredocs else ([], [])
    return _script_path(args[index], context, "shell_file")


def _script_path(word, context, kind):
    root, script, variables, origin, heredocs = context
    path = evaluate_path(word, root, script, variables)
    if path is None:
        return [], [f"(3) {origin}: script の path を解決できない: {word}"]
    if not path.is_relative_to(root):
        return [], []
    if not path.is_file():
        return [], [f"(3) {origin}: script が存在しない: {path.relative_to(root)}"]
    return [(kind or script_kind(path), path, origin)], []


def script_kind(path: Path) -> str:
    """拡張子 .py か python の shebang なら python_file、それ以外は shell_file。"""
    if path.suffix == ".py":
        return "python_file"
    with path.open("rb") as stream:
        first = stream.readline(200)
    return "python_file" if first.startswith(b"#!") and b"python" in first else "shell_file"
