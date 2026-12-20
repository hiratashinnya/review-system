"""管理形の期待を CP の記述から組み立て、global の settings.json を一時 directory に置く（試験の支援）。

コマンドの正規表現は managed_commands、deny の E・G の要素は managed_surfaces の実装から取る。
allow の read/write と deny の corpus は CP の形から組み立てる。規則自体は 11〜13、E・G 自体は 07〜09、CP が名指しする deny は 14b で照合する（UT-TD 6.）。
"""

import json
import os
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.managed_support import require_attr

DISTRO = "Test.Distro-1"
CORPUS = "doc-system-v2/nodes"
CP_INSTRUCTION_PATHS = frozenset({"CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "AGENTS.override.md",
                                  ".ai", ".agents", ".github"})
CP_EXECUTION_NON_PACKAGES = frozenset({".git", ".claude", ".codex", ".githooks"})


def distro_environment(distro: str = DISTRO):
    """実環境に依らず N の distro を指定する。"""
    return patch.dict("os.environ", {"WSL_DISTRO_NAME": distro})


def without_distro_environment():
    """WSL_DISTRO_NAME だけが無い環境を作る。"""
    without = {key: value for key, value in os.environ.items() if key != "WSL_DISTRO_NAME"}
    return patch.dict(os.environ, without, clear=True)


def normalized_managed_form(form):
    """空の ask を省き、allow と deny の並びと重複だけを変える。"""
    return {group: list(reversed(form[group])) + form[group][:1] for group in ("allow", "deny")}


def native_root(path: Path, distro: str = DISTRO) -> str:
    return "//wsl.localhost/" + distro + path.as_posix()


def command_rules(native: str) -> list[str]:
    rules = require_attr("agy_delegate.managed_commands", "read_only_command_rules")(native)
    return [f"command(regex:{rule})" for rule in rules]


def expected_managed_form(native: str, *, commands: list[str] | None = None) -> dict[str, list[str]]:
    """CP の管理形: allow は read/write と許可コマンド2規則、ask は空、deny は corpus・E・G。"""
    execution = require_attr("agy_delegate.managed_surfaces", "EXECUTION_SURFACE_PATHS")
    instruction = require_attr("agy_delegate.managed_surfaces", "AGENT_INSTRUCTION_PATHS")
    deny = [f"write_file({native}/{CORPUS})"]
    deny += [f"write_file({native}/{item})" for item in execution]
    deny += [f"write_file({native}/{item})" for item in instruction]
    commands = command_rules(native) if commands is None else commands
    allow = [f"read_file({native})", f"write_file({native})", *commands]
    return {"allow": allow, "ask": [], "deny": deny}


def write_settings(path: Path, document) -> bytes:
    """document を JSON で書き、書いた bytes を返す（bytes ならそのまま書く）。"""
    raw = document if isinstance(document, bytes) else settings_bytes(document)
    path.write_bytes(raw)
    return raw


def settings_bytes(document: dict) -> bytes:
    return json.dumps(document, ensure_ascii=False, indent=2).encode("utf-8")


def global_document(permissions, **members) -> dict:
    """permissions 以外のメンバ（入れ子・useG1Credits・非 ASCII を含む）を持つ global。"""
    other = {"model": "モデル-1", "nested": {"list": [1, 2.5, None, True], "text": "a\"b"},
             "useG1Credits": False}
    other.update(members)
    return {**other, "permissions": permissions} if permissions is not None else other


def equivalent_permission_forms(form):
    """20b の書かない入力。元の形、正規化される差を1種類だけ持つ形と3種類を併用する形。"""
    yield "canonical", form
    yield "ask-omitted", {key: value for key, value in form.items() if key != "ask"}
    for group in ("allow", "deny"):
        yield f"{group}-reordered", form | {group: list(reversed(form[group]))}
        yield f"{group}-duplicated", form | {group: [*form[group], form[group][0]]}
    yield "combined-normalization", normalized_managed_form(form)


def credit_variants(document: dict):
    """useG1Credits を欠落と false・true・0・"false"・null にした document（permissions 以外を変えない確認に使う）。"""
    yield "absent", {key: value for key, value in document.items() if key != "useG1Credits"}
    for value in (False, True, 0, "false", None):
        yield repr(value), document | {"useG1Credits": value}
