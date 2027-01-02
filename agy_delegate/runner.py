"""run の入口: 受付と事前検査 → 2つの lock → lock の中の流れ → 記録 → 解放と確定。自動 retry はない。"""

import uuid
from pathlib import Path

from .exclusive_run import execute_exclusively
from .launch_identity import located_launch
from .managed_workspace import workspace_guidance
from .records import check_conversation, confirm_record, execution_lock, save_record, state_root
from .request_preflight import preflight_reasons
from .run_lock import held_run_lock
from .run_observations import finished, observed_settings, utc_now, wrapper_root_sha256
from .settings_layer_types import SettingsFiles
from .stop_reasons import reasons_of
from .types import Request, Result
from .workspace_batch import run_in_order

__all__ = ["run", "run_in_order"]


def run(request: Request) -> Result:
    """本番 API は検査注入を受けず、検査を満たさない依頼では、依頼を渡す agy を起動しない。"""
    return _run(request)


def _run(request: Request) -> Result:
    """どの理由で止まっても Result を返し、取った lock をすべて放してから返る。"""
    result = Result(uuid.uuid4().hex, accepted_utc=utc_now(), wrapper_root_sha256=wrapper_root_sha256(),
                    workspace_change_limitations=["observation_not_performed"])
    result.reasons = preflight_reasons(request)
    result.guidance = list(workspace_guidance(result.reasons))
    if not result.reasons:
        _run_admitted(request, result)
    return finished(result)


def _run_admitted(request: Request, result: Result) -> None:
    """事前検査を通った依頼を最後まで進め、止まった理由を result に入れる。"""
    try:
        request, files = located_launch(request)
        result.settings_sha256_at_accept, result.write_root_sha256_at_accept = observed_settings(files.global_file)
        markers = _run_with_locks(request, files, result)
        # 解放後の確定前に別実行が印を見て conversation_record_unconfirmed で拒否され得る（fail-close）。
        confirm_record(markers)
    except (OSError, ValueError) as error:
        result.reasons += reasons_of(error)
        if result.classification == "success_candidate":
            result.classification = "failed"


def _run_with_locks(request: Request, files: SettingsFiles, result: Result) -> list[Path]:
    """run lock を取った run だけが、どの理由で止まっても、lock を放す前に実行記録を書く。未確定の印を返す。"""
    root = state_root(request.workspace)
    with execution_lock(root, result.lock_attempts):
        check_conversation(root, request)
        with held_run_lock(result.lock_attempts):
            result.lock_acquired_utc = utc_now()
            (root / result.run_id).mkdir(mode=0o700)
            execute_exclusively(request, files, root, result)
            result.finished_utc = utc_now()
            return save_record(root, request, result)
