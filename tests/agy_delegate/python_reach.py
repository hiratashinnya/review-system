"""Python のコードから、W の module への import と子プロセスの -m 起動を AST で取り出す（試験の支援）。"""

import ast
import functools
from pathlib import Path


@functools.lru_cache(maxsize=None)
def root_packages(root: Path) -> frozenset[str]:
    return frozenset(child.name for child in root.iterdir()
                     if child.is_dir() and (child / "__init__.py").is_file())


def module_file(root: Path, dotted: str) -> Path | None:
    """W の root 直下の package の module なら、その .py（package は __init__.py）。"""
    parts = dotted.split(".")
    if not all(part.isidentifier() for part in parts) or parts[0] not in root_packages(root):
        return None
    base = root.joinpath(*parts)
    for candidate in (base / "__init__.py", base.with_suffix(".py")):
        if candidate.is_file():
            return candidate
    return None


def module_name(root: Path, path: Path) -> str:
    parts = list(path.relative_to(root).with_suffix("").parts)
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def imported_names(tree: ast.AST, current: str, is_package: bool) -> list[str]:
    """関数の中・相対を含む全 import 文の絶対名（親 package と from の名前の候補を含む）。"""
    names = []
    package = current if is_package else current.rpartition(".")[0]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                anchor = package.split(".") if package else []
                anchor = anchor[:len(anchor) - (node.level - 1)] if node.level > 1 else anchor
                base = ".".join([*anchor, *([base] if base else [])])
            names.append(base)
            names.extend(f"{base}.{alias.name}" for alias in node.names if alias.name != "*")
    expanded = []
    for name in names:
        parts = [part for part in name.split(".") if part]
        expanded.extend(".".join(parts[:end]) for end in range(1, len(parts) + 1))
    return expanded


def sys_path_changes(tree: ast.AST) -> list[str]:
    """sys.path を変える箇所。sys.path.insert(0, ...) は 'insert0'、それ以外は 'other'。"""
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and _is_sys_path(node.func.value):
            first = node.args[0] if node.args else None
            front = node.func.attr == "insert" and isinstance(first, ast.Constant) and first.value == 0
            found.append("insert0" if front else "other")
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(_is_sys_path(t) or (isinstance(t, ast.Subscript) and _is_sys_path(t.value)) for t in targets):
                found.append("other")
        elif isinstance(node, ast.Attribute) and node.attr == "addsitedir":
            found.append("other")
    return found


def _is_sys_path(node: ast.AST) -> bool:
    return (isinstance(node, ast.Attribute) and node.attr == "path"
            and isinstance(node.value, ast.Name) and node.value.id == "sys")
