"""Validate proposal state transitions and references."""

from __future__ import annotations

from . import routing as routing_module
from . import schema as schema_module
from .check_git import QUEUE_PREFIX, _base_proposal_statuses, _unresolved_base_level
from .check_transitions import ALLOWED_TRANSITIONS
from .model import ERROR, Finding
from .store import Store


def check_proposals(
    store: Store, base: str | None, *, require_base: bool = False
) -> list[Finding]:
    """P1〜P4。"""
    findings: list[Finding] = []
    ledger_ids = store.ids(schema_module.LEDGER)
    base_status = _base_proposal_statuses(store, base)
    if base is None:
        findings.append(Finding(
            "P1", _unresolved_base_level(require_base), QUEUE_PREFIX,
            "比較対象（merge base）を解決できないため状態遷移を検査していない",
        ))
    for document in store.of(schema_module.PROPOSAL):
        data = document.data
        status = data.get("status", "")
        where = document.relpath

        previous = base_status.get(document.relpath)
        if previous is not None and (previous, status) not in ALLOWED_TRANSITIONS:
            findings.append(Finding(
                "P1", ERROR, f"{where}::status",
                f"許可されていない状態遷移: {previous} → {status}",
            ))

        if status == "approved":
            for key in ("decided_by", "decided_at", "decided_in"):
                if not data.get(key):
                    findings.append(Finding(
                        "P2", ERROR, f"{where}::{key}",
                        "approved には承認者・承認日・承認した棚卸し記録が必要",
                    ))
        if status == "rejected" and not data.get("decision_reason"):
            findings.append(Finding(
                "P2", ERROR, f"{where}::decision_reason",
                "rejected には却下理由が必要（理由なき却下を記録に残さない）",
            ))
        if status == "applied":
            for key in ("issue_ref", "applied_pr"):
                if not data.get(key):
                    findings.append(Finding(
                        "P2", ERROR, f"{where}::{key}",
                        "applied には反映先の Issue 参照と PR 番号が必要",
                    ))

        derived = data.get("derived_from", [])
        if not derived:
            findings.append(Finding(
                "P3", ERROR, f"{where}::derived_from",
                "改訂案は必ず1件以上の台帳エントリから導出する",
            ))
        for entry_id in derived:
            if entry_id not in ledger_ids:
                findings.append(Finding(
                    "P3", ERROR, f"{where}::derived_from",
                    f"実在しない台帳エントリを指している: {entry_id}",
                ))

        expected, node_paths, issue_paths = routing_module.expected_routing(
            data.get("target_assets", [])
        )
        if expected is None and node_paths and issue_paths:
            findings.append(Finding(
                "P4", ERROR, f"{where}::routing",
                "起票先が異なる資産が混在している（node: "
                f"{', '.join(node_paths)} / issue: {', '.join(issue_paths)}）。"
                "改訂案を分割する",
            ))
        elif expected is not None and data.get("routing") != expected:
            findings.append(Finding(
                "P4", ERROR, f"{where}::routing",
                f"判定表では {expected} になる対象資産に routing={data.get('routing')!r} が"
                "設定されている（.claude/rules/02-decision-process.md「起票先はプロジェクト"
                "区分で決める」）",
            ))
    return findings
