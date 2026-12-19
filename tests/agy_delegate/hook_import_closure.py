"""hook・gate の起動口から import で到達する W の root 直下の package の閉包を求める（試験の支援）。

CP-607-agy-delegate の interfaces「実行面 E」の起動口・script の辿り方・閉包の求め方・
子プロセスとして起動する python の module をそのまま実装する。求められない形は problems に入れる。
"""

import ast
import json
import sys
from pathlib import Path

from tests.agy_delegate.hook_launch_forms import script_kind, shell_launches
from tests.agy_delegate.python_launches import forbidden_calls, launched_modules
from tests.agy_delegate.python_reach import (imported_names, module_file, module_name,
                                             root_packages, sys_path_changes)

HOOK_DIRECTORIES = (".claude/hooks", ".codex/hooks", ".githooks")
SETTINGS_FILES = (".claude/settings.json", ".codex/hooks.json")


def hook_import_closure(root: Path) -> tuple[set[str], list[str], dict[str, str]]:
    """(package の集合, problems, package ごとの最初の到達経路) を返す。"""
    walk = {"root": root, "scripts": set(), "modules": {}, "problems": [], "pending": []}
    for launch in _entry_launches(walk):
        _follow(walk, launch)
    while True:
        unreached = [path for path in _hook_scripts(root) if path not in walk["scripts"]]
        if not unreached:
            break
        for path in unreached:
            _follow(walk, (script_kind(path), path, f"到達しない script {path.relative_to(root)}"))
    _close_modules(walk)
    routes = {}
    for name, origin in walk["modules"].items():
        routes.setdefault(name.split(".")[0], f"{origin} -> {name}")
    return set(routes), walk["problems"], routes


def _entry_launches(walk: dict) -> list:
    root, launches = walk["root"], []
    for relative in SETTINGS_FILES:
        for command in _commands(json.loads((root / relative).read_text(encoding="utf-8"))):
            found, problems = shell_launches(command, root, None, f"{relative}: {command}")
            launches.extend(found)
            walk["problems"].extend(problems)
    launches.append(("shell_file", root / ".githooks/pre-commit", ".githooks/pre-commit"))
    return launches


def _commands(value) -> list[str]:
    if isinstance(value, dict):
        own = [value["command"]] if isinstance(value.get("command"), str) else []
        return own + [item for key, child in value.items() if key != "command" for item in _commands(child)]
    if isinstance(value, list):
        return [item for child in value for item in _commands(child)]
    return []


def _hook_scripts(root: Path) -> list[Path]:
    found = []
    for relative in HOOK_DIRECTORIES:
        for path in sorted((root / relative).rglob("*")):
            if path.is_file() and (path.suffix in (".sh", ".py") or path.read_bytes()[:2] == b"#!"):
                found.append(path)
    return found


def _follow(walk: dict, launch) -> None:
    kind, value, origin = launch
    root = walk["root"]
    if kind in ("shell_file", "python_file"):
        if value in walk["scripts"]:
            return
        walk["scripts"].add(value)
        origin = f"{origin} => {value.relative_to(root)}"
    if kind == "module":
        _add_module(walk, value, origin, launched=True)
    elif kind == "shell_file" or kind == "shell_text":
        script = value if kind == "shell_file" else None
        text = value.read_text(encoding="utf-8") if kind == "shell_file" else value
        found, problems = shell_launches(text, root, script, origin)
        walk["problems"].extend(problems)
        for item in found:
            _follow(walk, item)
    else:
        code = value.read_text(encoding="utf-8") if kind == "python_file" else value
        _python_source(walk, code, origin, inline=kind == "python_code")


def _python_source(walk: dict, code: str, origin: str, inline: bool) -> None:
    root = walk["root"]
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        walk["problems"].append(f"(2) {origin}: python として読めない: {error}")
        return
    changes = sys_path_changes(tree)
    names = imported_names(tree, "", False)
    if inline and not changes:
        tops = sorted({name.split(".")[0] for name in names} - set(sys.stdlib_module_names))
        for top in tops:
            walk["problems"].append(f"(2) {origin}: (d) の形で標準ライブラリでない名前を import する: {top}")
        names = []
    elif inline and set(changes) != {"insert0"}:
        walk["problems"].append(f"(2) {origin}: (b) の形でない sys.path の変更がある")
    _scan_launches(walk, tree, origin)
    for name in names:
        if module_file(root, name):
            _add_module(walk, name, origin)


def _scan_launches(walk: dict, tree: ast.AST, origin: str) -> None:
    modules, problems = launched_modules(tree, walk["root"], origin)
    walk["problems"].extend(problems + forbidden_calls(tree, origin))
    for name in modules:
        _add_module(walk, name, f"{origin} (子プロセス -m {name})", launched=True)


def _add_module(walk: dict, dotted: str, origin: str, launched: bool = False) -> None:
    """launched は -m で起動されたこと（package なら __main__ も実行される）を表す。"""
    root = walk["root"]
    top = dotted.split(".")[0]
    if top not in root_packages(root):
        if top not in sys.stdlib_module_names:
            walk["problems"].append(f"(1) {origin}: W にも標準ライブラリにも無い module: {dotted}")
        return
    if module_file(root, dotted) is None:
        walk["problems"].append(f"(1) {origin}: W の package に無い module: {dotted}")
        return
    parts = dotted.split(".")
    names = [".".join(parts[:end]) for end in range(1, len(parts) + 1)]
    if launched and module_file(root, dotted).name == "__init__.py" and module_file(root, f"{dotted}.__main__"):
        names.append(f"{dotted}.__main__")
    for name in names:
        if name not in walk["modules"]:
            walk["modules"][name] = origin
            walk["pending"].append(name)


def _close_modules(walk: dict) -> None:
    root = walk["root"]
    while walk["pending"]:
        name = walk["pending"].pop()
        path = module_file(root, name)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        label = str(path.relative_to(root))
        _scan_launches(walk, tree, label)
        for imported in imported_names(tree, module_name(root, path), path.name == "__init__.py"):
            if module_file(root, imported):
                _add_module(walk, imported, label)
