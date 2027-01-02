"""directory と、その下の全 entry の mode と中身。directory や mode も含めて、何も変えていないことの比較に使う。試験の支援。"""

from pathlib import Path

from tests.agy_delegate.worktree_layouts import tree_snapshot


def directory_entries(*roots: Path) -> dict[Path, tuple[int, bytes | None]]:
    """entry ごとの (種別と mode, file の bytes。directory なら None)。"""
    found = {root / name: raw for root in roots for name, raw in {".": None, **tree_snapshot(root)}.items()}
    return {path: (path.lstat().st_mode, raw) for path, raw in found.items()}
