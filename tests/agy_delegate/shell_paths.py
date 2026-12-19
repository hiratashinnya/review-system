"""hook の script の中の path の式を、W の root と script の位置から評価する（試験の支援）。"""

import os
import re
from pathlib import Path

NAME = r"[A-Za-z_][A-Za-z0-9_]*"
SCRIPT_SELF = re.compile(r"\$\{BASH_SOURCE\[0\]\}|\$\{BASH_SOURCE\}|\$BASH_SOURCE\b|\$0\b")
DIRNAME = re.compile(r'\$\(dirname(?: --)? "?([^"$`()]*)"?\)')
CD_PWD = re.compile(r'\$\(cd(?: --)? "?([^"$`()]*)"?(?: 2>/dev/null)? && pwd(?: -P)?\)')
PROJECT_DIR = re.compile(r"\$\{CLAUDE_PROJECT_DIR(?::-[^{}]*)?\}|\$CLAUDE_PROJECT_DIR\b")
TOPLEVEL = "$(git rev-parse --show-toplevel)"


def evaluate_path(text: str, root: Path, script: Path | None, variables: dict) -> Path | None:
    """解決できたら絶対 path、`$` や `` ` `` が残れば None（解決できない）。"""
    for _ in range(16):
        before = text
        if script is not None:
            text = SCRIPT_SELF.sub(lambda _m: str(script), text)
        text = DIRNAME.sub(lambda m: str(Path(m.group(1)).parent), text)
        text = CD_PWD.sub(lambda m: os.path.normpath(m.group(1)), text)
        text = text.replace(TOPLEVEL, str(root))
        text = PROJECT_DIR.sub(lambda _m: str(root), text)
        text = _known_variables(text, variables)
        if text == before:
            break
    if "$" in text or "`" in text or not text:
        return None
    path = Path(text)
    return Path(os.path.normpath(path if path.is_absolute() else root / path))


def _known_variables(text: str, variables: dict) -> str:
    def replace(match):
        name = match.group(1) or match.group(2)
        return str(variables[name]) if name in variables else match.group(0)
    return re.sub(rf"\$\{{({NAME})\}}|\$({NAME})", replace, text)


def record_assignment(words: list[str], root: Path, script: Path, variables: dict) -> bool:
    """代入だけの単純コマンドなら変数の値（path として評価できるものだけ）を記録して True。"""
    body = words[1:] if words and words[0] in ("export", "local", "readonly", "declare") else words
    if not body or not all(re.match(rf"{NAME}=", word) for word in body):
        return False
    for word in body:
        name, value = word.split("=", 1)
        path_like = "/" in value or "$" in value
        resolved = evaluate_path(value, root, script, variables) if path_like else None
        if resolved is None:
            variables.pop(name, None)
        else:
            variables[name] = resolved
    return True
