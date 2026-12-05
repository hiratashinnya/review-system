"""Validate weekly triage references and period identity."""

from __future__ import annotations

import datetime

from . import schema as schema_module
from .check_weeks import _week_gaps
from .model import ERROR, Finding
from .store import Store


def check_triage(store: Store) -> list[Finding]:
    """T1。"""
    findings: list[Finding] = []
    ledger_ids = store.ids(schema_module.LEDGER)
    proposal_ids = store.ids(schema_module.PROPOSAL)
    weeks: list[tuple[int, int, str]] = []

    for document in store.of(schema_module.TRIAGE):
        data = document.data
        where = document.relpath
        reviewed = set(data.get("reviewed", []))
        outcomes = data.get("outcomes", [])
        recorded = {item["entry"] for item in outcomes}
        if reviewed != recorded:
            missing = sorted(reviewed - recorded)
            extra = sorted(recorded - reviewed)
            findings.append(Finding(
                "T1", ERROR, f"{where}::reviewed",
                "reviewed と outcomes[].entry の集合が一致しない"
                f"（outcomes 欠落: {missing or 'なし'} / reviewed 欠落: {extra or 'なし'}）",
            ))
        if len(recorded) != len(outcomes):
            findings.append(Finding(
                "T1", ERROR, f"{where}::outcomes",
                "同じ台帳エントリに対する outcomes が重複している",
            ))
        for entry_id in sorted(reviewed):
            if entry_id not in ledger_ids:
                findings.append(Finding(
                    "T1", ERROR, f"{where}::reviewed",
                    f"実在しない台帳エントリを指している: {entry_id}",
                ))
        for item in outcomes:
            verdict = item.get("verdict", "")
            locus = f"{where}::outcomes[{item.get('entry', '')}]"
            if verdict == "proposed":
                if not item.get("proposal"):
                    findings.append(Finding(
                        "T1", ERROR, locus, "verdict=proposed には proposal が必要"))
                elif item["proposal"] not in proposal_ids:
                    findings.append(Finding(
                        "T1", ERROR, locus,
                        f"実在しない改訂案を指している: {item['proposal']}"))
            elif verdict == "merged-into":
                if not item.get("merged_into"):
                    findings.append(Finding(
                        "T1", ERROR, locus, "verdict=merged-into には merged_into が必要"))
                elif item["merged_into"] not in ledger_ids:
                    findings.append(Finding(
                        "T1", ERROR, locus,
                        f"実在しない台帳エントリを指している: {item['merged_into']}"))
            elif verdict in ("no-change", "need-more-evidence") and not item.get("reason"):
                findings.append(Finding(
                    "T1", ERROR, locus, f"verdict={verdict} には reason が必要"))

        match = schema_module.TRIAGE_ID_RE.match(data.get("id", ""))
        if match:
            year = int(match.group("year"))
            week = int(match.group("week"))
            try:
                start = datetime.date.fromisocalendar(year, week, 1)
                end = datetime.date.fromisocalendar(year, week, 7)
            except ValueError:
                findings.append(Finding(
                    "T1", ERROR, f"{where}::id",
                    f"実在しない ISO 週: {year}-W{week:02d}"))
            else:
                weeks.append((year, week, where))
                if data.get("period_start") != start or data.get("period_end") != end:
                    findings.append(Finding(
                        "T1", ERROR, f"{where}::period_start",
                        f"id の ISO 週と期間が一致しない（期待: {start} 〜 {end}）",
                    ))

    findings.extend(_week_gaps(weeks))
    return findings
