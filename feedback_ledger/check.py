"""Compatibility API for feedback ledger checks (L2–L7, P1–P4, T1)."""

from __future__ import annotations

from .check_documents import check_canonical, check_id_references, check_paths_exist
from .check_git import (
    DEFAULT_BASE_REFS, LEDGER_PREFIX, QUEUE_PREFIX, _base_blob, _base_files,
    _base_proposal_statuses, _git, _unresolved_base_level, resolve_base,
)
from .check_immutable import check_immutability
from .check_proposal import ALLOWED_TRANSITIONS, check_proposals
from .check_triage import check_triage
from .check_weeks import _week_gaps
from .model import Finding
from .store import load_store


def run_checks(
    root,
    *,
    canonical: bool = False,
    base_ref: str | None = None,
    require_base: bool = False,
) -> list[Finding]:
    """全規則を実行して findings を返す（表示・終了コードは CLI 側）。

    ``require_base=True`` のときだけ、base 未解決による L6・P1 の skip を WARN から
    ERROR へ昇格させる（``check --require-base``）。
    """
    store = load_store(root)
    base = resolve_base(root, base_ref)
    findings = list(store.findings)
    findings.extend(check_paths_exist(store))
    findings.extend(check_id_references(store))
    findings.extend(check_immutability(store, base, require_base=require_base))
    findings.extend(check_proposals(store, base, require_base=require_base))
    findings.extend(check_triage(store))
    if canonical:
        findings.extend(check_canonical(store))
    return findings
