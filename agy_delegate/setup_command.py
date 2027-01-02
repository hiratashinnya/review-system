"""CLI の setup（変更前の設定の保全と、初回の設定適用）の引数と、操作ごとの処理。主文脈だけが使う。"""

from pathlib import Path

from .setup_apply import apply_report
from .setup_backup import backup_report

REPORTS = {"backup": backup_report, "apply": apply_report}


def add_setup_parser(commands) -> None:
    """commands は CLI の add_subparsers の戻り値。設定の file は実行ファイルの配置だけから決めるので、設定の path を渡す引数は無い。"""
    actions = commands.add_parser("setup").add_subparsers(dest="action", required=True)
    for name in REPORTS:
        action = actions.add_parser(name)
        action.add_argument("--executable", type=Path, required=True)
        if name == "apply":
            action.add_argument("--workspace", type=Path, required=True)
            action.add_argument("--backup", type=Path, required=True)
            action.add_argument("--backup-sha256", required=True)


def setup_report(action: str, **arguments) -> dict:
    return REPORTS[action](**arguments)
