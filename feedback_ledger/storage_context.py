"""Bind a separate ledger checkout for the duration of a CLI operation."""

from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
import subprocess

from .paths_guard import FeedbackPathError
from .paths_layout import subdir

_ASSET_ROOT: ContextVar[Path | None] = ContextVar("feedback_asset_root", default=None)
_LEDGER_ROOT: ContextVar[Path | None] = ContextVar("feedback_ledger_root", default=None)


def asset_root(default):
    return _ASSET_ROOT.get() or default


def external_root():
    return _LEDGER_ROOT.get()


def _git_path(root, option):
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", option], cwd=root,
            capture_output=True, text=True, check=False,
        )
    except OSError as exc:
        raise FeedbackPathError("cannot verify ledger Git checkout") from exc
    if result.returncode or not result.stdout.strip():
        raise FeedbackPathError("cannot verify Git checkout")
    return Path(result.stdout.strip()).resolve()


def _validate_checkout(code_root, given):
    code = Path(code_root).resolve()
    supplied = Path(given).expanduser()
    if not supplied.is_absolute() or supplied.resolve() != supplied:
        raise FeedbackPathError("ledger-root must be an absolute, non-symlink path")
    root = supplied
    if root.is_relative_to(code) or code.is_relative_to(root):
        raise FeedbackPathError("ledger-root and code root must be disjoint")
    if not root.is_dir():
        raise FeedbackPathError("ledger-root does not exist")
    if _git_path(root, "--show-toplevel") != root:
        raise FeedbackPathError("ledger-root must be a separate Git checkout root")
    if _git_path(root, "--git-common-dir") == _git_path(code, "--git-common-dir"):
        raise FeedbackPathError("ledger-root cannot share the code Git repository")
    for name in ("ledger", "queue", "triage"):
        subdir(root, name)
    return root


@contextmanager
def use_external_storage(code_root, given):
    if given is None:
        yield code_root
        return
    root = _validate_checkout(code_root, given)
    asset_token = _ASSET_ROOT.set(Path(code_root).resolve())
    ledger_token = _LEDGER_ROOT.set(root)
    try:
        yield root
    finally:
        _LEDGER_ROOT.reset(ledger_token)
        _ASSET_ROOT.reset(asset_token)
