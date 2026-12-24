"""WU-607-managed の試験が対象 module を遅延 import し、未実装を Red として示す支援。

収集失敗（import 時の ImportError）を Red にしないため、対象は試験の中で require_* で取る。
require_module は対象 module 自体が無いとき、require_attr は取得した module に公開属性が無いときに AssertionError("implementation_missing: ...") にする。
"""

import _posixsubprocess
import contextlib
import importlib
import os
import re
import subprocess
import sys
from unittest.mock import patch

REASON_NAME = re.compile(r"[a-z0-9_]+")
CHILD_PROCESS_TARGETS = ("system", "popen", "posix_spawn", "posix_spawnp", "fork", "forkpty",
                         "execv", "execve", "execvp", "execvpe", "execl", "execle", "execlp", "execlpe",
                         "spawnv", "spawnve", "spawnvp", "spawnvpe", "spawnl", "spawnle", "spawnlp", "spawnlpe")
REAL_LAUNCHERS = tuple(getattr(os, name) for name in CHILD_PROCESS_TARGETS if hasattr(os, name)) + (
    _posixsubprocess.fork_exec,)
LAUNCHER_IDS = {id(launcher) for launcher in REAL_LAUNCHERS}


def require_module(name: str):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as error:
        if error.name == name:
            raise AssertionError(f"implementation_missing: {name}") from None
        raise


def require_attr(module_name: str, attribute: str):
    module = require_module(module_name)
    if not hasattr(module, attribute):
        raise AssertionError(f"implementation_missing: {module_name}.{attribute}")
    return getattr(module, attribute)


def _child_launched(*args, **kwargs):
    raise AssertionError("child_process_launched")


def bound_launchers(prefix: str = "agy_delegate") -> list[str]:
    """prefix の module が import 時に名前で束縛した起動 API（差替えが届かない呼出し）を挙げる。"""
    found = []
    for name, module in list(sys.modules.items()):
        if module is not None and (name == prefix or name.startswith(prefix + ".")):
            found += [f"{name}.{key}" for key, value in list(vars(module).items()) if id(value) in LAUNCHER_IDS]
    return found


@contextlib.contextmanager
def no_child_processes(prefix: str = "agy_delegate"):
    """子プロセスの起動を、呼ばれたら失敗する差替えにする（捕らえる範囲は UT-TD-607-managed の 2.）。

    subprocess は Popen._execute_child（どの名前で Popen を引いても通る層）で、os の起動 API は module 属性で捕らえる。
    差替えの届かない import 時の束縛（from os import system 等）は、入る前に失敗にする。
    """
    bound = bound_launchers(prefix)
    if bound:
        raise AssertionError(f"child_process_api_bound_at_import: {bound}")
    with contextlib.ExitStack() as stack:
        stack.enter_context(patch.object(subprocess.Popen, "_execute_child", side_effect=_child_launched))
        stack.enter_context(patch.object(_posixsubprocess, "fork_exec", side_effect=_child_launched))
        for name in CHILD_PROCESS_TARGETS:
            if hasattr(os, name):
                stack.enter_context(patch.object(os, name, side_effect=_child_launched))
        yield


def reason_set(case, reasons) -> set[str]:
    """理由は重複の無い固定の識別子の列（規則の文字列・path を含まない）。集合にして返す。"""
    case.assertIsInstance(reasons, (tuple, list))
    for reason in reasons:
        case.assertIsInstance(reason, str)
        case.assertIsNotNone(REASON_NAME.fullmatch(reason), f"理由名の形でない: {reason!r}")
    case.assertEqual(len(set(reasons)), len(reasons), f"理由が重複: {reasons}")
    return set(reasons)
