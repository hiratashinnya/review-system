"""現在の global の permissions が、ある依頼元 P の管理形かを分類する。書かず、子プロセスを起動しない。

P の受け入れは managed_requester_root。群は規則の集合で比べ、省略された群は空とする。
形の崩れた read_file・write_file の規則は、未知の規則として unrecognized に数える。
"""

import hashlib
from pathlib import Path

from .managed_classification_result import GlobalPermissionsClassification
from .managed_permissions import DENIED_PATHS, command_permissions, denied_writes
from .managed_requester_root import requester_root
from .managed_settings_document import settings_object
from .managed_surfaces import AGENT_INSTRUCTION_PATHS, CORPUS_NODES_PATH, EXECUTION_SURFACE_PATHS
from .settings_file_read import read_settings_bytes

REASON_PREFIX = "settings_global_"
RULE_GROUPS = ("allow", "ask", "deny")
FILE_OPERATIONS = ("read_file", "write_file")
DENY_KINDS = (((CORPUS_NODES_PATH,), "corpus_deny_missing"), (EXECUTION_SURFACE_PATHS, "execution_deny_missing"),
              (AGENT_INSTRUCTION_PATHS, "instruction_deny_missing"))


def classify_global_permissions(settings_path: Path) -> GlobalPermissionsClassification:
    try:
        raw = read_settings_bytes(settings_path)
    except (OSError, ValueError):
        return _classification({"unreadable_or_invalid"}, None, None)
    digest = hashlib.sha256(raw).hexdigest()
    try:
        permissions = settings_object(raw).get("permissions")
    except ValueError:
        permissions = None
    if not isinstance(permissions, dict):
        return _classification({"unreadable_or_invalid"}, None, digest)
    reasons, root = _permissions_reasons(permissions)
    return _classification(reasons, root, digest)


def _permissions_reasons(permissions: dict) -> tuple[set[str], Path | None]:
    groups = {name: permissions.get(name, []) for name in RULE_GROUPS}
    if not all(type(rules) is list and all(type(rule) is str for rule in rules) for rules in groups.values()):
        return {"unrecognized"}, None
    allow, ask, deny = (set(groups[name]) for name in RULE_GROUPS)
    reads, writes = (_file_targets(allow, operation) for operation in FILE_OPERATIONS)
    reasons = {"ask_present"} if ask else set()
    if len(reads | writes) > 1:
        reasons.add("allow_too_broad")
    if len(reads & writes) != 1:
        return reasons or {"unrecognized"}, None
    native = next(iter(reads & writes))
    root, root_reason = requester_root(native)
    if root is None:
        return reasons | {root_reason}, None
    if set(permissions) - set(RULE_GROUPS):
        reasons.add("unrecognized")
    return reasons | _rule_reasons(native, allow, deny), root


def _rule_reasons(native: str, allow: set[str], deny: set[str]) -> set[str]:
    reasons = set()
    if {rule for rule in allow if rule.startswith("command(")} != set(command_permissions(native)):
        reasons.add("command_not_read_only")
    for paths, reason in DENY_KINDS:
        if not set(denied_writes(native, paths)) <= deny:
            reasons.add(reason)
    unknown_allow = [rule for rule in allow if not rule.startswith("command(") and not _file_rule(rule)]
    if unknown_allow or deny - set(denied_writes(native, DENIED_PATHS)):
        reasons.add("unrecognized")
    return reasons


def _file_targets(allow: set[str], operation: str) -> set[str]:
    return {rule[len(operation) + 1:-1] for rule in allow if rule.startswith(f"{operation}(") and rule.endswith(")")}


def _file_rule(rule: str) -> bool:
    return any(_file_targets({rule}, operation) for operation in FILE_OPERATIONS)


def _classification(reasons: set[str], root: Path | None, digest: str | None) -> GlobalPermissionsClassification:
    labels = tuple(REASON_PREFIX + reason for reason in sorted(reasons))
    return GlobalPermissionsClassification(labels, None if reasons else root, digest)
