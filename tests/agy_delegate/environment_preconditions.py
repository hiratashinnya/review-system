"""試験が置く実行環境の前提を確かめる（試験の支援。前提と確かめ方は UT-TD-607-managed の 6.）。

前提を満たさない環境では、正しい実装でも肯定の試験が失敗する。実装の欠陥と取り違えないよう、
理由を示して失敗させる（skip にすると CI で黙って通るため。J36）。
"""

import sys
import tempfile
from pathlib import Path

from agy_delegate.permission_rules import SAFE_PATH

UNMET = "environment_precondition_unmet"
MINIMUM_PYTHON = (3, 11)


def checked_temporary_directory(case) -> Path:
    """一時 directory を作り、resolve 後の path を返す（依頼元 W をこの下に作る試験の共通の前提）。

    W の祖先も字種 S で検査されるので（05b・15b・29a）、一時 directory の path は S の文字だけからなる必要がある。
    """
    problems = interpreter_problems()
    temporary = tempfile.TemporaryDirectory()
    case.addCleanup(temporary.cleanup)
    base = Path(temporary.name).resolve()
    if not SAFE_PATH.fullmatch(str(base)):
        problems.append(f"一時 directory の path {str(base)!r} が字種 S の外の文字を含む。"
                        "TMPDIR を字種 S の文字（英数字・半角空白・/・_・.・:・-・かな・漢字）だけからなる directory にして実行し直す")
    if problems:
        raise AssertionError(f"{UNMET}: " + " / ".join(problems))
    return base


def interpreter_problems() -> list[str]:
    """Python の版と file 名の符号化の前提（字種 S の外の非 ASCII 文字を名に持つ directory を作るため）。"""
    problems = []
    if sys.version_info < MINIMUM_PYTHON:
        problems.append("Python 3.11 以上で実行する（unittest.TestCase.enterContext を使う）")
    if sys.getfilesystemencoding().lower().replace("-", "") != "utf8":
        problems.append("file 名の符号化が UTF-8 でない。UTF-8 の locale（例: LANG=C.UTF-8）で実行し直す")
    return problems
