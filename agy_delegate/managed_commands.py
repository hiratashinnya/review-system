"""依頼元 W の中だけを読む PowerShell コマンド2種の許可規則（RE2 互換・全体一致）を N から作る。

規則の名前と並びは CP の「読み取り専用コマンドの許可」。文書の許可コマンド一覧は READ_ONLY_COMMAND_NAMES と一致させる。
"""

import re

from .managed_native_root import require_native_root

READ_ONLY_COMMAND_NAMES = ("Get-ChildItem", "Select-String")
# 字種 S（permission_rules.SAFE_PATH）から / と . を除いた文字 class の本体。RE2 は \u を解さないので文字そのものを置く。
ELEMENT_CHARACTERS = "A-Za-z0-9 _:\\-぀-ゟ゠-ヿ㐀-䶿一-鿿"
LISTING_SWITCHES = "(?: -Name)?(?: -Recurse)?(?: -File| -Directory)?(?: -Force)?"


def read_only_command_rules(native_root: str) -> tuple[str, str]:
    """(一覧の規則, 検索の規則)。値は単一引用符で囲んだ字種 S の文字列で、対象は N 自身か N 配下だけ。"""
    require_native_root(native_root)
    root = re.escape(native_root)
    directory, last = _path_element(), _path_element(wildcards="*?")
    listing_path = f"{root}(?:/{directory})*"
    search_path = f"{root}(?:(?:/{directory})*/{last})?"
    term = f"[{ELEMENT_CHARACTERS}./]+"
    listing = f"^Get-ChildItem{LISTING_SWITCHES} -LiteralPath '{listing_path}'$"
    search = f"^Select-String -Pattern '{term}' -Path '{search_path}'(?: -SimpleMatch)?$"
    return listing, search


def _path_element(wildcards: str = "") -> str:
    """. と .. を除く1要素（. で始まるなら . 以外が続くか、.. の後に1文字以上が続く）。"""
    first = f"[{ELEMENT_CHARACTERS}{wildcards}]"
    rest = f"[{ELEMENT_CHARACTERS}.{wildcards}]"
    return f"(?:{first}{rest}*|\\.{first}{rest}*|\\.\\.{rest}+)"
