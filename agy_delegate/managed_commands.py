"""依頼元 W の中だけを読む PowerShell コマンド2種の許可規則（RE2 互換・全体一致）を N から作る。

規則の名前と並びは CP の「読み取り専用コマンドの許可」。文書の許可コマンド一覧は READ_ONLY_COMMAND_NAMES と一致させる。
"""

import re

from .managed_native_root import require_native_root
from .permission_rules import SAFE_NAME_CHARACTERS

READ_ONLY_COMMAND_NAMES = ("Get-ChildItem", "Select-String")
LISTING_SWITCHES = "(?: -Name)?(?: -Recurse)?(?: -File| -Directory)?(?: -Force)?"


def read_only_command_rules(native_root: str) -> tuple[str, str]:
    """(一覧の規則, 検索の規則)。値は単一引用符で囲んだ字種 S の文字列で、対象は N 自身か N 配下だけ。"""
    require_native_root(native_root)
    root = re.escape(native_root)
    directory, last = _path_element(), _path_element(wildcards="*?")
    listing_path = f"{root}(?:/{directory})*"
    search_path = f"{root}(?:(?:/{directory})*/{last})?"
    term = f"[{SAFE_NAME_CHARACTERS} ./]+"
    listing = f"^Get-ChildItem{LISTING_SWITCHES} -LiteralPath '{listing_path}'$"
    search = f"^Select-String -Pattern '{term}' -Path '{search_path}'(?: -SimpleMatch)?$"
    return listing, search


def _path_element(wildcards: str = "") -> str:
    """点と空白の他に1文字以上を持つ1要素。Windows は末尾の点と空白を落とすので、点と空白だけなら . や .. と同じく W の外を指しうる。"""
    name = f"{SAFE_NAME_CHARACTERS}{wildcards}"
    return f"[ .]*[{name}][{name} .]*"
