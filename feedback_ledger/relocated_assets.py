"""Resolve relocated historical references without rewriting immutable records."""

from pathlib import Path

from .paths_guard import resolve_within_repo

_HISTORY = "audit/2026-09-21-pipeline-redesign"
_LEDGER = ".ai/feedback"


def resolve_asset(candidate, code_root, ledger_root=None):
    code_root = Path(code_root).resolve()
    code_path = resolve_within_repo(candidate, code_root)
    if ledger_root is None or Path(ledger_root).resolve() == code_root:
        return code_path
    relative = code_path.relative_to(code_root).as_posix()
    if relative == "feedback_ledger/migration_allowlist.json":
        relative = f"{_LEDGER}/migration_allowlist.json"
    elif not any(relative == prefix or relative.startswith(prefix + "/")
                 for prefix in (_LEDGER, _HISTORY)):
        return code_path
    # Known relocated paths are validated only at the private destination.
    return resolve_within_repo(relative, ledger_root)
