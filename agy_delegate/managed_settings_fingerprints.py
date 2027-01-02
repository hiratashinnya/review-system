"""baseline が記録・照合する設定の fingerprint（global の permissions 以外と、project・shared 層の bytes）。

path を受ける関数は読んでから計算する。中身を受ける関数は file を読まないので、呼出元が照合した中身そのものから計算できる。
"""

import hashlib
from pathlib import Path

from .managed_settings_document import read_settings_object
from .native_paths import digest_value
from .settings_file_read import read_settings_bytes


def global_other_sha256(global_path: Path) -> str:
    """読んだ global の document_other_sha256。JSON object として読めなければ ValueError。"""
    return document_other_sha256(read_settings_object(global_path))


def document_other_sha256(document: dict) -> str:
    """permissions を除き、厳密な false の useG1Credits を欠落と同じに扱った canonical JSON の SHA-256。

    認める正規化は #628 のこの1つだけ。permissions の形は問わない。
    対の無い surrogate と無限大になる数は canonical JSON にできないので ValueError。
    """
    return digest_value({name: value for name, value in document.items()
                         if name != "permissions" and not (name == "useG1Credits" and value is False)})


def layer_fingerprint(path: Path) -> dict:
    """読んだ層の layer_content_fingerprint。directory・symlink 等は ValueError。"""
    return layer_content_fingerprint(layer_content(path))


def layer_content(path: Path) -> bytes | None:
    """層の bytes。不在は None、directory・symlink 等は ValueError。"""
    try:
        return read_settings_bytes(path)
    except FileNotFoundError:
        return None
    except OSError:
        raise ValueError("settings_layer_unreadable") from None


def layer_content_fingerprint(content: bytes | None) -> dict:
    """層の有無と bytes の SHA-256（JSON として解釈しない）。"""
    if content is None:
        return {"exists": False, "sha256": None}
    return {"exists": True, "sha256": hashlib.sha256(content).hexdigest()}
