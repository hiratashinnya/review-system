"""Detect duplicate and missing ISO weeks."""

from __future__ import annotations

import datetime

from .model import ERROR, WARN, Finding


def _week_gaps(weeks) -> list[Finding]:
    """週の重複・欠落。欠落は WARN（棚卸しを飛ばした事実は記録に残すが CI は止めない）。"""
    findings: list[Finding] = []
    seen: dict[tuple[int, int], str] = {}
    for year, week, where in weeks:
        key = (year, week)
        if key in seen:
            findings.append(Finding(
                "T1", ERROR, where,
                f"同じ ISO 週の棚卸し記録が重複している: {seen[key]}",
            ))
        seen[key] = where
    if len(seen) < 2:
        return findings
    mondays = sorted(datetime.date.fromisocalendar(year, week, 1) for year, week in seen)
    present = set(mondays)
    cursor = mondays[0] + datetime.timedelta(days=7)
    while cursor < mondays[-1]:
        if cursor not in present:
            iso = cursor.isocalendar()
            findings.append(Finding(
                "T1", WARN, ".ai/feedback/triage",
                f"棚卸し記録が無い週がある: TRG-{iso[0]:04d}-W{iso[1]:02d}",
            ))
        cursor += datetime.timedelta(days=7)
    return findings
