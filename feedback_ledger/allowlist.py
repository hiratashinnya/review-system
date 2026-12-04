"""Load and validate the selected narrative exception configuration."""

from contextlib import contextmanager
from contextvars import ContextVar
import json
from pathlib import Path

from .allowlist_types import AllowlistEntry, RULES, collapse
from .paths_guard import FeedbackPathError, resolve_within_repo
from .storage_context import external_root

ALLOWLIST: tuple[AllowlistEntry, ...] | None = None
_VALIDATED: ContextVar[tuple[AllowlistEntry, ...] | None] = ContextVar(
    "feedback_validated_allowlist", default=None
)
_LEGACY_FILE = "feedback_ledger/migration_allowlist.json"
_EXTERNAL_FILE = ".ai/feedback/migration_allowlist.json"


def registration_location() -> str:
    if external_root() is not None:
        return f"台帳 checkout の {_EXTERNAL_FILE}"
    return f"従来モードの {_LEGACY_FILE}（実データを公開しないこと）"


def _load_allowlist(path: Path) -> tuple[AllowlistEntry, ...]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        if path.is_symlink():
            raise FeedbackPathError("invalid ledger allowlist") from exc
        return ()
    except (OSError, ValueError) as exc:
        raise FeedbackPathError("invalid ledger allowlist") from exc

    try:
        if not isinstance(raw, list):
            raise ValueError("expected JSON array")
        for item in raw:
            if not isinstance(item, dict) or not all(
                isinstance(value, str) for value in item.values()
            ):
                raise ValueError("expected object with string fields")
        return tuple(AllowlistEntry(**item) for item in raw)
    except (ValueError, TypeError) as exc:
        raise FeedbackPathError("invalid ledger allowlist") from exc


def _read_selected_allowlist() -> tuple[AllowlistEntry, ...]:
    root = external_root()
    if root is None:
        if ALLOWLIST is not None:
            return ALLOWLIST
        return _load_allowlist(Path(__file__).with_name(Path(_LEGACY_FILE).name))
    return _load_allowlist(resolve_within_repo(_EXTERNAL_FILE, root))


@contextmanager
def validated_allowlist():
    """Validate all entries once before a command and pin its configuration."""
    token = _VALIDATED.set(_read_selected_allowlist())
    try:
        yield
    finally:
        _VALIDATED.reset(token)


def _active_allowlist() -> tuple[AllowlistEntry, ...]:
    entries = _VALIDATED.get()
    return entries if entries is not None else _read_selected_allowlist()


def is_allowlisted(document_id: str, rule: str, term: str, value: str):
    """Match the full registered value, or return None."""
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
