"""hook の script と command から、python3 の起動と別 script の起動・読込を取り出す（試験の支援）。

launch は (種類, 値, 出所)。種類は module・python_code・python_file・shell_file・shell_text。problem は (1)〜(5) の番号で始める。
"""

from pathlib import Path

from tests.agy_delegate.launch_mentions import unexplained_launch_words
from tests.agy_delegate.shell_paths import evaluate_path, record_assignment
from tests.agy_delegate.shell_prefixes import command_words, launcher_name, later_launch_index
from tests.agy_delegate.shell_words import ShellFormError, simple_commands

PYTHON_VALUE_OPTIONS = {"-W", "-X"}


def shell_launches(text: str, root: Path, script: Path | None, origin: str):
    """script の本文（または hook の command 文字列）から (launches, problems) を返す。"""
    launches, problems, variables, explained = [], [], {}, set()
    try:
        commands = simple_commands(text)
    except ShellFormError as error:
        return [], [f"(3) {origin}: shell を解析できない（{error}）"]
    for index, (words, heredocs) in enumerate(commands):
        assigned = script is not None and record_assignment(words, root, script, variables)
        launch = None if assigned or "".join(words[:1]).startswith("#") else command_words(words)
        found, issues = _classify(launch, (root, script, variables, origin, heredocs)) if launch else ([], [])
        launches.extend(found)
        problems.extend(issues)
        explained |= {index} if found or issues else set()
    return launches, problems + unexplained_launch_words(text, commands, explained, origin)


def _classify(words: list[str], context):
    root, script, variables, origin, heredocs = context
    head, kind = words[0], launcher_name(words[0])
    if kind == "python":
        return _python(words, context)
    if kind == "shell":
        return _shell(words, context)
    if head in ("source", ".") and len(words) > 1:
        return _script_path(words[1], context, "shell_file")
    if "/" in head:
        path = evaluate_path(head, root, script, variables)
        if path is None or path.is_relative_to(root):
            return _script_path(head, context, None)
    index = later_launch_index(words)
    if index is None:
        return [], []
    return _classify(words[index:], (root, script, variables, f"{origin}（前置き {head} の後）", heredocs))


def _python(words, context):
    root, script, variables, origin, heredocs = context
    args, index = words[1:], 0
    # 1文字の option だけを読み飛ばす。-mX や -Pm のようにまとめた形は、(a)〜(d) に無いので script の不在の (3) になる。
    while index < len(args) and len(args[index]) == 2 and args[index][0] == "-" and args[index] not in ("-m", "-c"):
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
