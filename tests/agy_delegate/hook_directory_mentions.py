"""hook の置き場の file に名前が出る、実行面 E に無い W 直下の directory と file を挙げる（試験の支援。UT-TD-607-managed の J41）。

閉包の計算が読み取れない書き方の起動でも、E への追加を忘れれば失敗させる。書き方も注釈も解釈せず、名前が文字として出るかだけを見る。
"""

from pathlib import Path

from tests.agy_delegate.hook_entry_points import HOOK_DIRECTORIES, SETTINGS_FILES

COMPARED_BY_GATE = "担当が打ったコマンドの語と比べる許可の一覧と、拒否の文言・注釈。hook はこの CLI を起動しない"
WORD_IN_GATE = "拒否の文言・注釈・docstring の中の語（heredocs、audit subcommand、docs の下の文書の path）で、起動ではない"
GATES = (".claude/hooks/agent-command-gate.sh", ".codex/hooks/agent-command-gate.sh")
NOT_LAUNCHED = {  # (file, 名前) ごとの、起動ではない理由
    (".claude/settings.json", "advisory"): "書込を拒む path /.ai/advisory/ledger の一部で、W 直下の advisory ではない",
    **{(gate, name): COMPARED_BY_GATE for gate in GATES for name in ("asset_parity", "maintainability_lint", "time_fixture_lint")},
    **{(gate, name): WORD_IN_GATE for gate in GATES for name in ("audit", "docs")},
    (".claude/hooks/check-governance-drift.sh", "docs"): "注釈と警告の文言が、過去に誤って注入した規範の例として docs/ を挙げるだけ",
    (".claude/hooks/check-governance-drift.sh", "tests"): "docstring が、同じ計算をする試験の file を名指しするだけ",
    (".claude/hooks/subagent-karte-inject.sh", "tests"): "注釈が、判定を直接呼ぶ試験の file を名指しするだけ",
}


def unexplained_mentions(root: Path, denied: set[str], not_launched: dict[tuple[str, str], str]) -> list[str]:
    """denied（書込を拒む E と G）にも例外にも無い名前と、使われない例外を、直し方の文で返す。空なら合格。"""
    # .gitignore が名前を挙げるもの（tmp・__pycache__ など）は、手元に残る file で結果が変わらないように除く。
    ignored = {line.strip().strip("/") for line in (root / ".gitignore").read_text(encoding="utf-8").splitlines()}
    outside = [path.name.removesuffix(".py") for path in root.iterdir()  # .py は、-m や import に書く名前で探す。
               if path.name not in denied | ignored and path.suffix != ".md"]
    found = {(path.relative_to(root).as_posix(), name) for path in _hook_files(root, ignored)
             for name in outside if name in path.read_text(encoding="utf-8", errors="replace")}
    explained = {mention for mention, reason in not_launched.items() if reason.strip()}
    return [f"{file} に {name} の名前が出るが、{name} は実行面 E（agy_delegate/managed_surfaces.py の EXECUTION_SURFACE_PATHS）に無い。"
            f"package（直下に __init__.py を持つ directory）を起動するなら、起動を python3 -m {name} の形に書き、{name} を E に足す（UT-TD-607-managed の 9.）。"
            f"script の file を起動するなら、その file を hook の置き場（E にある .claude/hooks など）へ移す。"
            f"起動しないなら、理由を添えて {Path(__file__).name} の NOT_LAUNCHED に足す。" for file, name in sorted(found - explained)
            ] + [f"NOT_LAUNCHED の {mention} は使われていない（名前が出なくなったか、E に入った）。一覧から外す。"
                 for mention in sorted(not_launched.keys() - found)]


def _hook_files(root: Path, ignored: set[str]) -> list[Path]:
    """起動されない説明文の .md を除く。拡張子の無い file も読む。"""
    files = [path for directory in HOOK_DIRECTORIES for path in (root / directory).rglob("*")]
    return [root / relative for relative in SETTINGS_FILES] + [
        path for path in files if path.is_file() and path.suffix != ".md" and ignored.isdisjoint(path.relative_to(root).parts)]
