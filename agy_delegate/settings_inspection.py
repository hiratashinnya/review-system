"""inspect の報告。書かず、lock を取らず、子プロセスも起動せずに、依頼元・現在の global の分類・baseline を確かめる。"""

from pathlib import Path

from .launch_identity import located_launch
from .managed_classification import classify_global_permissions
from .managed_classification_result import GlobalPermissionsClassification
from .managed_workspace import workspace_guidance
from .request_preflight import executable_reasons, requester_reasons
from .run_observations import write_root_sha256
from .runtime import settings_reasons
from .stop_reasons import reasons_of, stop_on
from .types import Request

UNREAD = GlobalPermissionsClassification((), None, None)


def inspection_report(workspace: Path, executable: Path) -> dict:
    """指紋は現在の設定のもの（write_root_sha256 は、渡した workspace ではなく設定が指す依頼元）。"""
    current, settings_problems = _inspected_settings(workspace, executable)
    reasons = [*requester_reasons(workspace), *settings_problems]
    return {"classification": "invalid" if reasons else "managed", "reasons": reasons,
            "guidance": list(workspace_guidance(reasons)), "settings_sha256": current.settings_sha256,
            "write_root_sha256": write_root_sha256(current)}


def _inspected_settings(workspace: Path, executable: Path) -> tuple[GlobalPermissionsClassification, list[str]]:
    """実行ファイルが無いか配置が違えば、設定の置き場が決まらないので読まない。"""
    try:
        stop_on(executable_reasons(executable))
        _, files = located_launch(Request(workspace=workspace, executable=executable, prompt=""))
    except ValueError as error:
        return UNREAD, reasons_of(error)
    current = classify_global_permissions(files.global_file)
    return current, settings_reasons(current, files)
