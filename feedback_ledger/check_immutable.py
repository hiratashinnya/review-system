"""Check immutable ledger entries against the Git base."""

from __future__ import annotations

from pathlib import Path

from .check_git import LEDGER_PREFIX, _base_blob, _base_files, _unresolved_base_level
from .model import ERROR, Finding
from .store import Store


def check_immutability(
    store: Store, base: str | None, *, require_base: bool = False
) -> list[Finding]:
    """L6: merge base に在る台帳エントリのバイト変更・削除を拒否する。"""
    if base is None:
        return [Finding(
            "L6", _unresolved_base_level(require_base), LEDGER_PREFIX,
            "比較対象（merge base）を解決できないため immutability を検査していない",
        )]
    findings: list[Finding] = []
    for relative in _base_files(store.root, base, LEDGER_PREFIX):
        if not relative.endswith(".toml"):
            continue
        original = _base_blob(store.root, base, relative)
        current_path = Path(store.root) / relative
        if not current_path.is_file():
            findings.append(Finding(
                "L6", ERROR, relative,
                "merge base に在る台帳エントリが削除されている"
                "（訂正は新エントリ＋supersedes で行う）",
            ))
            continue
        if original is not None and current_path.read_bytes() != original:
            findings.append(Finding(
                "L6", ERROR, relative,
                "merge base に在る台帳エントリが変更されている"
                "（台帳は追記のみ。訂正は新エントリ＋supersedes で行う）",
            ))
    return findings
