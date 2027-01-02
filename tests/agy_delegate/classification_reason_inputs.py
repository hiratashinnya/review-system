"""分類の各理由の入力（UT-TD-607-managed-17a〜17f・18a）。切替（20f）と置換後の読み直し（22a）にも使う（試験の支援）。

W の管理形の群を変えた入力と、依頼元の条件を満たさない既存 directory の完全形。期待は葉 CP の定義に照らした集合（UT-TD 4b）。
"""

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.permission_reason_cases import (ASK, COMMAND, CORPUS_MISSING, EXECUTION_MISSING,
                                                        INSTRUCTION_MISSING, TOO_BROAD, UNRECOGNIZED,
                                                        additional_file_targets)
from tests.agy_delegate.settings_fixtures import CORPUS, command_rules, expected_managed_form, native_root
from tests.agy_delegate.worktree_layouts import add_linked

ALL_DENY_MISSING = {CORPUS_MISSING, EXECUTION_MISSING, INSTRUCTION_MISSING}


def reason_inputs(main, base, workspace, other) -> dict[str, list[tuple]]:
    """TD の枝番 → [(名前, permissions, 認める理由の集合)]。17b 用に依頼元の条件を満たさない P を作る。"""
    native, other_native = native_root(workspace), native_root(other)
    form = expected_managed_form(native)

    def changed(group, remove=(), add=()):
        return form | {group: [rule for rule in form[group] if rule not in remove] + list(add)}
    commands = [rule for rule in form["allow"] if rule.startswith("command(")]
    corpus = f"write_file({native}/{CORPUS})"
    (main / "sub").mkdir(exist_ok=True)
    holder = add_linked(main, base / "holder", "holder")
    add_linked(main, holder / "inner", "holder-inner")
    return {
        "17a": [("ask", changed("ask", add=[f"read_file({native})"]), {ASK})],
        "17b": [("two-roots", changed("allow", add=[f"read_file({other_native})", f"write_file({other_native})"]),
                 {TOO_BROAD}),
                ("split-roots", changed("allow", remove=[f"write_file({native})"], add=[f"write_file({other_native})"]),
                 {TOO_BROAD}),
                *[(extra, changed("allow", add=[extra]), expected) for extra, expected in additional_file_targets(native)],
                *[(path.name, expected_managed_form(native_root(path)), {TOO_BROAD})
                  for path in (main, base, main / "sub", holder)]],
        "17c": [(name, changed("allow", remove=remove, add=add), {COMMAND}) for name, remove, add in (
            ("extra", (), ["command(regex:.*)"]), ("missing", commands[:1], ()),
            ("replaced", commands[:1], ["command(regex:^Get-ChildItem.*$)"]),
            ("other-requester", commands, command_rules(other_native)))],
        "17d": [("corpus", changed("deny", remove=[corpus]), {CORPUS_MISSING}),
                ("no-deny-group", {key: value for key, value in form.items() if key != "deny"}, ALL_DENY_MISSING),
                ("other-requester", changed("deny", remove=[corpus], add=[f"write_file({other_native}/{CORPUS})"]),
                 {CORPUS_MISSING, UNRECOGNIZED})],
        "17e": _surface_inputs(native, other_native, changed),
        "17f": [*[(extra, changed("deny", add=[extra]), {UNRECOGNIZED}) for extra in _extra_deny(native)],
                ("unknown-group", form | {"defaultMode": ["x"]}, {UNRECOGNIZED}),
                ("no-allow-group", {key: value for key, value in form.items() if key != "allow"}, {UNRECOGNIZED}),
                *[(f"no-{op}", changed("allow", remove=[f"{op}({native})"]), {UNRECOGNIZED})
                  for op in ("read_file", "write_file")]],
        "18a": [("combined", changed("deny", remove=[corpus, f"write_file({native}/.git)", f"write_file({native}/AGENTS.md)"])
                 | {"ask": [f"read_file({native})"]}, {ASK} | ALL_DENY_MISSING)],
    }


def _surface_inputs(native, other_native, changed):
    """E の各要素・G の各要素の deny を1つずつ外した入力と、その deny を別の依頼元の N の同じ要素に替えた入力。"""
    execution = require_attr("agy_delegate.managed_surfaces", "EXECUTION_SURFACE_PATHS")
    instruction = require_attr("agy_delegate.managed_surfaces", "AGENT_INSTRUCTION_PATHS")
    kinds = ((execution, EXECUTION_MISSING), (instruction, INSTRUCTION_MISSING))
    removed = [(item, changed("deny", remove=[f"write_file({native}/{item})"]), {reason})
               for items, reason in kinds for item in items]
    return removed + [(f"other-requester-{item}", changed("deny", remove=[f"write_file({native}/{item})"],
                                                          add=[f"write_file({other_native}/{item})"]),
                       {reason, UNRECOGNIZED}) for items, reason in kinds for item in items]


def _extra_deny(native):
    """余分な deny（未知の構文・依頼元の外・..・//・/**・W の中の別 path・deny の中の read_file）。"""
    return [f"write_file({native}/../x)", f"write_file({native}//x)", f"write_file({native}/x/**)", "write_file(/outside)",
            f"write_file({native}/extra)", "fetch(https://example.invalid)", f"read_file({native}/x)"]
