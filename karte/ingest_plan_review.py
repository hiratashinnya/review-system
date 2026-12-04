"""Validate explicit empty PlanReview completion without asserting AC coverage."""
from . import model, review_envelope, review_summary
from .active_pointer import read_active
from .errors import KarteUsageError


def parse(report, issue, repo_root, policy):
    expected = read_active(repo_root).get("review_expect", {})
    plan_phase = isinstance(expected, dict) and expected.get("phase") in review_envelope.PLAN_PHASES
    empty = bool(policy and policy.record_declarations and plan_phase and
                 report.rstrip().endswith("\n<!-- plan-review-complete: no-findings -->"))
    review = model.parse_review(report, issue, allow_empty=empty)
    summary = review_summary.parse_summary(report, issue)
    if empty and (review or summary is not None):
        raise KarteUsageError("plan-review の0件完了マーカーと finding または Summary は併用できない")
    return review, summary, bool(policy and policy.record_declarations and plan_phase)
