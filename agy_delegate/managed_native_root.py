"""依頼元の native 表記 N（//wsl.localhost/<distro>/<WSL の絶対 path>）の形を検査し、WSL の path へ戻す。"""

import os
import re
from pathlib import Path

from .permission_rules import SAFE_PATH

NATIVE_HOST = "//wsl.localhost/"
DISTRO_NAME = re.compile(r"[A-Za-z0-9_.-]+")
NATIVE_ROOT = re.compile(r"//wsl\.localhost/[A-Za-z0-9_.-]+(?:/[^/]+)+")
DOT_ELEMENTS = frozenset({".", ".."})


def require_native_root(native: str) -> None:
    """字種 S の外・. か .. の要素・空の distro・path の無い N・別の接頭辞・相対の native を ValueError で断る。"""
    if not isinstance(native, str) or not NATIVE_ROOT.fullmatch(native) or not SAFE_PATH.fullmatch(native):
        raise ValueError("managed_native_root_invalid")
    if DOT_ELEMENTS.intersection(native[len(NATIVE_HOST):].split("/")):
        raise ValueError("managed_native_root_invalid")


def requester_path(native: str) -> Path | None:
    """現在の distro の N を WSL の絶対 path に戻す。distro が違う・使えない、または空・.・.. の要素なら None。"""
    distro = _current_distro()
    if distro is None or not native.startswith(f"{NATIVE_HOST}{distro}/"):
        return None
    elements = native[len(NATIVE_HOST) + len(distro) + 1:].split("/")
    if "" in elements or DOT_ELEMENTS.intersection(elements):
        return None
    return Path("/", *elements)


def _current_distro() -> str | None:
    """WSL_DISTRO_NAME の欠落・空・字種の外・. と .. は、N を束縛できない distro として None にする。"""
    name = os.environ.get("WSL_DISTRO_NAME", "")
    if DISTRO_NAME.fullmatch(name) and name not in DOT_ELEMENTS:
        return name
    return None
