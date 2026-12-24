"""setup apply: 今の設定が保全物と同じときだけ、run lock の中で、baseline と依頼元 W の管理形を書く。

段の順と理由は UT-TD-607-setup の 1.2。照合を通っていない中身を baseline が認める時点を作らないため、baseline は最初の照合の
指紋だけから作り、書いた後で失敗しても、baseline も設定も戻さない。
"""

from pathlib import Path

from .managed_baseline import UNWRITABLE, baseline_reasons_for, write_baseline
from .managed_classification import classify_global_permissions
from .managed_switch import WRITE_UNVERIFIED, write_managed_permissions
from .managed_workspace import workspace_guidance
from .request_preflight import requester_reasons
from .run_lock import held_run_lock
from .run_observations import utc_now
from .settings_layer_types import SettingsFiles
from .setup_admission import admitted_settings_files
from .setup_checks import CheckedSettings, checked_settings
from .setup_global_content import read_global_content
from .stop_reasons import reasons_of, stop_on


def apply_report(executable: Path, workspace: Path, backup: Path, backup_sha256: str) -> dict:
    """baseline を書く前に断ったときは、理由と案内だけを持つ。applied_utc は成功のときだけ持つ。"""
    report = {"reasons": [], "guidance": [], "applied_utc": None, "settings_sha256_before": None,
              "settings_sha256_after": None, "baseline": None}
    try:
        files = admitted_settings_files(executable, requester_reasons(workspace))
        with held_run_lock():
            _apply_exclusively(files, workspace, backup, backup_sha256, report)
    except ValueError as error:
        report["reasons"] = reasons_of(error)
        report["guidance"] = list(workspace_guidance(report["reasons"]))
    return report


def _apply_exclusively(files: SettingsFiles, workspace: Path, backup: Path, backup_sha256: str, report: dict) -> None:
    """書いたものを、書くたびに report に入れる。理由があれば、その段で止まる ValueError。"""
    checked = checked_settings(files, backup, backup_sha256)
    report["baseline"] = _written_baseline(checked)
    report["settings_sha256_before"] = checked.settings_sha256
    try:
        checked_settings(files, backup, backup_sha256)
        _write_managed_form(files.global_file, workspace)
        report["settings_sha256_after"] = _verified_settings_sha256(files, workspace)
    except ValueError:
        report["settings_sha256_after"] = read_global_content(files.global_file).settings_sha256
        raise
    report["applied_utc"] = utc_now()


def _written_baseline(checked: CheckedSettings) -> dict:
    """置き場を辿れない理由（所有者・mode など）も、書けない理由に揃える。"""
    try:
        return write_baseline(checked.global_other_sha256, checked.project, checked.shared)
    except ValueError:
        raise ValueError(UNWRITABLE) from None


def _write_managed_form(global_file: Path, workspace: Path) -> None:
    """書く直前に W が依頼元の条件を外れたときと、設定の入れ子が深すぎて書けないとき（RecursionError）も write_failed。"""
    try:
        reasons = write_managed_permissions(global_file, workspace)
    except (OSError, RuntimeError, ValueError):
        reasons = ("settings_global_write_failed",)
    stop_on(reasons)


def _verified_settings_sha256(files: SettingsFiles, workspace: Path) -> str | None:
    """読み直した1つの中身が W の管理形で、permissions のほかと層が baseline と同じなら、その中身の SHA-256。

    分類は file を読み直すので、その SHA-256 が、読み直した中身と同じときだけ使う。
    """
    written = read_global_content(files.global_file)
    classified = classify_global_permissions(files.global_file)
    reasons = [*baseline_reasons_for(written.other_sha256, files.project_file, files.shared_file)]
    if classified.write_root != workspace or classified.settings_sha256 != written.settings_sha256:
        reasons.append(WRITE_UNVERIFIED)
    stop_on(reasons)
    return written.settings_sha256
