"""Match each forbidden rule against physical lines of the selected files."""
from pathlib import Path

from .gitfiles import source_path
from .model import Policy, Report, Violation
from .policy import classify


def scan_text(policy: Policy, path: str, text: str) -> tuple[Violation, ...]:
    kind = classify(policy, path)
    if "\0" in text:
        raise ValueError(f"NUL in source: {path}")
    findings = []
    for line_no, line in enumerate(text.split("\n"), 1):
        for name, rule in policy.rules.items():
            if not policy.matrix[name][kind]:
                continue
            for match in rule.pattern.finditer(line):
                if match.start() == match.end():
                    raise ValueError(f"zero-width match: {name}")
                findings.append(Violation(path, line_no, kind, name,
                                          match.group(), rule.remediation))
    return tuple(findings)


def scan(root: Path, policy: Policy, paths: list[str]) -> Report:
    findings = []
    selected = sorted(set(paths))
    for path in selected:
        source = source_path(root, path)
        try:
            text = source.read_text(encoding="utf-8")
        except UnicodeError as exc:
            raise ValueError(f"invalid UTF-8: {path}") from exc
        findings.extend(scan_text(policy, path, text))
    return Report(len(selected), tuple(findings))
