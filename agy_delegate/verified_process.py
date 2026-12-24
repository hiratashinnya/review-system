"""版照会と再照合を通してから継続の印を書き、依頼を渡す agy を1回だけ起動する。"""

import subprocess
from pathlib import Path

from .conversation_continuation import mark_continuation_started
from .launch_conditions import LaunchConditions
from .process import execute_prompt
from .results import adopt_reply
from .run_observations import observed_settings, utc_now
from .runtime import recheck_reasons
from .stop_reasons import stop_on
from .types import Request, Result
from .version import verified_version


def execute_verified(request: Request, conditions: LaunchConditions, root: Path, result: Result) -> None:
    """起動の前に止まれば、理由を持つ例外。印より前で止まった run は、旧会話記録を変えない。"""
    result.agy_launches += 1
    try:
        result.agy_version = verified_version(request)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        raise ValueError("agy_version_unverified_or_mismatch") from None
    stop_on(recheck_reasons(request, conditions))
    result.classification = "failed"  # 印から後が例外で終わった run の分類。応答を得たら、応答で決め直す。
    mark_continuation_started(root, request)
    _launch_prompt(request, conditions.files.global_file, result)


def _launch_prompt(request: Request, global_file: Path, result: Result) -> None:
    """起動そのものが例外で終わっても、起動の数と終了直後の観測を残す。"""
    result.settings_sha256_at_launch, result.write_root_sha256_at_launch = observed_settings(global_file)
    result.agy_launches += 1
    result.agy_prompt_launches += 1
    result.agy_started_utc = utc_now()
    try:
        adopt_reply(result, execute_prompt(request, result.run_id))
    finally:
        result.agy_finished_utc = utc_now()
        result.settings_sha256_at_exit, result.write_root_sha256_at_exit = observed_settings(global_file)
