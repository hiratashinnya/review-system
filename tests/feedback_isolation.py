"""Run the normal test discovery with an independent synthetic operational ledger."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from feedback_ledger.operational_storage import PRIVATE_ORIGIN, ROOT_ENV
from feedback_ledger.schema import LEDGER_SPEC, PROPOSAL_SPEC
from feedback_ledger.slugify_ref import slugify_topic
from feedback_ledger.tomlwrite import dumps
from tests.unit.test_feedback_ledger import ledger_data, proposal_data


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True,
                          check=True).stdout


def create_decoy(root):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "user.name", "Fixture")
    git(root, "remote", "add", "origin", f"https://github.com/{PRIVATE_ORIGIN}.git")
    for name in ("ledger", "queue", "triage"):
        (root / ".ai/feedback" / name).mkdir(parents=True)
    data = ledger_data(topic="Synthetic operational ledger")
    data["id"] = f'FBK-{data["occurred_at"]:%Y%m%d}-{slugify_topic(data["topic"])}'
    (root / ".ai/feedback/ledger" / (data["id"] + ".toml")).write_text(
        dumps(LEDGER_SPEC, data), encoding="utf-8")
    proposal = proposal_data(id="FBP-20260919-synthetic-operational", derived_from=[data["id"]])
    (root / ".ai/feedback/queue" / (proposal["id"] + ".toml")).write_text(
        dumps(PROPOSAL_SPEC, proposal), encoding="utf-8")
    (root / ".ai/feedback/migration_allowlist.json").write_text("[]\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "synthetic operational fixture")


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file() and ".git" not in p.relative_to(root).parts}


def main():
    with TemporaryDirectory(prefix="feedback-isolation-") as temporary:
        root = Path(temporary).resolve()
        create_decoy(root)
        before = snapshot(root)
        head = git(root, "rev-parse", "HEAD")
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "tests"],
            env={**os.environ, ROOT_ENV: str(root)}, check=False,
        )
        if snapshot(root) != before or git(root, "rev-parse", "HEAD") != head:
            print("Synthetic operational ledger was modified", file=sys.stderr)
            return 1
        if git(root, "status", "--porcelain"):
            print("Synthetic operational ledger checkout is dirty", file=sys.stderr)
            return 1
        print("Synthetic operational ledger unchanged (all file bytes and HEAD).", flush=True)
        return result.returncode


if __name__ == "__main__":
    sys.exit(main())
