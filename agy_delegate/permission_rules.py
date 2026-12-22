"""限定許可profileを、検査済みworkspace表現から一意に構築する。"""

import re

# ひらがな・カタカナ・CJK 拡張 A・CJK 統合漢字（両端を含む）。
JAPANESE_RANGES = ((0x3040, 0x309F), (0x30A0, 0x30FF), (0x3400, 0x4DBF), (0x4E00, 0x9FFF))
# 字種 S から /・.・半角空白を除いた文字 class の本体。RE2 の規則にも置くので、escape でなく文字そのものを並べる。
SAFE_NAME_CHARACTERS = "A-Za-z0-9_:\\-" + "".join(f"{chr(first)}-{chr(last)}" for first, last in JAPANESE_RANGES)
SAFE_PATH = re.compile(f"[{SAFE_NAME_CHARACTERS} /.]+\\Z")


def expected_path_rules(path: str) -> dict[str, list[str]]:
    """正規化は呼出元の境界で行い、ここではshell quoting可能な字種だけ許可。"""
    if not isinstance(path, str) or not SAFE_PATH.fullmatch(path):
        raise ValueError("unsafe_workspace_path")
    command = "Get-ChildItem -Name '" + path + "'"
    pattern = "^" + re.escape(command) + "$(?![\\s\\S])"
    return {"allow": [f"read_file({path})", f"write_file({path})", f"command(regex:{pattern})"],
            "ask": [], "deny": [f"write_file({path}/doc-system-v2/nodes)"]}
