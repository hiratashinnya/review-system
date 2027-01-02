"""相対 path の W を試す試験（05a・15b・29a）が cwd を一時的に変える支援。

contextlib.chdir は Python 3.11 で入ったので使わない。import 時に版で失敗すると、前提の確認
（environment_preconditions.py）より先に収集失敗になるため（UT-TD-607-managed の J36・6.）。
"""

import contextlib
import os
from pathlib import Path


@contextlib.contextmanager
def working_directory(path: Path):
    previous = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)
