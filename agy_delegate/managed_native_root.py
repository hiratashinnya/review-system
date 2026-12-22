"""依頼元の native 表記 N（//wsl.localhost/<distro>/<WSL の絶対 path>）の形を検査し、WSL の path へ戻す。

N の接頭辞と distro の字種は native_paths、字種 S は permission_rules の定義を使う。
"""

import re
from pathlib import Path

from .native_paths import DISTRO_NAME, NATIVE_HOST, current_distribution
from .permission_rules import SAFE_PATH

NATIVE_ROOT = re.compile(f"{re.escape(NATIVE_HOST)}{DISTRO_NAME.pattern}(?:/[^/]+)+")
DOT_ELEMENTS = frozenset({".", ".."})


def is_windows_stable_path(path: str) -> bool:
    """字種 S だけで、末尾が点か半角空白の要素（. と .. を含む）が無いか。

    Windows は path 要素の末尾の点と空白を落とすので、そのような要素は別の directory の名前として読まれうる。
    """
    return bool(SAFE_PATH.fullmatch(path)) and all(part == part.rstrip(". ") for part in path.split("/"))


def require_native_root(native: str) -> None:
    """Windows で別の path になりうる値・空の distro・path の無い N・別の接頭辞・相対の native を ValueError で断る。"""
    if not isinstance(native, str) or not NATIVE_ROOT.fullmatch(native) or not is_windows_stable_path(native):
        raise ValueError("managed_native_root_invalid")


def requester_path(native: str) -> Path | None:
    """現在の distro の N を WSL の絶対 path に戻す。distro が違う・使えない、または空・.・.. の要素なら None。"""
    distro = current_distribution()
    if distro is None or not is_windows_stable_path(distro):
        return None
    prefix = f"{NATIVE_HOST}{distro}/"
    elements = native[len(prefix):].split("/")
    if not native.startswith(prefix) or "" in elements or DOT_ELEMENTS.intersection(elements):
        return None
    return Path("/", *elements)
