"""CP の「起動口」を集める: hook の設定 file の各 command、.githooks/pre-commit、hook の directory の script（試験の支援）。"""

import json
from pathlib import Path

from tests.agy_delegate.hook_launch_forms import shell_launches

HOOK_DIRECTORIES = (".claude/hooks", ".codex/hooks", ".githooks")
SETTINGS_FILES = (".claude/settings.json", ".codex/hooks.json")


def entry_launches(root: Path, problems: list[str]) -> list:
    """設定 file の各 command と .githooks/pre-commit の launch。解析できない形は problems に足す。"""
    launches = []
    for relative in SETTINGS_FILES:
        for command in _commands(json.loads((root / relative).read_text(encoding="utf-8"))):
            found, issues = shell_launches(command, root, None, f"{relative}: {command}")
            launches.extend(found)
            problems.extend(issues)
    launches.append(("shell_file", root / ".githooks/pre-commit", ".githooks/pre-commit"))
    return launches


def _commands(value) -> list[str]:
    if isinstance(value, dict):
        own = [value["command"]] if isinstance(value.get("command"), str) else []
        return own + [item for key, child in value.items() if key != "command" for item in _commands(child)]
    if isinstance(value, list):
        return [item for child in value for item in _commands(child)]
    return []


def hook_scripts(root: Path) -> list[Path]:
    """3つの hook の directory の下の script（.sh・.py と shebang を持つ file）。"""
    found = []
    for relative in HOOK_DIRECTORIES:
        for path in sorted((root / relative).rglob("*")):
            if path.is_file() and (path.suffix in (".sh", ".py") or path.read_bytes()[:2] == b"#!"):
                found.append(path)
    return found
