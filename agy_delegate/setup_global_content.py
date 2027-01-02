"""global を1回だけ読み、setup apply が照合と記録に使う値を、すべてその同じ bytes から求める。"""

import hashlib
from pathlib import Path
from typing import NamedTuple

from .managed_settings_document import settings_object
from .managed_settings_fingerprints import document_other_sha256
from .settings_file_read import read_settings_bytes


class GlobalContent(NamedTuple):
    """求められなかった値は None。"""

    settings_sha256: str | None = None
    other_sha256: str | None = None
    credits_disabled: bool | None = None


def read_global_content(path: Path) -> GlobalContent:
    """読めなければ全部 None。JSON object でなければ settings_sha256 だけ。

    JSON object でも baseline の指紋を作れない中身（対の無い surrogate、1e999 など）では、other_sha256 が None になる。
    """
    try:
        raw = read_settings_bytes(path)
    except (OSError, ValueError):
        return GlobalContent()
    settings_sha256 = hashlib.sha256(raw).hexdigest()
    try:
        document = settings_object(raw)
    except ValueError:
        return GlobalContent(settings_sha256)
    try:
        other_sha256 = document_other_sha256(document)
    except (RecursionError, ValueError):
        other_sha256 = None
    return GlobalContent(settings_sha256, other_sha256, document.get("useG1Credits", False) is False)
