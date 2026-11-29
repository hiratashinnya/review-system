"""Immutable policy and violation data."""
from dataclasses import dataclass
from re import Pattern


@dataclass(frozen=True)
class Rule:
    pattern: Pattern[str]
    remediation: str


@dataclass(frozen=True)
class Policy:
    file_types: dict[str, tuple[str, ...]]
    rules: dict[str, Rule]
    matrix: dict[str, dict[str, bool]]


@dataclass(frozen=True)
class Violation:
    path: str
    line: int
    file_type: str
    rule: str
    match: str
    remediation: str


@dataclass(frozen=True)
class Report:
    files_checked: int
    violations: tuple[Violation, ...]
