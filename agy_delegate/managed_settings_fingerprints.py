"""baseline が記録・照合する設定の fingerprint（global の permissions 以外と、project・shared 層の bytes）。"""

import hashlib
from pathlib import Path

from .managed_settings_document import read_settings_object
from .native_paths import digest_value
from .settings_file_read import read_settings_bytes


def global_other_sha256(global_path: Path) -> str:
    """permissions を除き、厳密な false の useG1Credits を欠落と同じに扱った canonical JSON の SHA-256。

    認める正規化は #628 のこの1つだけ。permissions の形は問わない。JSON object として読めなければ ValueError。
    """
    document = read_settings_object(global_path)
    document.pop("permissions", None)
    if document.get("useG1Credits") is False:
        del document["useG1Credits"]
    return digest_value(document)


def layer_fingerprint(path: Path) -> dict:
    """層の有無と bytes の SHA-256（JSON として解釈しない）。不在は exists false、directory・symlink 等は ValueError。"""
    try:
        raw = read_settings_bytes(path)
    except FileNotFoundError:
        return {"exists": False, "sha256": None}
    except OSError:
        raise ValueError("settings_layer_unreadable") from None
    return {"exists": True, "sha256": hashlib.sha256(raw).hexdigest()}
