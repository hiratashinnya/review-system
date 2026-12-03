"""Exact-value narrative exceptions; types preserve the public compatibility API."""

import json
from pathlib import Path

from .allowlist_types import AllowlistEntry, RULES, collapse
from .paths_guard import FeedbackPathError, resolve_within_repo
from .storage_context import external_root


ALLOWLIST: tuple[AllowlistEntry, ...] | None = None


def _load_allowlist(path: Path) -> tuple[AllowlistEntry, ...]:
    if not path.exists():
        return ()
    try:
        return tuple(AllowlistEntry(**item) for item in json.loads(
            path.read_text(encoding="utf-8")
        ))
    except (OSError, ValueError, TypeError) as exc:
        raise FeedbackPathError("invalid ledger allowlist") from exc


def _active_allowlist():
    root = external_root()
    if root is None:
        if ALLOWLIST is not None:
            return ALLOWLIST
        return _load_allowlist(Path(__file__).with_name("migration_allowlist.json"))
    return _load_allowlist(resolve_within_repo(".ai/feedback/migration_allowlist.json", root))


def is_allowlisted(document_id: str, rule: str, term: str, value: str):
    """(document_id, rule, term, value) に一致する登録があれば返す（無ければ ``None``）。"""
    lowered = collapse(term).casefold()
    body = collapse(value)
    for entry in _active_allowlist():
        if (
            entry.document_id == document_id
            and entry.rule == rule
            and collapse(entry.term).casefold() == lowered
            and collapse(entry.value) == body
        ):
            return entry
    return None
