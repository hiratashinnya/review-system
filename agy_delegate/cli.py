"""書かない診断（inspect）と、検査省略のない直接実行入口（run）と、設定の保全と初回の適用（setup）。"""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .results import public_identifier, public_status
from .runner import run, run_in_order
from .settings_inspection import inspection_report
from .setup_command import add_setup_parser, report_line, setup_report
from .types import Request


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="agy を、設定と実行環境を検査してから起動する")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "run"):
        command = commands.add_parser(name)
        command.add_argument("--workspace", type=Path, required=True)
        command.add_argument("--executable", type=Path, required=True)
        if name == "run":
            command.add_argument("--prompt", required=True, action="append")
            command.add_argument("--print-timeout", type=int, required=True)
            command.add_argument("--conversation")
            command.add_argument("--images", action="store_true")
            command.add_argument("--brain", type=Path)
            command.add_argument("--caller-state", choices=("ready", "stopped"), required=True)
    add_setup_parser(commands)
    args = vars(parser.parse_args(argv))
    command = args.pop("command")
    if command != "run":
        report = inspection_report(**args) if command == "inspect" else setup_report(**args)
        print(json.dumps(report, ensure_ascii=False) if command == "inspect" else report_line(report))
        return int(bool(report["reasons"]))
    prompts = args.pop("prompt")
    if len(prompts) > 1 and args["conversation"] is not None:
        parser.error("multiple prompts cannot be combined with --conversation")
    requests = [Request(**args, prompt=prompt) for prompt in prompts]
    results = run_in_order(requests) if len(prompts) > 1 else [run(requests[0])]
    for result in results:
        _print_result(result)
    return int(any(result.exit_code for result in results))


def _print_result(result):
    public = asdict(result)
    public["status"] = public_status(result.status)
    public["conversation_id"] = public_identifier(result.conversation_id)
    public["response"] = "[redacted: local result.json]" if result.response is not None else None
    public["error"] = "[redacted: local result.json]" if result.error is not None else None
    public["denied_actions"] = ["[redacted]" for action in result.denied_actions]
    public["artifacts"] = ["[local artifact]" for artifact in result.artifacts]
    print(json.dumps(public, ensure_ascii=False))
