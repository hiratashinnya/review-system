"""file を、同じ directory に新しく作った一時 file（0600）からの置換で書き換える。

置換は os.replace を module 属性として呼ぶ。置換が失敗しても元の file を保ち、一時 file を残さない。
"""

import contextlib
import os
import uuid
from pathlib import Path

CREATE_FLAGS = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW


def replace_with_new_file(target: Path, data: bytes, *, dir_fd: int | None = None) -> None:
    """dir_fd を渡すと、target をその directory の中の名前として扱う。"""
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    descriptor = os.open(temporary, CREATE_FLAGS, 0o600, dir_fd=dir_fd)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary, dir_fd=dir_fd)
