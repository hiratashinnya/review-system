"""passwd の home の .local/state/agy-delegate/managed/v1 を、記述子でリンクを辿らずに辿る。

検査は既存の cohort_paths と同じ（祖先 symlink・所有者・mode の拒否。直さない）で、cohort_paths._check_directory を
呼出しの時点で引く。置き場だけが cohorts/v1 と違う。HOME の自己申告は使わない。
"""

import os
import pwd
from contextlib import ExitStack, contextmanager
from pathlib import Path

from . import cohort_paths
from .image_source import held_directory

STATE_COMPONENTS = (".local", "state", "agy-delegate", "managed", "v1")
UNAVAILABLE = "managed_state_directory_unavailable"


def state_directory() -> Path:
    return _passwd_home().joinpath(*STATE_COMPONENTS)


@contextmanager
def held_state_directory(*, create: bool = False):
    """managed/v1 の記述子を渡す。create なら無い directory を 0700 で作る。辿れなければ ValueError。"""
    home = _passwd_home()
    if not home.is_absolute() or ".." in home.parts:
        raise ValueError("managed_home_invalid")
    home_parts = home.parts[1:]
    with ExitStack() as stack:
        descriptor = stack.enter_context(held_directory("/", UNAVAILABLE))
        cohort_paths._check_directory(os.fstat(descriptor), "ancestor")
        for position, component in enumerate((*home_parts, *STATE_COMPONENTS)):
            if create and position >= len(home_parts):
                _make_directory(component, descriptor)
            descriptor = stack.enter_context(held_directory(component, UNAVAILABLE, dir_fd=descriptor))
            cohort_paths._check_directory(os.fstat(descriptor), _policy(position, len(home_parts)))
        yield descriptor


def _passwd_home() -> Path:
    return Path(pwd.getpwuid(os.getuid()).pw_dir)


def _policy(position: int, home_length: int) -> str:
    """home の祖先は ancestor、home・.local・state は shared、agy-delegate・managed・v1 は private。"""
    if position < home_length - 1:
        return "ancestor"
    return "shared" if position < home_length + 2 else "private"


def _make_directory(name: str, parent_fd: int) -> None:
    try:
        os.mkdir(name, mode=0o700, dir_fd=parent_fd)
        os.fsync(parent_fd)
    except FileExistsError:
        pass
    except OSError:
        raise ValueError(UNAVAILABLE) from None
