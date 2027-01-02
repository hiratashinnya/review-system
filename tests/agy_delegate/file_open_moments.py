"""別のプログラムの変更を、決めた file が開かれる直前に差し込む（試験の支援）。

差し込む時点は、その file を開く操作の順で決める。production の関数の名前、読む回数、開き方（os.open・open・Path）に依らない。
audit hook は外せないので、プロセスに1つだけ足す。opens_of の区間の外では何もしない。
"""

import contextlib
import functools
import os
import sys
from pathlib import Path

_listeners: list = []


def _listen(event: str, arguments: tuple) -> None:
    if event == "open" and _listeners:
        _listeners[-1](arguments[0])


@functools.cache
def _install() -> None:
    sys.addaudithook(_listen)


@contextlib.contextmanager
def opens_of(target: Path, moment: int = 0, change=None):
    """target が開かれるたびに要素の増える list を渡す。moment 回目に開かれる直前に、change を1回だけ行う（0 なら行わない）。"""
    opens = []

    def opened(path) -> None:
        if isinstance(path, (str, bytes, os.PathLike)) and os.path.basename(os.fsdecode(path)) == target.name:
            opens.append(path)
            if len(opens) == moment:
                change()
    _install()
    _listeners.append(opened)
    try:
        yield opens
    finally:
        _listeners.remove(opened)
