"""依頼の事前検査。設定も lock も読まず、W の中に何も作らず、当たる理由を全部返す。

path の在否と種別は os.path と os.stat で決める（Path.is_file などは、辿れない path で例外を出すかが Python の版で変わる）。
"""

import os
from pathlib import Path

from .managed_workspace import workspace_reasons
from .types import Request


def preflight_reasons(request: Request) -> list[str]:
    reasons = []
    if request.caller_state != "ready":
        reasons.append("caller_stopped" if request.caller_state == "stopped" else "caller_state_unverified")
    reasons += requester_reasons(request.workspace)
    reasons += executable_reasons(request.executable)
    if type(request.print_timeout) is not int or not 1 <= request.print_timeout <= 3600:
        reasons.append("print_timeout_invalid")
    if not request.prompt:
        reasons.append("prompt_empty")
    if request.images and (not isinstance(request.brain, Path) or not os.path.isdir(request.brain)):
        reasons.append("brain_unavailable")
    return reasons


def requester_reasons(workspace: Path) -> tuple[str, ...]:
    """依頼元の理由。検証が例外にする W は、その固定の名前を理由にする。"""
    try:
        return workspace_reasons(workspace)
    except ValueError as error:
        return ("workspace_missing" if _is_missing(workspace) else str(error),)


def executable_reasons(executable: Path) -> tuple[str, ...]:
    """実行できる通常 file でないか、辿れなければ unavailable。"""
    if os.path.isfile(executable) and os.access(executable, os.X_OK):
        return ()
    return ("executable_unavailable",)


def _is_missing(path: Path) -> bool:
    """無いと確かめられたときだけ True（辿れない path は、無いとみなさない）。"""
    try:
        os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return True
    except (OSError, ValueError):
        return False
    return False
