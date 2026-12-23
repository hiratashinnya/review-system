"""マシン全体で1つの run lock。取得は1回だけ試み、取れなければ待たない（I5）。

置き場は passwd の home の .local/state/agy-delegate/managed/v1/run.lock。file は lock を掛ける対象としてだけ使い、
何も書かず、消さない。保持したプロセスが異常終了したときは OS が解放する。
"""

import fcntl
import os
from collections.abc import Iterator
from contextlib import contextmanager

from .image_source import FILE_FLAGS
from .managed_state_directory import held_state_directory

LOCK_NAME = "run.lock"
OPEN_FLAGS = FILE_FLAGS | os.O_CREAT
BUSY = "agy_run_lock_busy"
UNAVAILABLE = "agy_run_lock_unavailable"


@contextmanager
def held_run_lock() -> Iterator[None]:
    """run lock を持つ区間。本体の例外はそのまま外へ通し、どの終わり方でも解放する。

    取れなければ本体に入らず ValueError。別の run が保持中なら BUSY、置き場や file を使えないなら UNAVAILABLE。
    """
    descriptor = _opened_lock_file()
    try:
        _lock_without_waiting(descriptor)
        yield
    finally:
        os.close(descriptor)


def _opened_lock_file() -> int:
    try:
        with held_state_directory(create=True) as directory:
            return os.open(LOCK_NAME, OPEN_FLAGS, 0o600, dir_fd=directory)
    except (OSError, ValueError):
        raise ValueError(UNAVAILABLE) from None


def _lock_without_waiting(descriptor: int) -> None:
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise ValueError(BUSY) from None
    except OSError:
        raise ValueError(UNAVAILABLE) from None
