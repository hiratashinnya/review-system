"""file を新しく作って（0600）書く。書き換えるときは、同じ directory に新しく作った一時 file からの置換で行う。

置換は os.replace を module 属性として呼ぶ。失敗しても元の file を保ち、作った file を残さない。
"""

import contextlib
import os
import uuid
from pathlib import Path

CREATE_FLAGS = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW


def create_new_file(target: Path, data: bytes, *, dir_fd: int | None = None) -> None:
    """既に在れば、変えずに FileExistsError。書込の途中で失敗したら、作った file を消す。

    dir_fd を渡すと、target をその directory の中の名前として扱う。
    """
    descriptor = os.open(target, CREATE_FLAGS, 0o600, dir_fd=dir_fd)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    except BaseException:
        _remove(target, dir_fd)
        raise


def replace_with_new_file(target: Path, data: bytes, *, dir_fd: int | None = None) -> None:
    """dir_fd の扱いは create_new_file と同じ。"""
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    create_new_file(temporary, data, dir_fd=dir_fd)
    try:
        os.replace(temporary, target, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
    finally:
        _remove(temporary, dir_fd)


def _remove(created: Path, dir_fd: int | None) -> None:
    with contextlib.suppress(FileNotFoundError):
        os.unlink(created, dir_fd=dir_fd)
