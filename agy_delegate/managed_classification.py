"""現在の global の permissions が、ある依頼元 P の管理形かを分類する。書かず、子プロセスを起動しない。

当たる理由は全部返す。P の受け入れは managed_requester_root。群は規則の集合で比べ、省略された群は空とする。
型の崩れた群からは規則を読まない。形の崩れた read_file・write_file の規則は、未知の規則として unrecognized に数える。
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
    """N に依らない理由と、対象ごとにその P だけで決まる理由を先に全部集める。

    command と deny は、read と write に共通する N が1つで、その P を受け入れるときだけ比べる。
    """
    allow, ask, deny = (_rule_set(permissions.get(name, [])) for name in RULE_GROUPS)
    reasons = {"ask_present"} if ask else set()
    if set(permissions) - set(RULE_GROUPS) or None in (allow, ask, deny) or _unknown_operation(allow, deny):
        reasons.add("unrecognized")
    if allow is None:
        return reasons, None
    reads, writes = _targets(allow, "read_file"), _targets(allow, "write_file")
    roots = {native: requester_root(native) for native in reads | writes}
    reasons |= {reason for root, reason in roots.values() if root is None}
    if len(roots) > 1:
        reasons.add("allow_too_broad")
    if not reads or not writes:
        reasons.add("unrecognized")
    if len(reads & writes) != 1:
        return reasons, None
    native = next(iter(reads & writes))
    root = roots[native][0]
    return (reasons, None) if root is None else (reasons | _rule_reasons(native, allow, deny), root)


def _rule_set(rules: object) -> set[str] | None:
    """文字列だけの list なら規則の集合。型が違えば None。"""
    return set(rules) if type(rules) is list and all(type(rule) is str for rule in rules) else None


def _unknown_operation(allow: set[str] | None, deny: set[str] | None) -> bool:
    """どの N の管理形にも無い操作（形の崩れた規則を含む）があるか。"""
    file_rules = {rule for rule in allow or () if not rule.startswith("command(")}
    return not (all(_targets({rule}, "read_file", "write_file") for rule in file_rules)
                and all(_targets({rule}, "write_file") for rule in deny or ()))


def _rule_reasons(native: str, allow: set[str], deny: set[str] | None) -> set[str]:
    """N の管理形と command・deny を比べる。型の崩れた deny（None）の欠落は理由にしない。"""
    reasons = set()
    if {rule for rule in allow if rule.startswith("command(")} != set(command_permissions(native)):
        reasons.add("command_not_read_only")
    if deny is None:
        return reasons
    for paths, reason in DENY_KINDS:
        if not set(denied_writes(native, paths)) <= deny:
            reasons.add(reason)
    if deny - set(denied_writes(native, DENIED_PATHS)):
        reasons.add("unrecognized")
    return reasons


def _targets(rules: set[str], *operations: str) -> set[str]:
    return {rule[len(operation) + 1:-1] for operation in operations for rule in rules
            if rule.startswith(f"{operation}(") and rule.endswith(")")}


def _classification(reasons: set[str], root: Path | None, digest: str | None) -> GlobalPermissionsClassification:
    labels = tuple(REASON_PREFIX + reason for reason in sorted(reasons))
    return GlobalPermissionsClassification(labels, None if reasons else root, digest)
