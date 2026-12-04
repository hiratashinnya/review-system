"""Show accepted PlanReview evidence per round using the authenticated receipt."""
from hashlib import sha256

from . import handoff_header, paths
from .block_parser import parse_blocks
from .errors import KarteUsageError
from .path_errors import KartePathError
from .reviewer_policy import ignore_owner_keys
from .vocabulary import NEW_FINDING_TITLES


def _new_ids(karte, round_no, blocks):
    """Map new blocks only when the ledger makes the assignment unambiguous."""
    new_blocks = [block for block in blocks if block.title in NEW_FINDING_TITLES]
    named = {block.title for block in blocks if block.title not in NEW_FINDING_TITLES}
    candidates = [finding.id for finding in sorted(karte.findings, key=lambda item: item.seq)
                  if finding.rounds and min(finding.rounds) == round_no and finding.id not in named]
    return iter(candidates if len(candidates) == len(new_blocks) else ["new (ID未確定)"] * len(new_blocks))


def lines(karte, repo_root):
    history = []
    for receipt in karte.review_rounds:
        if not receipt.source or receipt.ac_source:
            continue
        try:
            report = paths.read_text(paths.resolve_within_repo(receipt.source, repo_root))
        except (OSError, ValueError, KartePathError):
            history.append(f"  - round {receipt.number}: 原本を読み取れません ({receipt.source})")
            continue
        if sha256(report.encode("utf-8")).hexdigest() != receipt.digest:
            history.append(f"  - round {receipt.number}: 原本の digest が不一致 ({receipt.source})")
            continue
        try:
            header = handoff_header.read_header(report)
        except KarteUsageError:
            continue
        if header.get("producer") != "plan-reviewer":
            continue
        history.append(f"  - round {receipt.number}: {receipt.source}")
        sanitized, _ = ignore_owner_keys(report)
        blocks = parse_blocks(sanitized, allow_preamble=True)
        new_ids = _new_ids(karte, receipt.number, blocks)
        for block in blocks:
            title = next(new_ids) if block.title in NEW_FINDING_TITLES else block.title
            if "evidence" in block.fields:
                history.append(f"      {title} evidence: {block.fields['evidence']}")
    return ["", "## PlanReview history", *history] if history else []
