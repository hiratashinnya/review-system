"""python のコードから import と -m の子プロセスを辿り、W の module を閉包へ集める（試験の支援）。

walk は hook_import_closure.py が作る辞書（root・modules・problems・pending）。求められない形は problems に入れる。
"""

import ast
import sys

from tests.agy_delegate.python_launches import forbidden_calls, launched_modules
from tests.agy_delegate.python_reach import (imported_names, module_file, module_name,
                                             root_packages, sys_path_changes)


def python_source(walk: dict, code: str, origin: str, inline: bool) -> None:
    """script の python（inline は heredoc の (b)(d)）の import と起動を閉包へ足す。"""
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
            add_module(walk, name, origin)


def _scan_launches(walk: dict, tree: ast.AST, origin: str) -> None:
    modules, problems = launched_modules(tree, walk["root"], origin)
    walk["problems"].extend(problems + forbidden_calls(tree, origin))
    for name in modules:
        add_module(walk, name, f"{origin} (子プロセス -m {name})", launched=True)


def add_module(walk: dict, dotted: str, origin: str, launched: bool = False) -> None:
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


def close_modules(walk: dict) -> None:
    """pending の module を読み、import で届く W の module を閉包が閉じるまで足す。"""
    root = walk["root"]
    while walk["pending"]:
        name = walk["pending"].pop()
        path = module_file(root, name)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        label = str(path.relative_to(root))
        _scan_launches(walk, tree, label)
        for imported in imported_names(tree, module_name(root, path), path.name == "__init__.py"):
            if module_file(root, imported):
                add_module(walk, imported, label)
