"""global の settings.json を、一意に解釈できる JSON object としてだけ読む（読めなければ ValueError）。"""

from pathlib import Path

from .settings_file_read import read_settings_bytes
from .strict_json import load_json


def settings_object(raw: bytes) -> dict:
    """UTF-8 でない・JSON でない・重複 key・最上位が object でない bytes は ValueError。"""
    document = load_json(raw.decode("utf-8"))
    if not isinstance(document, dict):
        raise ValueError("settings_global_not_object")
    return document


def read_settings_object(path: Path) -> dict:
    """不在・directory・symlink・読めない file も、解釈できない内容と同じく ValueError。"""
    try:
        raw = read_settings_bytes(path)
    except OSError:
        raise ValueError("settings_global_unreadable") from None
    return settings_object(raw)
