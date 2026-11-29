"""Manual read-only check; no hook or workflow registration."""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from .gitfiles import source_path, tracked_paths, verify_root
from .model import Report
from .policy import load_policy
from .scanner import scan

POLICY_PATH = "content_policy_lint/policy.json"


def render(report: Report, output: str) -> str:
    summary = {"files_checked": report.files_checked,
               "affected_files": len({v.path for v in report.violations}),
               "violation_count": len(report.violations),
               "by_rule": dict(Counter(v.rule for v in report.violations))}
    if output == "json":
        return json.dumps({"summary": summary,
                           "violations": [asdict(v) for v in report.violations]},
                          ensure_ascii=False, indent=2)
    lines = [f"{v.path}:{v.line} [{v.file_type}/{v.rule}] {v.match!r}: {v.remediation}"
             for v in report.violations]
    return "\n".join(lines + [json.dumps(summary, ensure_ascii=False)])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="content_policy_lint")
    parser.add_argument("command", choices=["check"])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--paths", nargs="+", help="explicit repository-relative files")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    try:
        root = Path(args.root).resolve(strict=True)
        verify_root(root)
        policy = load_policy(source_path(root, POLICY_PATH))
        paths = tracked_paths(root) if args.paths is None else args.paths
        report = scan(root, policy, paths)
        print(render(report, args.format))
    except (OSError, ValueError, re.error, subprocess.CalledProcessError) as exc:
        print(f"content_policy_lint: {exc}", file=sys.stderr)
        return 2
    return 1 if report.violations else 0
