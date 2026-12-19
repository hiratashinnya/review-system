"""hook・gate の起動口から import で到達する W の root 直下の package の閉包を求める（試験の支援）。

CP-607-agy-delegate の interfaces「実行面 E」の起動口・script の辿り方・閉包の求め方・
子プロセスとして起動する python の module をそのまま実装する。求められない形は problems に入れる。
起動口は hook_entry_points.py、python の import と起動の辿りは module_closure.py。
"""

from pathlib import Path

from tests.agy_delegate.hook_entry_points import entry_launches, hook_scripts
from tests.agy_delegate.hook_launch_forms import script_kind, shell_launches
from tests.agy_delegate.module_closure import add_module, close_modules, python_source


def hook_import_closure(root: Path) -> tuple[set[str], list[str], dict[str, str]]:
    """(package の集合, problems, package ごとの最初の到達経路) を返す。"""
    walk = {"root": root, "scripts": set(), "modules": {}, "problems": [], "pending": []}
    for launch in entry_launches(root, walk["problems"]):
        _follow(walk, launch)
    while True:
        unreached = [path for path in hook_scripts(root) if path not in walk["scripts"]]
        if not unreached:
            break
        for path in unreached:
            _follow(walk, (script_kind(path), path, f"到達しない script {path.relative_to(root)}"))
    close_modules(walk)
    routes = {}
    for name, origin in walk["modules"].items():
        routes.setdefault(name.split(".")[0], f"{origin} -> {name}")
    return set(routes), walk["problems"], routes


def _follow(walk: dict, launch) -> None:
    kind, value, origin = launch
    root = walk["root"]
    if kind in ("shell_file", "python_file"):
        if value in walk["scripts"]:
            return
        walk["scripts"].add(value)
        origin = f"{origin} => {value.relative_to(root)}"
    if kind == "module":
        add_module(walk, value, origin, launched=True)
    elif kind == "shell_file" or kind == "shell_text":
        script = value if kind == "shell_file" else None
        text = value.read_text(encoding="utf-8") if kind == "shell_file" else value
        found, problems = shell_launches(text, root, script, origin)
        walk["problems"].extend(problems)
        for item in found:
            _follow(walk, item)
    else:
        code = value.read_text(encoding="utf-8") if kind == "python_file" else value
        python_source(walk, code, origin, inline=kind == "python_code")
