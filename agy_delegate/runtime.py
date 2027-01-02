"""依頼を渡す agy を起動する前の照合（設定の3層・baseline・Windows 側・実行ファイル）。どれも読むだけで、当たる理由を全部返す。"""

from pathlib import Path

from .cohort_executable import executable_sha256
from .launch_conditions import LaunchConditions
from .managed_baseline import baseline_reasons
from .managed_classification import classify_global_permissions
from .managed_classification_result import GlobalPermissionsClassification
from .settings_layer_types import SettingsFiles
from .settings_sources import settings_files
from .stop_reasons import reasons_of
from .types import Request
from .windows_probe import read_windows_binding

EXECUTABLE_MISMATCH = "executable_identity_mismatch"


def verify_runtime(request: Request, executable_digest: str) -> list[str]:
    """設定を書く前の照合。設定か層に理由があれば、Windows helper を起動しない。

    executable_digest は、WSL 側で計算した実行ファイルの SHA-256。
    """
    try:
        files = settings_files(request.executable)
    except ValueError as error:
        return reasons_of(error)
    reasons = settings_reasons(classify_global_permissions(files.global_file), files)
    return reasons or _windows_reasons(request, executable_digest)


def settings_reasons(current: GlobalPermissionsClassification, files: SettingsFiles) -> list[str]:
    """現在の global の分類と、baseline との照合。"""
    return list(dict.fromkeys((*current.reasons, *baseline_reasons(*files))))


def recheck_reasons(request: Request, conditions: LaunchConditions) -> list[str]:
    """版照会の後の再照合。時間のかかる実行ファイルを先に読み、設定は起動に最も近い値で確かめる。"""
    digest = current_executable_sha256(request.executable)
    current = classify_global_permissions(conditions.files.global_file)
    reasons = settings_reasons(current, conditions.files)
    if (current.settings_sha256, current.write_root) != (conditions.settings_sha256, request.workspace):
        reasons.append("settings_global_changed_during_run")
    if digest != conditions.executable_sha256:
        reasons.append(EXECUTABLE_MISMATCH)
    return reasons


def current_executable_sha256(executable: Path) -> str | None:
    """読めない・大きすぎる・読む間に変わった実行ファイルは None。"""
    try:
        return executable_sha256(executable)
    except (OSError, ValueError):
        return None


def _windows_reasons(request: Request, executable_digest: str) -> list[str]:
    try:
        reply = read_windows_binding(request)
    except ValueError as error:
        return reasons_of(error)
    reasons = []
    if reply["agy_process_running"]:
        reasons.append("agy_process_still_running")
    if reply["executable_sha256"] != executable_digest:
        reasons.append(EXECUTABLE_MISMATCH)
    return reasons
