"""Check asset paths, cross-document references and canonical bytes."""

from __future__ import annotations

from . import schema as schema_module
from .model import ERROR, Finding
from .paths import FeedbackPathError
from .relocated_assets import resolve_asset
from .schema import SPECS
from .storage_context import asset_root
from .store import Store, canonical_text


def check_paths_exist(store: Store) -> list[Finding]:
    """L2: 資産パスの実在。"""
    findings: list[Finding] = []
    targets = (
        (schema_module.LEDGER, "affected_assets"),
        (schema_module.PROPOSAL, "target_assets"),
    )
    for kind, key in targets:
        for document in store.of(kind):
            for candidate in document.data.get(key, []):
                where = f"{document.relpath}::{key}"
                try:
                    resolved = resolve_asset(candidate, asset_root(store.root), store.root)
                except FeedbackPathError as exc:
                    findings.append(Finding("L2", ERROR, where, str(exc)))
                    continue
                if not resolved.exists():
                    findings.append(Finding(
                        "L2", ERROR, where,
                        f"実在しない資産パス: {candidate}",
                    ))
    return findings


def check_id_references(store: Store) -> list[Finding]:
    """L3: 文書 id 参照の実在（``supersedes`` / ``decided_in``）。"""
    findings: list[Finding] = []
    ledger_ids = store.ids(schema_module.LEDGER)
    triage_ids = store.ids(schema_module.TRIAGE)
    for document in store.of(schema_module.LEDGER):
        target = document.data.get("supersedes", "")
        if target and target not in ledger_ids:
            findings.append(Finding(
                "L3", ERROR, f"{document.relpath}::supersedes",
                f"実在しない台帳エントリを指している: {target}",
            ))
        if target and target == document.document_id:
            findings.append(Finding(
                "L3", ERROR, f"{document.relpath}::supersedes",
                "自分自身を supersedes にはできない",
            ))
    for document in store.of(schema_module.PROPOSAL):
        target = document.data.get("decided_in", "")
        if target and target not in triage_ids:
            findings.append(Finding(
                "L3", ERROR, f"{document.relpath}::decided_in",
                f"実在しない棚卸し記録を指している: {target}",
            ))
    return findings


def check_canonical(store: Store) -> list[Finding]:
    """L7: 保存されているバイト列が canonical 表現と一致する。"""
    findings: list[Finding] = []
    for kind, spec in SPECS.items():
        for document in store.of(kind):
            expected = canonical_text(spec, document.data)
            if document.text != expected:
                findings.append(Finding(
                    "L7", ERROR, document.relpath,
                    "canonical 表現と一致しない（手編集の疑い）。"
                    " 訂正は CLI（new-entry / amend-proposal / triage-close）で行う",
                ))
    return findings
