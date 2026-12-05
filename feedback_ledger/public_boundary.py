"""Prevent newly published feedback data in the managed public push path."""

import subprocess
import sys
from pathlib import Path, PurePosixPath

from .paths_guard import REQUIRED_MARKER, external_required

_PUBLIC_ORIGIN = {
    "https://github.com/hiratashinnya/review-system",
    "https://github.com/hiratashinnya/review-system.git",
    "git@github.com:hiratashinnya/review-system.git",
    "ssh://git@github.com/hiratashinnya/review-system.git",
}
_PREFIXES = (
    ".ai/feedback/ledger/", ".ai/feedback/queue/", ".ai/feedback/triage/",
    "audit/2026-09-21-pipeline-redesign/", "tmp/_feedback/",
)
_FILES = {
    ".ai/feedback/render.json", ".ai/feedback/migration_allowlist.json",
    "feedback_ledger/migration_allowlist.json",
}


class PublicBoundaryError(RuntimeError):
    """Cannot verify that the outgoing history is free of new ledger data."""


def protected_path(path):
    name = PurePosixPath(path).name
    return (path in _FILES or path.startswith(_PREFIXES)
            or (name.startswith(("FBK-", "FBP-", "TRG-")) and name.endswith(".toml")))


def _git(root, *args):
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)
    except OSError as exc:
        raise PublicBoundaryError("cannot execute Git boundary check") from exc
    if result.returncode:
        raise PublicBoundaryError("cannot verify Git boundary")
    return result.stdout


def check_public_tree(root):
    paths = _git(root, "ls-tree", "-r", "--name-only", "-z", "HEAD")
    names = [item.decode("utf-8") for item in paths.split(b"\0") if item]
    if REQUIRED_MARKER in names and any(protected_path(name) for name in names):
        raise PublicBoundaryError("cutover tree still contains feedback data")


def check_outgoing(root, base):
    check_public_tree(root)
    oid = _git(root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").decode().strip()
    paths = _git(root, "log", "--format=", "--name-only", "-z",
                 "--diff-merges=first-parent", "--no-renames",
                 "--diff-filter=ACMRTUXB", f"{oid}..HEAD", "--")
    if any(protected_path(item.decode("utf-8")) for item in paths.split(b"\0") if item):
        raise PublicBoundaryError("outgoing commits contain new or modified feedback data")


def guard_managed_push(cwd):
    root = Path(_git(cwd, "rev-parse", "--show-toplevel").decode().strip())
    urls = _git(root, "remote", "get-url", "--push", "--all", "origin").decode().splitlines()
    public = any(url in _PUBLIC_ORIGIN for url in urls)
    if external_required(root) and (not public or len(urls) != 1):
        raise PublicBoundaryError("code checkout push destination cannot be verified")
    if public:
        if len(urls) != 1:
            raise PublicBoundaryError("multiple public push destinations")
        check_outgoing(root, "refs/remotes/origin/main")


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python3 -m feedback_ledger.public_boundary <base>", file=sys.stderr)
        return 2
    try:
        check_outgoing(Path.cwd(), args[0])
    except (PublicBoundaryError, UnicodeError) as exc:
        print(f"feedback public boundary: {exc}", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
