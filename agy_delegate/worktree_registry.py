"""git を起動せずに、git の管理 file から linked worktree の管理 directory と登録済み worktree の root を読む。

管理 file の相対 path は、git と同じくその file の置き場から解決する。読めない管理 file の OSError は呼出し元
（managed_workspace）が path を含めない理由へ変える。.git の種別は lstat で決める（Path.is_dir などは、辿れない path で
例外を出すかが Python の版で変わる）。
"""

import errno
import os
import stat
from pathlib import Path

LINK_PREFIX = b"gitdir: "
UNREADABLE = "worktree_metadata_unreadable"


def is_main_worktree(directory: Path) -> bool:
    """directory/.git が symlink でない directory（本体の作業ツリーの root）か。"""
    return stat.S_ISDIR(_marker_mode(directory))


def linked_admin_directory(directory: Path) -> Path | None:
    """directory/.git が「gitdir: 」で始まる通常 file なら、その指す管理 directory。そうでなければ None。"""
    if not stat.S_ISREG(_marker_mode(directory)):
        return None
    content = (directory / ".git").read_bytes()
    if not content.startswith(LINK_PREFIX):
        return None
    return _resolved(directory / _decoded_line(content[len(LINK_PREFIX):]))


def common_git_directory(directory: Path) -> Path | None:
    """directory が属する repository の共通 .git（最も近い linked root の commondir か、本体の .git）。無ければ None。"""
    for candidate in (directory, *directory.parents):
        admin = linked_admin_directory(candidate)
        if admin is not None:
            common = _resolved(admin / _decoded_line((admin / "commondir").read_bytes()))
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
    return _resolved(administration / _decoded_line(content)).parent


def _marker_mode(directory: Path) -> int:
    """directory/.git の種別（symlink を辿らない）。無ければ 0。無いと確かめられない失敗は OSError のまま返す。"""
    try:
        return os.lstat(directory / ".git").st_mode
    except (FileNotFoundError, NotADirectoryError):
        return 0


def _resolved(path: Path) -> Path:
    """symlink を辿った path。指す先は無くてもよいが、循環する symlink で決まらなければ OSError。"""
    resolved = os.path.realpath(path)
    try:
        os.stat(resolved)
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise
    return Path(resolved)


def _decoded_line(raw: bytes) -> str:
    """git と同じく末尾の改行（\\n・\\r）を除く。UTF-8 でなければ読めない管理 file とする。"""
    try:
        return raw.decode("utf-8").rstrip("\r\n")
    except UnicodeDecodeError:
        raise ValueError(UNREADABLE) from None
