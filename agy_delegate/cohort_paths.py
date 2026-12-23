"""passwd home から固定の private directory（cohort と managed の置き場）を記述子で辿る。"""

import hashlib
import os
import pwd
import stat
from contextlib import ExitStack, contextmanager
from pathlib import Path

from .image_source import held_directory

PRIVATE_STATE_PARENTS = (".local", "state", "agy-delegate")
COHORT_LEAF = ("cohorts", "v1")


def workspace_id(workspace: Path) -> str:
    """WSL canonical absolute workspace を index 名用 hash へ変換する。"""
    try:
        if not workspace.is_absolute() or workspace != workspace.resolve(strict=True):
            raise ValueError("cohort_workspace_invalid")
        if not workspace.is_dir():
            raise ValueError("cohort_workspace_invalid")
    except OSError:
        raise ValueError("cohort_workspace_invalid") from None
    return hashlib.sha256(str(workspace).encode("utf-8")).hexdigest()


def passwd_home() -> Path:
    """HOME の自己申告を使わず、実 UID の passwd の home を返す。entry を引けなければ ValueError。"""
    try:
        return Path(pwd.getpwuid(os.getuid()).pw_dir)
    except KeyError:
        raise ValueError("passwd_home_unavailable") from None


def held_cohort_directory(*, create: bool = False):
    """cohorts/v1 の記述子を渡す context manager。"""
    return held_private_state_directory(COHORT_LEAF, create=create, home_invalid="cohort_home_invalid",
                                        unavailable="cohort_directory_unavailable")


@contextmanager
def held_private_state_directory(leaf: tuple[str, str], *, create: bool, home_invalid: str, unavailable: str):
    """home の .local/state/agy-delegate/<leaf> の記述子を渡す。create なら無い directory を 0700 で作る。

    ancestor symlink、異なる owner、不適切な mode を修正せず ValueError で拒否する。mkdir の失敗は OSError のまま返す。
    """
    home = passwd_home()
    if not home.is_absolute() or ".." in home.parts:
        raise ValueError(home_invalid)
    home_parts = home.parts[1:]
    with ExitStack() as stack:
        descriptor = stack.enter_context(held_directory("/", unavailable))
        _check_directory(os.fstat(descriptor), "ancestor")
        for position, component in enumerate((*home_parts, *PRIVATE_STATE_PARENTS, *leaf)):
            policy = ("ancestor" if position < len(home_parts) - 1 else
                      "shared" if position < len(home_parts) + 2 else "private")
            if create and position >= len(home_parts):
                try:
                    os.mkdir(component, mode=0o700, dir_fd=descriptor)
                    os.fsync(descriptor)
                except FileExistsError:
                    pass
            descriptor = stack.enter_context(held_directory(component, unavailable, dir_fd=descriptor))
            _check_directory(os.fstat(descriptor), policy)
        yield descriptor


def _check_directory(info, policy: str) -> None:
    owner = 0 if policy == "ancestor" else os.getuid()
    mode = stat.S_IMODE(info.st_mode)
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != owner:
        raise ValueError("cohort_directory_owner_invalid")
    if mode & 0o022 or (policy == "private" and mode != 0o700):
        raise ValueError("cohort_directory_mode_invalid")
