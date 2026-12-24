"""setup apply が記録する baseline の書込と、run と setup apply が行う照合。照合は何も書かない。

置き場は passwd の home の .local/state/agy-delegate/managed/v1/baseline.json（file 0600・directory 0700・同 UID・
祖先 symlink の拒否）。時刻は照合に使わない（I7）。
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from .cohort_private_io import private_file_bytes
from .file_replacement import replace_with_new_file
from .managed_baseline_schema import LAYERS, PROTOCOL, checked_baseline
from .managed_settings_fingerprints import global_other_sha256, layer_fingerprint
from .managed_state_directory import held_state_directory, state_directory
from .strict_json import load_json

BASELINE_NAME = "baseline.json"
MISSING = "settings_baseline_missing"
UNWRITABLE = "settings_baseline_unwritable"
GLOBAL_UNREADABLE = "settings_global_unreadable_or_invalid"
GLOBAL_CHANGED = "settings_global_other_members_changed"
LAYER_CHANGED = {"project": "settings_project_layer_changed", "shared": "settings_shared_layer_changed"}


def baseline_path() -> Path:
    return state_directory() / BASELINE_NAME


def record_baseline(global_path: Path, project_path: Path, shared_path: Path) -> dict:
    """baseline を置換で書き、内容を返す。

    global を JSON object として読めない・project か shared を読めない・書けないときは ValueError で、既存の記録を保つ。
    """
    return write_baseline(global_other_sha256(global_path), layer_fingerprint(project_path), layer_fingerprint(shared_path))


def write_baseline(global_other: str, project: dict, shared: dict) -> dict:
    """読み終えた中身の指紋（managed_settings_fingerprints の値）から baseline を置換で書き、内容を返す。設定も層も読まない。

    書けなければ ValueError で、既存の記録を保つ。
    """
    record = {"protocol": PROTOCOL, "recorded_utc": datetime.now(timezone.utc).isoformat(),
              "global_other_sha256": global_other, "project": project, "shared": shared}
    encoded = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    try:
        with held_state_directory(create=True) as directory:
            replace_with_new_file(Path(BASELINE_NAME), encoded, dir_fd=directory)
    except OSError:
        raise ValueError(UNWRITABLE) from None
    return record


def baseline_reasons(global_path: Path, project_path: Path, shared_path: Path) -> tuple[str, ...]:
    """一致なら空。無い・壊れた・安全でない baseline は missing だけ。読めない層はその層の理由。"""
    try:
        global_other = global_other_sha256(global_path)
    except ValueError:
        global_other = None
    return baseline_reasons_for(global_other, project_path, shared_path)


def baseline_reasons_for(global_other: str | None, project_path: Path, shared_path: Path) -> tuple[str, ...]:
    """baseline_reasons の、読み終えた global の指紋（作れなければ None）を受ける形。global は読まない。"""
    try:
        recorded = _read_baseline()
    except ValueError:
        return (MISSING,)
    reasons = []
    if global_other is None:
        reasons.append(GLOBAL_UNREADABLE)
    elif global_other != recorded["global_other_sha256"]:
        reasons.append(GLOBAL_CHANGED)
    for layer, path in zip(LAYERS, (project_path, shared_path)):
        try:
            changed = layer_fingerprint(path) != recorded[layer]
        except ValueError:
            changed = True
        if changed:
            reasons.append(LAYER_CHANGED[layer])
    return tuple(reasons)


def _read_baseline() -> dict:
    with held_state_directory() as directory:
        raw, _identity = private_file_bytes(directory, BASELINE_NAME)
    return checked_baseline(load_json(raw.decode("utf-8")))
