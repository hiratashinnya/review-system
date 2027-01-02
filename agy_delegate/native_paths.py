"""WSL入力pathをnative起動の明示入力表現へ射影する。OS cwd観測とは区別。"""

import hashlib
import json
import os
import re
from pathlib import Path

NATIVE_HOST = "//wsl.localhost/"
DISTRO_NAME = re.compile(r"[A-Za-z0-9_.-]+")


def digest_value(value: object) -> str:
    """複合値を曖昧な文字列連結でなくcanonical JSONへ固定する。"""
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                     allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def text_sha256(value: str) -> str:
    """UTF-8文字列そのもののfingerprint。"""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def current_distribution() -> str | None:
    """WSL_DISTRO_NAME の値。欠落・空・字種の外なら、native 表記を作れないので None。"""
    distribution = os.environ.get("WSL_DISTRO_NAME", "")
    return distribution if DISTRO_NAME.fullmatch(distribution) else None


def native_workspace_path(path: Path) -> str:
    """渡された path の native 表記だけを作る。起動したプロセスの中で相対 path がどう解決されるかは確かめない。"""
    distribution = current_distribution()
    if distribution is None or not path.is_absolute():
        raise ValueError("cohort_native_projection_unsupported")
    canonical = path.resolve(strict=True)
    if "\\" in str(canonical):
        raise ValueError("cohort_native_projection_unsupported")
    return NATIVE_HOST + distribution + canonical.as_posix()


def native_executable_path(canonical: Path) -> str:
    """既に検査したcanonical exe入力をWin32表現へ射影する。存在認定ではない。"""
    if not canonical.is_absolute() or ".." in canonical.parts:
        raise ValueError("cohort_native_projection_unsupported")
    parts = canonical.parts
    if len(parts) > 3 and parts[1] == "mnt" and re.fullmatch(r"[A-Za-z]", parts[2]):
        return parts[2].upper() + ":\\" + "\\".join(parts[3:])
    return native_workspace_path(canonical)
