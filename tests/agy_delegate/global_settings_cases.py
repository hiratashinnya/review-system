"""読めない global と解釈できない global（JSON・UTF-8・同値または異値の重複 key・最上位の型の違反）の fixture。"""

import json
import stat
from pathlib import Path

UNREADABLE_CASES = ("missing", "directory", "symlink")
BROKEN_JSON = b'{"permissions": '


def duplicate_permissions_documents(document: dict) -> dict[str, bytes]:
    """後の値が正常な重複と、前後とも正常で重複だけがある入力。"""
    other = {key: value for key, value in document.items() if key != "permissions"}
    form = document["permissions"]
    base = json.dumps(other, ensure_ascii=False)[:-1] + ', "permissions": '
    form_json = json.dumps(form)
    duplicates = {"permissions": base + '{"allow": ["read_file(C:/)"]}, "permissions": ' + form_json,
                  "identical-permissions": base + form_json + ', "permissions": ' + form_json}
    other_deny = [] if form["deny"] else ["write_file(C:/example)"]
    for group, first in (("allow", ["read_file(C:/)"]), ("ask", ["read_file(C:/)"]), ("deny", other_deny)):
        for name, first_value in ((group, first), (f"identical-{group}", form[group])):
            prefix = json.dumps(group) + ": " + json.dumps(first_value)
            duplicates[name] = base + "{" + prefix + ", " + form_json[1:]
    return {f"duplicate-{key}": (value + "}").encode("utf-8") for key, value in duplicates.items()}


def duplicate_other_members(document: dict) -> dict[str, bytes]:
    """permissions 外のトップレベルと入れ子に、それぞれ両方の値が同じ重複 key を作る。"""
    raw = json.dumps(document, ensure_ascii=False)
    model = f'{{"model": {json.dumps(document["model"], ensure_ascii=False)}, ' + raw[1:]
    nested = raw.replace('"nested": {', f'"nested": {{"text": {json.dumps(document["nested"]["text"])}, ', 1)
    return {"duplicate-model": model.encode(), "duplicate-nested-text": nested.encode()}


def invalid_global_cases(valid_document: dict) -> dict[str, bytes | str]:
    raw = json.dumps(valid_document, ensure_ascii=False).encode("utf-8")
    return {"syntax": raw[:-1], "encoding": raw.replace(b'"model": "', b'"model": "\xff', 1),
            "top-level-array": b"[]", "top-level-string": b'"x"', "top-level-null": b"null",
            "top-level-number": b"1", "top-level-boolean": b"false",
            **duplicate_permissions_documents(valid_document),
            **duplicate_other_members(valid_document),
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
