"""setup apply の照合: 保全物・global・2つの層を読み、当たる理由を全部返すか、照合を通った中身の指紋を渡す。何も書かない。"""

import hashlib
from pathlib import Path
from typing import NamedTuple

from .managed_baseline import GLOBAL_UNREADABLE
from .managed_baseline_schema import LAYERS
from .settings_file_read import read_settings_bytes
from .settings_layer_types import SettingsFiles
from .setup_global_content import read_global_content
from .setup_layer_check import checked_layer
from .stop_reasons import reasons_of, stop_on


class CheckedSettings(NamedTuple):
    """照合を通った中身の指紋。どれも、照合に使ったのと同じ1回の読取の bytes から計算してある。"""

    settings_sha256: str
    global_other_sha256: str
    project: dict
    shared: dict


def checked_settings(files: SettingsFiles, backup: Path, backup_sha256: str) -> CheckedSettings:
    """保全物・引数・今の global が同じで、global と層が適用の条件を満たせば返る。満たさなければ、理由を全部持つ ValueError。"""
    current = read_global_content(files.global_file)
    reasons = _backup_reasons(backup, backup_sha256, current.settings_sha256)
    if current.credits_disabled is False:
        reasons.append("settings_global_credits_not_disabled")
    layers = []
    for layer, path in zip(LAYERS, (files.project_file, files.shared_file)):
        try:
            layers.append(checked_layer(layer, path))
        except ValueError as error:
            reasons += reasons_of(error)
    if current.settings_sha256 is None or current.other_sha256 is None:
        raise ValueError(*reasons, GLOBAL_UNREADABLE)
    stop_on(reasons)
    return CheckedSettings(current.settings_sha256, current.other_sha256, *layers)


def _backup_reasons(backup: Path, expected_sha256: str, current_sha256: str | None) -> list[str]:
    """保全物か global を読めなければ、その比較の理由は付けない。"""
    try:
        saved_sha256 = hashlib.sha256(read_settings_bytes(backup)).hexdigest()
    except (OSError, ValueError):
        return ["settings_backup_unreadable"]
    reasons = [] if saved_sha256 == expected_sha256 else ["settings_backup_sha256_mismatch"]
    if current_sha256 not in (None, saved_sha256):
        reasons.append("settings_global_differs_from_backup")
    return reasons
