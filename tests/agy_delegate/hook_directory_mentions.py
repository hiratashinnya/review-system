"""hook の置き場の file に名前が出る、実行面 E に無い W 直下の Python の directory を挙げる（試験の支援。UT-TD-607-managed の J41）。

閉包の計算が読み取れない書き方の起動でも、E への追加を忘れれば失敗させる。書き方も注釈も解釈せず、名前が文字として出るかだけを見る。
"""

from pathlib import Path

from tests.agy_delegate.hook_entry_points import HOOK_DIRECTORIES, SETTINGS_FILES

COMPARED_BY_GATE = "担当が打ったコマンドの語と比べる許可の一覧と、拒否の文言・注釈。hook はこの CLI を起動しない"
NOT_LAUNCHED = {  # (file, directory の名前) ごとの、起動ではない理由
    (".claude/settings.json", "advisory"): "書込を拒む path /.ai/advisory/ledger の一部で、W 直下の advisory ではない",
    (".claude/hooks/agent-command-gate.sh", "asset_parity"): COMPARED_BY_GATE,
    (".claude/hooks/agent-command-gate.sh", "maintainability_lint"): COMPARED_BY_GATE,
    (".claude/hooks/agent-command-gate.sh", "time_fixture_lint"): COMPARED_BY_GATE,
    (".codex/hooks/agent-command-gate.sh", "asset_parity"): COMPARED_BY_GATE,
    (".codex/hooks/agent-command-gate.sh", "maintainability_lint"): COMPARED_BY_GATE,
    (".codex/hooks/agent-command-gate.sh", "time_fixture_lint"): COMPARED_BY_GATE,
    (".claude/hooks/check-governance-drift.sh", "tests"): "docstring が、同じ計算をする試験の file を名指しするだけ",
    (".claude/hooks/subagent-karte-inject.sh", "tests"): "注釈が、判定を直接呼ぶ試験の file を名指しするだけ",
}


def unexplained_mentions(root: Path, denied: set[str], not_launched: dict[tuple[str, str], str]) -> list[str]:
    """denied（書込を拒む E と G）にも例外にも無い名前と、使われなくなった例外を、直し方の文で返す。空なら合格。"""
    # .gitignore が名前を挙げる directory（tmp・__pycache__ など）は、手元に残る file で結果が変わらないように除く。
    ignored = {line.strip().strip("/") for line in (root / ".gitignore").read_text(encoding="utf-8").splitlines()}
    outside = [path.name for path in root.iterdir()
               if path.is_dir() and path.name not in denied | ignored and any(path.rglob("*.py"))]
    found = {(path.relative_to(root).as_posix(), name) for path in _hook_files(root, ignored)
             for name in outside if name in path.read_text(encoding="utf-8", errors="replace")}
    explained = {mention for mention, reason in not_launched.items() if reason.strip()}
    return [f"{file} に {name} の名前が出るが、{name} は実行面 E（agy_delegate/managed_surfaces.py の EXECUTION_SURFACE_PATHS）に無い。"
            f'hook が起動するなら、起動を python3 -m <package> か bash "<path>" の形に書き、{name} を E に足す（UT-TD-607-managed の 9.）。'
            f"起動しないなら、理由を添えて {Path(__file__).name} の NOT_LAUNCHED に足す。" for file, name in sorted(found - explained)
            ] + [f"NOT_LAUNCHED の {mention} は使われていない（名前が出なくなったか、E に入った）。一覧から外す。"
                 for mention in sorted(explained - found)]


def _hook_files(root: Path, ignored: set[str]) -> list[Path]:
    """起動されない説明文の .md を除く。拡張子の無い file も読む。"""
    files = [path for directory in HOOK_DIRECTORIES for path in (root / directory).rglob("*")]
    return [root / relative for relative in SETTINGS_FILES] + [
        path for path in files if path.is_file() and path.suffix != ".md" and ignored.isdisjoint(path.relative_to(root).parts)]
