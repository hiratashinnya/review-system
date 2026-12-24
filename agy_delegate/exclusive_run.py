"""2つの lock を持つ間の流れ: 照合 → 設定の切替 → 実行前の観測 → 版照会と起動 → 会話の確認と画像の回収。"""

import os
from pathlib import Path

from .artifacts import collect_images, image_snapshot
from .launch_conditions import LaunchConditions
from .managed_classification import classify_global_permissions
from .managed_switch import switch_managed_permissions
from .results import valid_id
from .run_observations import observed_changes
from .runtime import current_executable_sha256, verify_runtime
from .settings_layer_types import SettingsFiles
from .stop_reasons import reasons_of, stop_on
from .types import Request, Result
from .verified_process import execute_verified


def execute_exclusively(request: Request, files: SettingsFiles, root: Path, result: Result) -> None:
    """止まった理由も result に入れて返る。呼出元が、どの終わり方でも lock の保持中に実行記録を書けるようにする。"""
    try:
        conditions = _switched_conditions(request, files)
        images_before = image_snapshot(request.brain, request.conversation) if request.images else {}
        with observed_changes(request.workspace, result):
            execute_verified(request, conditions, root, result)
        _check_returned_conversation(request, root, result)
        if request.images and result.conversation_id:
            result.artifacts = collect_images(request.brain, result.conversation_id, images_before,
                                              root / result.run_id / "images")
    except (OSError, ValueError) as error:
        result.reasons += reasons_of(error)
    if result.reasons and result.classification == "success_candidate":
        result.classification = "failed"


def _switched_conditions(request: Request, files: SettingsFiles) -> LaunchConditions:
    """照合をすべて通してから、global を W の管理形に切り替える。理由があれば、設定を書かずに ValueError。"""
    digest = current_executable_sha256(request.executable)
    if digest is None:
        raise ValueError("executable_identity_unverified")
    stop_on(verify_runtime(request, digest))
    stop_on(_switch_reasons(files.global_file, request.workspace))
    return LaunchConditions(files, digest, classify_global_permissions(files.global_file).settings_sha256)


def _switch_reasons(global_file: Path, workspace: Path) -> tuple[str, ...]:
    """書けない失敗と、照合の間に W が依頼元の条件を外れたときは write_failed（設定は元のまま）。"""
    try:
        return switch_managed_permissions(global_file, workspace)
    except (OSError, RuntimeError, ValueError):
        return ("settings_global_write_failed",)


def _check_returned_conversation(request: Request, root: Path, result: Result) -> None:
    """継続は同じ会話 ID、新規は記録の無い会話 ID が返ったことを確かめる。形の正しくない ID では記録を探さない。"""
    if request.conversation and result.conversation_id != request.conversation:
        result.reasons.append("conversation_return_mismatch")
    if not request.conversation and valid_id(result.conversation_id) and os.path.lexists(
            root / f"conversation-{result.conversation_id}.json"):
        result.reasons.append("conversation_id_reused")
