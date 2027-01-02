"""現在の global の permissions の分類の結果（managed_classification が返す値）。"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GlobalPermissionsClassification:
    """reasons は管理形なら空。write_root は管理形のときの依頼元 P の WSL path。

    settings_sha256 は読めた bytes の SHA-256（JSON として解釈できなくても返す。読めなければ None）。
    """

    reasons: tuple[str, ...]
    write_root: Path | None
    settings_sha256: str | None
