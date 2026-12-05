"""Verify external ledger inputs against their own accepted Git snapshot."""

from pathlib import Path
import subprocess

from feedback_ledger.paths_guard import FeedbackPathError, resolve_within_repo

_DIRECTORIES = tuple(f".ai/feedback/{name}" for name in ("ledger", "queue", "triage"))
_ALLOWLIST = ".ai/feedback/migration_allowlist.json"


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                          check=True).stdout


def _head(root):
    head = _git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()
    approved = _git(root, "rev-parse", "--verify", "refs/remotes/origin/main^{commit}").strip()
    if head != approved:
        raise ValueError("external ledger HEAD differs from origin/main")
    return head.decode("ascii")


def _is_document(relative):
    path = Path(relative)
    return path.parent.as_posix() in _DIRECTORIES and path.suffix == ".toml"


def _committed_inputs(root, oid):
    inputs = set()
    tree = _git(root, "ls-tree", "-r", "-z", oid, "--", *_DIRECTORIES, _ALLOWLIST)
    for item in filter(None, tree.split(b"\0")):
        header, raw_path = item.split(b"\t", 1)
        relative = raw_path.decode("utf-8")
        if not (_is_document(relative) or relative == _ALLOWLIST):
            continue
        mode, kind, _ = header.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError("external ledger input is not a regular committed file")
        inputs.add(relative)
    return inputs


def verify_ledger_snapshot(root, expected=None):
    """Return pinned OID and document paths; reject dirty, missing or extra inputs."""
    try:
        oid = _head(root)
        if expected is not None and oid != expected:
            raise ValueError("external ledger HEAD changed during validation")
        inputs = _committed_inputs(root, oid)
        actual = {p.relative_to(root).as_posix() for directory in _DIRECTORIES
                  for p in resolve_within_repo(directory, root).glob("*.toml")}
        config = root / _ALLOWLIST
        if config.exists() or config.is_symlink():
            actual.add(_ALLOWLIST)
        if actual != inputs:
            raise ValueError("external ledger input paths differ from committed snapshot")
        for relative in sorted(inputs):
            path = resolve_within_repo(relative, root)
            if not path.is_file() or path.read_bytes() != _git(root, "show", f"{oid}:{relative}"):
                raise ValueError("external ledger input has uncommitted changes")
        if _head(root) != oid:
            raise ValueError("external ledger HEAD changed during validation")
        return oid, {root / path for path in inputs if _is_document(path)}
    except (FeedbackPathError, subprocess.SubprocessError, UnicodeError) as exc:
        raise ValueError("external ledger snapshot cannot be verified") from exc
