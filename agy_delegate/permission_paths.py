"""許可の対象にする directory の path の検査。"""

from pathlib import Path

from .permission_rules import SAFE_PATH


def checked_directory(path: Path) -> Path:
    """存在する非link directoryだけを受け、別名や親への展開を許さない。"""
    if not isinstance(path, Path) or not path.is_absolute() or not SAFE_PATH.fullmatch(str(path)):
        raise ValueError("permission_path_invalid")
    try:
        if path != path.resolve(strict=True) or not path.is_dir():
            raise ValueError("permission_path_invalid")
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise ValueError("permission_path_invalid")
    except (OSError, RuntimeError):
        raise ValueError("permission_path_invalid") from None
    return path
