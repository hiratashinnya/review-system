"""git を起動せずに、git の管理 file から linked worktree の管理 directory と登録済み worktree の root を読む。

管理 file の相対 path は、git と同じくその file の置き場から解決する。読めない管理 file の OSError は呼出し元
（managed_workspace）が path を含めない理由へ変える。
"""

from pathlib import Path

LINK_PREFIX = b"gitdir: "
UNREADABLE = "worktree_metadata_unreadable"


def is_main_worktree(directory: Path) -> bool:
    """directory/.git が symlink でない directory（本体の作業ツリーの root）か。"""
    marker = directory / ".git"
    return marker.is_dir() and not marker.is_symlink()


def linked_admin_directory(directory: Path) -> Path | None:
    """directory/.git が「gitdir: 」で始まる通常 file なら、その指す管理 directory。そうでなければ None。"""
    marker = directory / ".git"
    if marker.is_symlink() or not marker.is_file():
        return None
    content = marker.read_bytes()
    if not content.startswith(LINK_PREFIX):
        return None
    return (directory / _decoded_line(content[len(LINK_PREFIX):])).resolve()


def common_git_directory(directory: Path) -> Path | None:
    """directory が属する repository の共通 .git（最も近い linked root の commondir か、本体の .git）。無ければ None。"""
    for candidate in (directory, *directory.parents):
        admin = linked_admin_directory(candidate)
        if admin is not None:
            common = (admin / _decoded_line((admin / "commondir").read_bytes())).resolve()
            if not common.is_dir():
                raise ValueError(UNREADABLE)
            return common
        if is_main_worktree(candidate):
            return candidate / ".git"
    return None


def registered_administrations(common: Path) -> list[Path]:
    """共通 .git の worktrees の下の管理 directory の列。

    worktrees が無ければ登録は無い。列挙できない directory は、登録が無いとみなさず OSError のまま返す。
    """
    try:
        return sorted((common / "worktrees").iterdir())
    except FileNotFoundError:
        return []


def registered_worktree_root(administration: Path) -> Path | None:
    """管理 directory の gitdir が指す .git file の親（登録済み worktree の root）。gitdir が無ければ None。"""
    try:
        content = (administration / "gitdir").read_bytes()
    except (FileNotFoundError, NotADirectoryError):
        return None
    return (administration / _decoded_line(content)).resolve().parent


def _decoded_line(raw: bytes) -> str:
    """git と同じく末尾の改行（\\n・\\r）を除く。UTF-8 でなければ読めない管理 file とする。"""
    try:
        return raw.decode("utf-8").rstrip("\r\n")
    except UnicodeDecodeError:
        raise ValueError(UNREADABLE) from None
