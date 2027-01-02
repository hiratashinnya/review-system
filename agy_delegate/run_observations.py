"""run の観測（時刻・設定と書込範囲の指紋・ラッパーの置き場・依頼元の差分）。path そのものは返さない。"""

import hashlib
import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from .managed_classification import classify_global_permissions
from .managed_classification_result import GlobalPermissionsClassification
from .native_paths import text_sha256
from .stop_reasons import reasons_of
from .types import Result
from .workspace_changes import LIMITATIONS, changes, snapshot


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def finished(result: Result) -> Result:
    """返る直前の時刻を持つ Result。実行記録を書いた run は、記録と同じ時刻を保つ。"""
    return replace(result, finished_utc=result.finished_utc or utc_now())


def wrapper_root_sha256() -> str:
    """package directory の canonical path の bytes の SHA-256（path は UTF-8 で表せないことがある）。"""
    return hashlib.sha256(os.fsencode(os.path.realpath(os.path.dirname(__file__)))).hexdigest()


def observed_settings(global_file: Path) -> tuple[str | None, str | None]:
    """今の global の bytes の SHA-256 と、書込範囲の指紋。"""
    current = classify_global_permissions(global_file)
    return current.settings_sha256, write_root_sha256(current)


def write_root_sha256(current: GlobalPermissionsClassification) -> str | None:
    """管理形の依頼元の path の SHA-256。管理形でなければ None。"""
    return text_sha256(str(current.write_root)) if current.write_root else None


@contextmanager
def observed_changes(workspace: Path, result: Result) -> Iterator[None]:
    """区間の前後の依頼元の差分を result に入れる。前を取れなければ、区間に入らず ValueError。

    後を取れなければ、区間の中の例外を隠さないように、理由と不完全の印を result に残すだけにする。
    """
    result.workspace_change_limitations = [*LIMITATIONS, "observation_incomplete"]
    before = snapshot(workspace)
    try:
        yield
    finally:
        try:
            result.workspace_changes = changes(before, snapshot(workspace))
            result.workspace_change_limitations = [*LIMITATIONS]
        except ValueError as error:
            result.reasons += reasons_of(error)
