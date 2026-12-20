"""読めない global と値の異なる重複キーを持つ global の fixture。"""

import json
import stat
from pathlib import Path

UNREADABLE_CASES = ("missing", "directory", "symlink")
BROKEN_JSON = b'{"permissions": '


def duplicate_permissions_documents(document: dict) -> dict[str, bytes]:
    """後の値を取る実装には、元の document と同じに見える重複キー。"""
    other = {key: value for key, value in document.items() if key != "permissions"}
    form = document["permissions"]
    base = json.dumps(other, ensure_ascii=False)[:-1] + ', "permissions": '
    duplicates = {"permissions": base + '{"allow": ["read_file(C:/)"]}, "permissions": ' + json.dumps(form)}
    other_deny = [] if form["deny"] else ["write_file(C:/example)"]
    for group, first in (("allow", ["read_file(C:/)"]), ("deny", other_deny)):
        prefix = json.dumps(group) + ": " + json.dumps(first)
        duplicates[group] = base + "{" + prefix + ", " + json.dumps(form)[1:]
    return {key: (value + "}").encode("utf-8") for key, value in duplicates.items()}


def invalid_global_cases(valid_document: dict) -> dict[str, bytes | str]:
    return {"syntax": BROKEN_JSON, "top-level": b"[]", "encoding": b"\xff",
            **duplicate_permissions_documents(valid_document),
            **{case: case for case in UNREADABLE_CASES}}


def stage_global(path: Path, case: bytes | str, target: Path) -> None:
    """既存の fixture を初期化し、通常 file・不在・directory・symlink のいずれかを作る。"""
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        path.rmdir()
    if isinstance(case, bytes):
        path.write_bytes(case)
    elif case == "directory":
        path.mkdir()
    elif case == "symlink":
        path.symlink_to(target)
    elif case != "missing":
        raise ValueError(case)


def file_state(path: Path):
    """リンクを辿らず、entry の有無と種類・inode・内容を比較できる形にする。"""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode):
        content = path.readlink()
    elif stat.S_ISDIR(info.st_mode):
        content = tuple(sorted(path.iterdir()))
    else:
        content = path.read_bytes()
    return info.st_mode, info.st_ino, info.st_mtime_ns, content
