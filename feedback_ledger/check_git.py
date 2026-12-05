"""Resolve the comparison base and read Git history."""

from __future__ import annotations

import shutil
import subprocess

from .model import ERROR, WARN, Finding
from .store import Store


LEDGER_PREFIX = ".ai/feedback/ledger/"
QUEUE_PREFIX = ".ai/feedback/queue/"
DEFAULT_BASE_REFS = ("origin/main", "main")


def _git(root, *args) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(root),
        capture_output=True,
        text=False,
        shell=False,
        check=False,
    )


def resolve_base(root, base_ref) -> str | None:
    """比較対象のコミットを解決する。解決できなければ ``None``。"""
    if shutil.which("git") is None:
        return None
    candidates = (base_ref,) if base_ref else DEFAULT_BASE_REFS
    for candidate in candidates:
        completed = _git(root, "rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}")
        if completed.returncode != 0:
            continue
        head = _git(root, "merge-base", candidate, "HEAD")
        if head.returncode == 0 and head.stdout.strip():
            return head.stdout.decode("utf-8").strip()
        return completed.stdout.decode("utf-8").strip()
    return None


def _base_files(root, base: str, prefix: str) -> list[str]:
    completed = _git(root, "ls-tree", "-r", "--name-only", "-z", base, "--", prefix)
    if completed.returncode != 0:
        return []
    return [item.decode("utf-8") for item in completed.stdout.split(b"\0") if item]


def _base_blob(root, base: str, relpath: str) -> bytes | None:
    completed = _git(root, "show", f"{base}:{relpath}")
    if completed.returncode != 0:
        return None
    return completed.stdout


def _unresolved_base_level(require_base: bool) -> str:
    """base 未解決を WARN で流すか ERROR で落とすか（``--require-base``）。

    既定は WARN（git の無い環境・shallow clone でビルドを必ず落とさないための意図的な
    非対称）。**base を解決できる前提の実行環境＝CI では ``require_base=True`` にして
    ERROR へ昇格させる**——そうしないと `fetch-depth: 0` が外れた瞬間に L6・P1 が無言で
    skip され、改ざん検知と状態遷移検査が効かないまま CI が緑になる（F-522-02）。
    """
    return ERROR if require_base else WARN


def _base_proposal_statuses(store: Store, base: str | None) -> dict:
    if base is None:
        return {}
    from .model import parse_toml  # 局所 import: 失敗しても check 全体は続行する

    statuses: dict[str, str] = {}
    for relative in _base_files(store.root, base, QUEUE_PREFIX):
        if not relative.endswith(".toml"):
            continue
        blob = _base_blob(store.root, base, relative)
        if blob is None:
            continue
        try:
            raw = parse_toml(blob.decode("utf-8"))
        except Exception:
            continue
        status = raw.get("status")
        if isinstance(status, str):
            statuses[relative] = status
    return statuses
