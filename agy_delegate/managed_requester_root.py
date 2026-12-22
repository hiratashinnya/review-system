"""global の管理形の N が指す依頼元 P を、存在しないか依頼元の条件を満たす directory のときだけ受け入れる。

存在する entry（dangling symlink を含む）で依頼元の条件を満たさない P と、存在を確かめられない P は allow_too_broad。
"""

import os
from pathlib import Path

from .managed_native_root import requester_path
from .managed_workspace import workspace_reasons
from .permission_rules import SAFE_PATH


def requester_root(native: str) -> tuple[Path | None, str]:
    """受け入れれば (P, "")。そうでなければ (None, 分類の理由の語幹)。"""
    path = requester_path(native)
    if path is None:
        return None, "unrecognized"
    try:
        os.lstat(path)
    except (FileNotFoundError, NotADirectoryError, ValueError):
        return (path, "") if SAFE_PATH.fullmatch(str(path)) else (None, "unrecognized")
    except OSError:
        return None, "allow_too_broad"
    try:
        qualified = not workspace_reasons(path)
    except ValueError:
        qualified = False
    return (path, "") if qualified else (None, "allow_too_broad")
