"""setup backup: 今の global の bytes を、解釈せずに、Git の作業ツリーの外の新しい private な file へ写す。設定は変えない。"""

import hashlib
import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from . import cohort_paths
from .file_replacement import create_new_file
from .managed_baseline import GLOBAL_UNREADABLE
from .run_observations import utc_now
from .settings_file_read import read_settings_bytes
from .setup_admission import admitted_settings_files
from .stop_reasons import reasons_of

BACKUP_PARENTS = (".local", "share", "agy-delegate")
BACKUP_LEAF = ("backup",)
UNWRITABLE = "settings_backup_unwritable"


def backup_directory() -> Path:
    """保全物の置き場。passwd の home を引けなければ ValueError。"""
    return cohort_paths.passwd_home().joinpath(*BACKUP_PARENTS, *BACKUP_LEAF)


def backup_report(executable: Path) -> dict:
    """断ったときは理由だけを持つ。sha256 は写した bytes のもので、created_utc は file の名前と同じ時刻。"""
    report = {"reasons": [], "backup_path": None, "sha256": None, "created_utc": None}
    try:
        content = _current_settings(executable)
        directory = _directory_outside_git()
        created_utc = utc_now()
        name = f"settings-{datetime.fromisoformat(created_utc):%Y%m%dT%H%M%S%f}Z.json"
        _write_backup(name, content)
    except ValueError as error:
        return report | {"reasons": reasons_of(error)}
    return report | {"backup_path": str(directory / name), "sha256": hashlib.sha256(content).hexdigest(),
                     "created_utc": created_utc}


def _current_settings(executable: Path) -> bytes:
    files = admitted_settings_files(executable)
    try:
        return read_settings_bytes(files.global_file)
    except (OSError, ValueError):
        raise ValueError(GLOBAL_UNREADABLE) from None


def _directory_outside_git() -> Path:
    """祖先に .git（種別を問わない）の無い置き場。何も作らない。"""
    try:
        directory = backup_directory()
    except ValueError:
        raise ValueError(UNWRITABLE) from None
    if any(os.path.lexists(place / ".git") for place in (directory, *directory.parents)):
        raise ValueError("settings_backup_inside_git_worktree")
    return directory


def _write_backup(name: str, content: bytes) -> None:
    """置き場を baseline と同じ検査で辿り、新しい file を作って書く。"""
    try:
        with _owner_only_creation(), cohort_paths.held_private_state_directory(
                BACKUP_LEAF, parents=BACKUP_PARENTS, create=True, home_invalid=UNWRITABLE,
                unavailable=UNWRITABLE) as directory:
            create_new_file(Path(name), content, dir_fd=directory)
    except FileExistsError:
        raise ValueError("settings_backup_exists") from None
    except (OSError, ValueError):
        raise ValueError(UNWRITABLE) from None


@contextmanager
def _owner_only_creation() -> Iterator[None]:
    """呼出元の umask に依らず、directory を 0700、file を 0600 で作る区間。"""
    previous = os.umask(0o077)
    try:
        yield
    finally:
        os.umask(previous)
