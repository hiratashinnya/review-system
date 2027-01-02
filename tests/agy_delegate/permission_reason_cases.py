"""分類と切替で共有する入力と、葉 CP に照らした理由。

葉 CP の文言で一意に決まらない点の読みは、UT-TD-607-managed 4. の J11・J23（試験の作り手の判断として確定した読み）。
"""

from tests.agy_delegate.outside_s_cases import outside_s_characters
from tests.agy_delegate.settings_fixtures import (command_rules, expected_managed_form, global_document, native_root,
                                                  settings_bytes)
from tests.agy_delegate.worktree_layouts import WORKTREE_PATH_POSITIONS, linked_worktrees_outside_s

ASK = "settings_global_ask_present"
TOO_BROAD = "settings_global_allow_too_broad"
COMMAND = "settings_global_command_not_read_only"
CORPUS_MISSING = "settings_global_corpus_deny_missing"
EXECUTION_MISSING = "settings_global_execution_deny_missing"
INSTRUCTION_MISSING = "settings_global_instruction_deny_missing"
UNRECOGNIZED = "settings_global_unrecognized"
INVALID = "settings_global_unreadable_or_invalid"
NONOBJECT_PERMISSIONS = ([], "x", None, 1, False)


def absent_or_empty_permissions():
    yield "absent", global_document(None), {INVALID}
    yield "empty", global_document({}), {UNRECOGNIZED}
    empty_groups = dict.fromkeys(("allow", "ask", "deny"), [])
    yield "explicit-empty-groups", global_document(empty_groups), {UNRECOGNIZED}


def other_allow_operations(native):
    for rule in ("read_url(https://example.invalid)", f"read_url({native})", "execute_url(https://example.invalid)",
                 "mcp(example-server)", f"unsandboxed({native})", "unsandboxed(*)"):
        yield rule, {UNRECOGNIZED}


def additional_file_targets(native):
    for operation in ("read_file", "write_file"):
        yield f"{operation}({native}/x)", {TOO_BROAD}


def malformed_group_cases(form):
    for group in ("allow", "ask", "deny"):
        for value in ("x", {}, {"rules": []}, None, 1, True, "", 0, False):
            yield f"{group}-not-list-{value!r}", form | {group: value}, {UNRECOGNIZED}
        if form[group]:
            # 規則を鍵にした object。鍵を規則の列として読む実装では、残りが W の管理形と同じになる（4b の (G)）。
            yield f"{group}-not-list-object-of-rules", form | {group: dict.fromkeys(form[group], True)}, {UNRECOGNIZED}
        for item in ([], {}, None, 1, True):
            yield f"{group}-nonstring-item-{item!r}", form | {group: [*form[group], item]}, {UNRECOGNIZED}


def nonobject_permissions_documents():
    """permissions の値が配列・文字列・null・整数・真偽値の global（他のメンバは global_document と同じ）。"""
    return {f"permissions-{value!r}": settings_bytes(global_document(None) | {"permissions": value})
            for value in NONOBJECT_PERMISSIONS}


def unsafe_distributions():
    """空か、字種 S の外の文字を含む distro（N を作れない）。"""
    yield ""
    yield from (f"a{char}b" for char in outside_s_characters())


def invalid_requester_cases(main, base, workspace):
    commands = command_rules(native_root(workspace))
    for distro in ("Other.Distro", "Test.Distro-2"):
        form = _form_with_unsafe_native(native_root(workspace, distro), commands)
        yield ("foreign", distro), form, None, {UNRECOGNIZED}
    for path in (base / "wt-b" / ".." / "wt-a", workspace / ".."):
        form = _form_with_unsafe_native(native_root(path), commands)
        yield ("dot-dot", path), form, None, {UNRECOGNIZED}

    for position in WORKTREE_PATH_POSITIONS:
        for char, path in linked_worktrees_outside_s(main, base, position):
            native = native_root(path)
            form = _form_with_unsafe_native(native, commands)
            yield (position, char), form, None, {TOO_BROAD}
        # 存在しない P も同じ3位置で字種 S を外す（root 名だけを検査する実装を検出する。4b の (G)）。
        for char in outside_s_characters():
            parts = ["outer", "inner", "worktree"]
            parts[WORKTREE_PATH_POSITIONS.index(position)] = f"a{char}b"
            form = _form_with_unsafe_native(native_root(base.joinpath("absent", *parts)), commands)
            yield (f"absent-{position}", char), form, None, {UNRECOGNIZED}
    form = expected_managed_form(native_root(workspace), commands=commands)
    for distro in unsafe_distributions():
        # 環境と N の両方に同じ不正な distro（別 distro の不一致と区別する）と、環境だけ（固定の distro で補う実装を検出する）。
        native_form = _form_with_unsafe_native(native_root(workspace, distro), commands)
        yield ("distro-in-environment-and-n", distro), native_form, distro, {UNRECOGNIZED}
        yield ("distro-in-environment-only", distro), form, distro, {UNRECOGNIZED}


def _form_with_unsafe_native(native, fallback_commands):
    """J34 で規則を作れない N では正常な規則を残し、規則の比較前に N を断る理由を見る。"""
    try:
        commands = command_rules(native)
    except ValueError:
        commands = fallback_commands
    return expected_managed_form(native, commands=commands)
