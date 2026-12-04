"""Operational ledger selection shared by CLI and existing readers."""

from contextlib import ExitStack, contextmanager
import os
from pathlib import Path
import subprocess

from .paths_guard import FeedbackPathError
from .storage_context import external_root, use_external_storage

ROOT_ENV = "REVIEW_SYSTEM_FEEDBACK_ROOT"
REQUIRED_MARKER = ".ai/feedback-external-required"
PRIVATE_ORIGIN = "hiratashinnya/review-system-feedback"
_ALLOWED_URLS = {
    f"https://github.com/{PRIVATE_ORIGIN}",
    f"https://github.com/{PRIVATE_ORIGIN}.git",
    f"git@github.com:{PRIVATE_ORIGIN}.git",
    f"ssh://git@github.com/{PRIVATE_ORIGIN}.git",
}


class StorageConfigurationError(FeedbackPathError, ValueError):
    """Missing or invalid operational storage binding."""


def _require_private_origin(root):
    # Validate both effective fetch and push URL, including git URL rewrites.
    for option in ((), ("--push",)):
        try:
            result = subprocess.run(
                ["git", "remote", "get-url", *option, "--all", "origin"],
                cwd=root, capture_output=True, text=True, check=False,
            )
        except OSError as exc:
            raise StorageConfigurationError("cannot verify ledger origin") from exc
        urls = result.stdout.splitlines()
        if result.returncode or len(urls) != 1 or urls[0] not in _ALLOWED_URLS:
            raise StorageConfigurationError("ledger origin is not the approved repository")


def external_required(code_root):
    marker = Path(code_root) / REQUIRED_MARKER
    return marker.exists() or marker.is_symlink()


@contextmanager
def operational_storage(code_root, explicit=None):
    """Resolve configured storage; never fall back after a configuration error."""
    code = Path(code_root).resolve()
    configured = os.environ.get(ROOT_ENV)
    if configured is not None and not configured.strip():
        raise StorageConfigurationError(f"{ROOT_ENV} is empty")
    if explicit is not None and configured is not None and Path(explicit) != Path(configured):
        raise StorageConfigurationError("conflicting ledger-root configuration")
    selected = explicit if explicit is not None else configured
    required = external_required(code)
    bound = external_root()
    if bound is not None:
        if selected is not None and Path(selected) != bound:
            raise StorageConfigurationError("conflicting bound ledger root")
        if required or configured is not None:
            _require_private_origin(bound)
        yield bound
        return
    if selected is None and required:
        raise StorageConfigurationError(f"configure {ROOT_ENV} before accessing the ledger")
    with ExitStack() as stack:
        try:
            root = stack.enter_context(use_external_storage(code, selected))
            if required or configured is not None:
                _require_private_origin(root)
        except FeedbackPathError as exc:
            if isinstance(exc, StorageConfigurationError):
                raise
            raise StorageConfigurationError(str(exc)) from exc
        yield root
