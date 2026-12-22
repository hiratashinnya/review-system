"""依頼元 W が linked worktree の root で、他の登録済み worktree を内側に含まないかを、git を起動せずに確かめる。"""

from pathlib import Path

from .managed_native_root import is_windows_stable_path
from .permission_paths import checked_directory
from .worktree_registry import (UNREADABLE, common_git_directory, is_main_worktree, linked_admin_directory,
                                registered_administrations, registered_worktree_root)

MAIN_WORKTREE = "workspace_is_main_worktree"
NOT_LINKED_WORKTREE = "workspace_not_linked_worktree"
CONTAINS_OTHER_WORKTREE = "workspace_contains_other_worktree"
LINKED_WORKTREE_GUIDANCE = (
    "依頼元は linked worktree の root に限る。git worktree add で worktree を作り、その root を --workspace に渡して依頼し直す。",
)
UNREADABLE_ERRORS = (OSError, RuntimeError, ValueError)


def workspace_reasons(workspace: Path) -> tuple[str, ...]:
    """依頼元の理由の列（満たせば空）。W の中に何も作らない。

    前提の外の W（相対・不在・symlink の別名・..・字種 S の外・末尾が点か空白の要素）は ValueError。
    確定した理由は、読めない git の管理 file があっても返す。1つも確定せず内包を確かめられない W は ValueError。
    """
    workspace = checked_directory(workspace)
    if not is_windows_stable_path(str(workspace)):
        raise ValueError("workspace_path_unstable_on_windows")
    reasons = []
    try:
        if is_main_worktree(workspace):
            reasons.append(MAIN_WORKTREE)
        elif linked_admin_directory(workspace) is None:
            reasons.append(NOT_LINKED_WORKTREE)
        if _contains_other_worktree(workspace):
            reasons.append(CONTAINS_OTHER_WORKTREE)
    except UNREADABLE_ERRORS:
        if not reasons:
            raise ValueError(UNREADABLE) from None
    return tuple(reasons)


def workspace_guidance(reasons) -> tuple[str, ...]:
    """本体の作業ツリーか root でない directory のとき、worktree を作り直す固定の案内（path を含めない）。"""
    if MAIN_WORKTREE in reasons or NOT_LINKED_WORKTREE in reasons:
        return LINKED_WORKTREE_GUIDANCE
    return ()


def _contains_other_worktree(workspace: Path) -> bool:
    """読めた登録の1件でも内側にあれば True。内側に見つからず、読めない登録があれば ValueError。"""
    common = common_git_directory(workspace)
    if common is None:
        return False
    unreadable = False
    for administration in registered_administrations(common):
        try:
            root = registered_worktree_root(administration)
        except UNREADABLE_ERRORS:
            unreadable = True
            continue
        if root is not None and root != workspace and root.is_relative_to(workspace):
            return True
    if unreadable:
        raise ValueError(UNREADABLE)
    return False
