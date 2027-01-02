"""依頼元 W の管理形（agy の permissions）を W だけから一意に作る。

allow は N への read_file・write_file と読み取り専用コマンドの2規則、ask は空、deny は N の中の corpus・E・G への write_file。
"""

from pathlib import Path

from .managed_commands import read_only_command_rules
from .managed_surfaces import AGENT_INSTRUCTION_PATHS, CORPUS_NODES_PATH, EXECUTION_SURFACE_PATHS
from .managed_workspace import workspace_reasons
from .native_paths import native_workspace_path

DENIED_PATHS = (CORPUS_NODES_PATH, *EXECUTION_SURFACE_PATHS, *AGENT_INSTRUCTION_PATHS)


def managed_permissions(workspace: Path) -> dict[str, list[str]]:
    """依頼元の条件を満たさない W・前提の外の W・N を作れない distro は ValueError。"""
    if workspace_reasons(workspace):
        raise ValueError("managed_workspace_not_requester")
    return managed_form(native_workspace_path(workspace))


def managed_form(native_root: str) -> dict[str, list[str]]:
    """N の管理形。N として正しくない native は ValueError（managed_native_root）。"""
    allow = [f"read_file({native_root})", f"write_file({native_root})", *command_permissions(native_root)]
    return {"allow": allow, "ask": [], "deny": denied_writes(native_root, DENIED_PATHS)}


def command_permissions(native_root: str) -> list[str]:
    return [f"command(regex:{rule})" for rule in read_only_command_rules(native_root)]


def denied_writes(native_root: str, paths) -> list[str]:
    """N の中の各相対 path への write_file の規則。"""
    return [f"write_file({native_root}/{path})" for path in paths]
