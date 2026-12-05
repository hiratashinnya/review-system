"""Load a complete, explicit policy matrix without implicit exemptions."""
import json
import re
from pathlib import Path

from .globs import path_matches
from .model import Policy, Rule


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _unique_object(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        _require(key not in result, f"duplicate configuration key: {key}")
        result[key] = value
    return result


def _object(value: object, label: str) -> dict:
    _require(isinstance(value, dict), f"{label} must be an object")
    return value


def _string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _file_types(raw: object) -> dict[str, tuple[str, ...]]:
    types = _object(raw, "file_types")
    _require("default" not in types, "default is implicit")
    for name, globs in types.items():
        _require(_string(name), "empty file type")
        _require(isinstance(globs, list) and bool(globs), f"empty globs: {name}")
        _require(all(_string(g) for g in globs), f"invalid glob: {name}")
    return {name: tuple(globs) for name, globs in types.items()}


def _remediations(raw: object) -> dict[str, str]:
    entries = _object(raw, "remediations")
    _require(bool(entries), "no remediations defined")
    _require(all(_string(k) and _string(v) for k, v in entries.items()),
             "invalid remediation")
    return entries


def _compile(name: str, regex: str) -> re.Pattern[str]:
    try:
        pattern = re.compile(regex)
        _require(pattern.search("") is None, f"empty match: {name}")
    except (re.error, OverflowError, RecursionError) as exc:
        raise ValueError(f"invalid regex: {name}: {exc}") from exc
    return pattern


def _rules(raw: object, remediations: dict[str, str]) -> dict[str, Rule]:
    rules = _object(raw, "rules")
    _require(bool(rules), "no rules defined")
    result = {}
    for name, item in rules.items():
        _require(_string(name), "empty rule name")
        item = _object(item, name)
        _require(set(item) == {"regex", "remediation"}, f"invalid rule keys: {name}")
        _require(all(_string(v) for v in item.values()), f"invalid rule: {name}")
        ref = item["remediation"]
        _require(ref in remediations, f"unknown remediation: {name}: {ref}")
        result[name] = Rule(_compile(name, item["regex"]), remediations[ref])
    return result


def _matrix(raw: object, rules: dict, types: dict) -> dict:
    matrix = _object(raw, "matrix")
    _require(set(matrix) == set(rules), "matrix rule keys do not match rules")
    expected = set(types) | {"default"}
    for name, row in matrix.items():
        row = _object(row, name)
        _require(set(row) == expected, f"incomplete matrix row: {name}")
        _require(all(type(v) is bool for v in row.values()), f"non-boolean cell: {name}")
    return matrix


def load_policy(path: Path) -> Policy:
    raw = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    raw = _object(raw, "policy")
    _require(set(raw) == {"file_types", "rules", "matrix", "remediations"}, "invalid policy keys")
    types = _file_types(raw["file_types"])
    rules = _rules(raw["rules"], _remediations(raw["remediations"]))
    return Policy(types, rules, _matrix(raw["matrix"], rules, types))


def classify(policy: Policy, path: str) -> str:
    matches = [name for name, globs in policy.file_types.items()
               if any(path_matches(path, glob) for glob in globs)]
    _require(len(matches) <= 1, f"ambiguous file type: {path}: {matches}")
    return matches[0] if matches else "default"
