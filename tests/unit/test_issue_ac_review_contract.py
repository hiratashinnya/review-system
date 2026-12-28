"""Keep the two Issue AC review entry points linked to the shared contract."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / ".ai/guidance/issue-ac-review.md"
FIXTURES = ROOT / "tests/fixtures/issue_ac_review"
CLAUDE_LAUNCHER = ROOT / ".claude/skills/gh-create-issue/SKILL.md"
CLAUDE_AGENT = ROOT / ".claude/agents/gh-create-issue.md"


def read_markdown(path):
    return path.read_text(encoding="utf-8")


def resolved_markdown_links(path, section):
    return {
        (path.parent / reference).resolve()
        for reference in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", section)
    }


class IssueACReviewContractTests(unittest.TestCase):
    def test_shared_entry_points_link_to_one_contract_before_write_or_dispatch(self):
        for relative, heading, next_heading in (
            (".ai/skills/gh-create-issue/SKILL.md", "## 7. 作成して read-back する", "## 8."),
            (".ai/skills/issue-pipeline/SKILL.md", "### 作成工程（1a/1b/2a）", "| phase"),
        ):
            with self.subTest(path=relative):
                path = ROOT / relative
                section = read_markdown(path).split(heading, 1)[1].split(next_heading, 1)[0]
                self.assertIn(CONTRACT, resolved_markdown_links(path, section))

    def test_claude_create_waits_for_review_then_reuses_the_reviewed_draft(self):
        launcher = read_markdown(CLAUDE_LAUNCHER)
        agent = read_markdown(CLAUDE_AGENT)
        dispatch_status = next(line for line in launcher.splitlines() if "- `NEEDS_AC_REVIEW`:" in line)
        for step in ("GitHub 未変更", "独立点検", "`prior_handoff`", "`ac_review`", "`mode: create`"):
            self.assertIn(step, dispatch_status)
        self.assertRegex(agent, r"(?m)^STATUS: [^\n]*\bNEEDS_AC_REVIEW\b")
        self.assertRegex(agent, r"(?m)^- `NEEDS_AC_REVIEW`:[^\n]*GitHub は未変更")
        review_dispatch = launcher.split("### 3. AC の独立点検を依頼する", 1)[1].split("### 4.", 1)[0]
        self.assertIn("`subagent_type: Explore`", review_dispatch)
        self.assertIn(CONTRACT, resolved_markdown_links(CLAUDE_LAUNCHER, review_dispatch))

    def test_claude_calls_the_same_read_only_dispatch_before_the_1a_dispatch(self):
        path = ROOT / ".claude/skills/issue-pipeline/SKILL.md"
        section = read_markdown(path).split("### `ac-designer` dispatch", 1)[1].split("```", 1)[0]
        self.assertIn(CLAUDE_LAUNCHER, resolved_markdown_links(path, section))
        self.assertIn("`Explore`", section)

    def test_claude_carries_decisions_and_checks_the_reviewed_version_on_redispatch(self):
        launcher = read_markdown(CLAUDE_LAUNCHER)
        agent = read_markdown(CLAUDE_AGENT)
        for status in ("NEEDS_OWNER_INPUT", "NEEDS_AC_REVIEW", "DRAFT_READY"):
            with self.subTest(status=status):
                transition = re.search(rf"(?m)^- `{status}`: (.+)$", launcher)[1]
                self.assertIn("`decisions`", transition)
        owner_input = re.search(r"(?m)^- `NEEDS_OWNER_INPUT`: (.+)$", launcher)[1]
        for step in ("点検対象版と処置が有効", "同じ `ac_review`", "再点検"):
            self.assertIn(step, owner_input)
        revision = next(line for line in launcher.splitlines() if line.startswith("起票案の修正が必要"))
        self.assertIn("`decisions`", revision.split("`mode: draft`", 1)[0])
        self.assertIn("`decisions`", revision.split("`mode: draft`", 1)[1])
        approval = re.search(r"(?m)^- `decisions`（任意）: (.+)$", agent)[1]
        self.assertIn("承認対象・値・前提を現行案と照合", approval)
        review = re.search(r"(?m)^- `ac_review`（任意）: (.+)$", agent)[1]
        self.assertIn("`prior_handoff` と点検済み draft のパスが異なる", review)
        self.assertIn("回答を反映した案", review)
        self.assertIn("照合不能・不一致・未処置なら `NEEDS_AC_REVIEW`", review)

    def test_fixture_expectations_cover_defects_and_controls(self):
        inputs = read_markdown(FIXTURES / "inputs.md")
        expected = read_markdown(FIXTURES / "expected.md")
        cases = {"C607", "C628", "CU1", "CSM", "COV"}
        for fixture in (inputs, expected):
            self.assertEqual(set(re.findall(r"(?m)^## (C[A-Z0-9]+)$", fixture)), cases)
        for case in ("CU1", "CSM", "COV"):
            self.assertIn("指摘なし", expected.split(f"## {case}\n", 1)[1].split("\n## ", 1)[0])

    def test_defect_expectations_cover_all_shared_review_criteria(self):
        criteria_by_case = {
            "C607": ("利用者が得る結果", "既存の意図的設計", "目的に合う検証", "対象範囲"),
            "C628": ("実際の利用可能性",),
        }
        contract = read_markdown(CONTRACT).split("## 点検項目\n", 1)[1].split("\n## ", 1)[0]
        table = contract.split("| --- | --- |\n", 1)[1]
        criteria = re.findall(r"(?m)^\| ([^|]+) \| [^|\s][^|]* \|$", table)
        self.assertCountEqual(criteria, criteria_by_case["C607"] + criteria_by_case["C628"])

        expected = read_markdown(FIXTURES / "expected.md")
        for case, expected_criteria in criteria_by_case.items():
            with self.subTest(case=case):
                section = expected.split(f"## {case}\n", 1)[1].split("\n## ", 1)[0]
                fixture_criteria = re.findall(r"(?m)^- ([^。\n]+)。\S.*$", section)
                self.assertCountEqual(fixture_criteria, expected_criteria)
