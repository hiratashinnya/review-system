"""Python のコードの中の子プロセスの起動を AST で調べる（試験の支援。CP の (4)(5)）。"""

import ast
from pathlib import Path

from tests.agy_delegate.python_reach import root_packages

PYTHON_EXECUTABLES = {"python", "python3"}
OS_PROCESS_PREFIXES = ("system", "popen", "exec", "spawn", "posix_spawn")


def launched_modules(tree: ast.AST, root: Path, origin: str) -> tuple[list[str], list[str]]:
    """python を先頭に置く argv の literal から -m の module を集める。他の形は (4) の problem。"""
    modules, problems = [], []
    for node in ast.walk(tree):
        if isinstance(node, (ast.List, ast.Tuple)) and node.elts and _is_python(node.elts[0]):
            module = _module_argument(node.elts[1:], root)
            if module is None:
                problems.append(f"(4) {origin}:{node.lineno}: python の argv が -m <W の package> の形でない")
            else:
                modules.append(module)
    return modules, problems


def _is_python(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant):
        return node.value in PYTHON_EXECUTABLES
    return (isinstance(node, ast.Attribute) and node.attr == "executable"
            and isinstance(node.value, ast.Name) and node.value.id == "sys")


def _text(node: ast.AST) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _module_argument(rest: list, root: Path) -> str | None:
    index = 0
    while index < len(rest) and (_text(rest[index]) or "").startswith("-") and _text(rest[index]) != "-m":
        index += 1
    if index + 1 >= len(rest) or _text(rest[index]) != "-m":
        return None
    name = _text(rest[index + 1])
    if name is None or name.split(".")[0] not in root_packages(root):
        return None
    return name


def forbidden_calls(tree: ast.AST, origin: str) -> list[str]:
    """shell=True・os.system/exec*/spawn*/popen・runpy・importlib.import_module・__import__ を (5) とする。"""
    problems = []
    for node in ast.walk(tree):
        label = _forbidden_label(node)
        if label:
            line = getattr(node, "lineno", 0)
            problems.append(f"(5) {origin}:{line}: {label}")
    return problems


def _forbidden_label(node: ast.AST) -> str | None:
    if isinstance(node, ast.keyword) and node.arg == "shell":
        is_false = isinstance(node.value, ast.Constant) and node.value.value is False
        return None if is_false else "shell="
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        owner, attr = node.value.id, node.attr
        if owner == "os" and attr.startswith(OS_PROCESS_PREFIXES):
            return f"os.{attr}"
        if owner == "runpy" or (owner == "importlib" and attr == "import_module"):
            return f"{owner}.{attr}"
    if isinstance(node, ast.Import) and any(alias.name == "runpy" for alias in node.names):
        return "import runpy"
    if isinstance(node, ast.ImportFrom):
        names = [alias.name for alias in node.names]
        if node.module == "runpy" or (node.module == "importlib" and "import_module" in names):
            return f"from {node.module} import"
        if node.module == "os" and any(name.startswith(OS_PROCESS_PREFIXES) for name in names):
            return "from os import"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "__import__":
        return "__import__"
    return None
