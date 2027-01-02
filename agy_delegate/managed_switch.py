"""global の permissions だけを依頼元 W の管理形へ書き換え、読み直して確かめる（I3）。

write は現在の分類に依らず書く（setup apply 用）。switch は現在がある依頼元の管理形のときだけ書く（run 用）。
"""

import json
from pathlib import Path

from .file_replacement import replace_with_new_file
from .managed_classification import classify_global_permissions
from .managed_permissions import managed_permissions
from .managed_settings_document import read_settings_object

WRITE_UNVERIFIED = "settings_global_write_unverified"


def write_managed_permissions(settings_path: Path, workspace: Path) -> tuple[str, ...]:
    """成功は空、読み直しが W の管理形と違えば write_unverified（元へ戻さない）。

    不正な W・N を作れない distro・JSON object として読めない global は、書かずに ValueError。
    置換の失敗は OSError（元の bytes と一時 file の不在を保つ）。
    """
    permissions = managed_permissions(workspace)
    document = read_settings_object(settings_path)
    document["permissions"] = permissions
    encoded = (json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    replace_with_new_file(settings_path, encoded)
    written = classify_global_permissions(settings_path)
    if written.reasons or written.write_root != workspace:
        return (WRITE_UNVERIFIED,)
    return ()


def switch_managed_permissions(settings_path: Path, workspace: Path) -> tuple[str, ...]:
    """管理形でなければ書かずに分類の理由を返す。既に W の管理形なら書かない。"""
    current = classify_global_permissions(settings_path)
    if current.reasons:
        return current.reasons
    if current.write_root == workspace:
        return ()
    return write_managed_permissions(settings_path, workspace)
