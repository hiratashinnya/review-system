"""本体の作業ツリーと linked worktree の配置を、git の file の形どおりに作る（試験の支援）。

合成の配置は git を起動せずに作る。実 git の配置は git がある環境だけで作る（無ければ skip）。
"""

import os
import shutil
import subprocess
import unittest
from pathlib import Path

from tests.agy_delegate.outside_s_cases import outside_s_characters

WORKTREE_PATH_POSITIONS = ("ancestor", "middle", "root")
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def make_main(location: Path) -> Path:
    """W/.git が directory の本体の作業ツリー。"""
    (location / ".git" / "worktrees").mkdir(parents=True)
    (location / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return location


def add_linked(main: Path, location: Path, name: str) -> Path:
    """main の登録済み worktree（.git/worktrees/<name>/gitdir）と、その root の .git file。"""
    location.mkdir(parents=True, exist_ok=True)
    admin = main / ".git" / "worktrees" / name
    admin.mkdir(parents=True)
    (admin / "gitdir").write_text(f"{location / '.git'}\n", encoding="utf-8")
    (admin / "commondir").write_text("../..\n", encoding="utf-8")
    (admin / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (location / ".git").write_text(f"gitdir: {admin}\n", encoding="utf-8")
    return location


def linked_worktrees_outside_s(main: Path, parent: Path, position: str):
    """ほかの条件を満たす linked worktree の、指定した path 要素で字種 S を外す。"""
    element = WORKTREE_PATH_POSITIONS.index(position)
    for index, char in enumerate(outside_s_characters()):
        parts = ["outer", "inner", "worktree"]
        parts[element] = f"a{char}b"
        location = parent.joinpath(f"outside-{position}", *parts)
        yield char, add_linked(main, location, f"outside-{position}-{index}")


def real_git_layout(base: Path) -> tuple[Path, Path]:
    """実 git で本体と、その外側の linked worktree を作る。git が無ければ skip。"""
    if shutil.which("git") is None:
        raise unittest.SkipTest("git が無い環境")
    main, linked = base / "real-main", base / "real-linked"
    for argv in (["git", "init", "-q", "-b", "main", str(main)],
                 ["git", "-C", str(main), "commit", "-q", "--allow-empty", "-m", "init"]):
        subprocess.run(argv, check=True, env={**os.environ, **GIT_ENV}, capture_output=True)
    return main, real_git_worktree(main, linked, "side")


def real_git_worktree(main: Path, location: Path, branch: str) -> Path:
    """実 git の本体 main に、location を root とする linked worktree を足す（本体の directory の下でもよい）。"""
    argv = ["git", "-C", str(main), "worktree", "add", "-q", str(location), "-b", branch]
    subprocess.run(argv, check=True, env={**os.environ, **GIT_ENV}, capture_output=True)
    return location


def tree_snapshot(root: Path) -> dict[str, bytes | None]:
    """root の下の全 entry（directory は None、file は bytes）。副作用の無いことの比較に使う。"""
    snapshot = {}
    for current, directories, files in os.walk(root):
        for name in directories:
            snapshot[os.path.relpath(os.path.join(current, name), root)] = None
        for name in files:
            path = os.path.join(current, name)
            snapshot[os.path.relpath(path, root)] = Path(path).read_bytes()
    return snapshot
