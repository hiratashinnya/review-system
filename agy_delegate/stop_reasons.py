"""run を止める理由の受け渡し。理由は固定の名前だけで、例外の文面（依頼や path を含みうる）を理由にしない。

検査は、理由の名前だけを引数に持つ ValueError で run を止める。
"""

import re
from collections.abc import Sequence

IO_ERROR = "execution_io_error"
REASON_NAME = re.compile(r"[a-z0-9_]+")


def stop_on(reasons: Sequence[str]) -> None:
    """理由が1つでもあれば、当たった理由を全部持つ ValueError。"""
    if reasons:
        raise ValueError(*reasons)


def reasons_of(error: Exception) -> list[str]:
    """run を止めた例外の理由。固定の名前を持たない例外（OS の失敗、decode の失敗など）は execution_io_error。"""
    names = error.args if type(error) is ValueError else ()
    if names and all(isinstance(name, str) and REASON_NAME.fullmatch(name) for name in names):
        return list(names)
    return [IO_ERROR]
