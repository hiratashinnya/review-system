"""Enumerate tracked files and resolve repository-relative regular files."""
import subprocess
from pathlib import Path, PurePosixPath


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def verify_root(root: Path) -> None:
    top = _git(root, "rev-parse", "--show-toplevel").decode("utf-8").rstrip("\r\n")
    if Path(top).resolve() != root:
        raise ValueError("root must be the Git worktree root")


def tracked_paths(root: Path) -> list[str]:
    entries = _git(root, "ls-files", "--cached", "--stage", "-z").decode("utf-8")
    paths = []
    for entry in entries.split("\0"):
        if not entry:
            continue
        metadata, path = entry.split("\t", 1)
        mode, _, stage = metadata.split()
        if mode not in {"100644", "100755"} or stage != "0":
            raise ValueError(f"unsupported Git index entry: {path}")
        paths.append(path)
    if len(set(paths)) != len(paths):
        raise ValueError("duplicate Git index paths")
    return sorted(paths)


def source_path(root: Path, relative: str) -> Path:
    path = PurePosixPath(relative)
    if (not path.parts or path.is_absolute() or ".." in path.parts or ".git" in path.parts
            or path.as_posix() != relative or "\\" in relative):
        raise ValueError(f"invalid repository-relative path: {relative!r}")
    candidate = root.joinpath(*path.parts)
    if candidate.resolve(strict=True) != candidate or not candidate.is_file():
        raise ValueError(f"not a regular in-repository file: {relative}")
    return candidate
