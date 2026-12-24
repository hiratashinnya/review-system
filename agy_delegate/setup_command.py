"""CLI の setup（変更前の設定の保全と、初回の設定適用）の引数・操作ごとの処理・報告の1行。主文脈だけが使う。"""

import json
import sys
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


def report_line(report: dict) -> str:
    """報告の JSON。stdout の符号化で表せない文字があれば、全体を ASCII だけで書く（JSON として読めば同じ値に戻る）。

    home の path は、UTF-8 でない byte を対の無い surrogate で持つので、UTF-8 の stdout でも表せないことがある。
    """
    line = json.dumps(report, ensure_ascii=False)
    try:
        line.encode(sys.stdout.encoding or "utf-8")
    except UnicodeEncodeError:
        return json.dumps(report)
    return line
