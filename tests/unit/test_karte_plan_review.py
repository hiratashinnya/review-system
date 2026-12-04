"""PlanReview の受理、ラウンドおよび handoff 書込境界。"""
import json
import os

from issue_start.phase_tool_gate import decision
from karte import handoff_header, owner_cli, review_envelope, verb_show
from tests.unit.test_karte_reviewer_ingest import ReviewerIngestCase, _report


class TestPlanReview(ReviewerIngestCase):
    def activate_plan(self, phase="verification_design", **kwargs):
        return self._activate(phase=phase, legacy_finding_only=False, **kwargs)

    def plan_header(self, round_no=1, phase="verification_design", **kwargs):
        values = dict(run_id="run-375-a", target_key="pr-697", snapshot_oid="a" * 40,
                      input_digest="b" * 64, phase=phase)
        values.update(kwargs)
        return handoff_header.render_header(round_no, review_envelope.expected_of(issue=self.issue, **values))

    def test_two_rounds_and_real_finding_verdict(self):
        for round_no in (1, 2):
            self.assertEqual(0, self.activate_plan()[0])
            title = "new" if round_no == 1 else f"F-{self.issue}-01"
            report = self.plan_header(round_no) + "\n\n" + _report(title, evidence=f"VD revision {round_no}")
            result = self._ingest_raw(report, f"plan-reviewer--r{round_no}.md")
            self.assertEqual(0, result[0], result)
        self.assertEqual(2, self._next_round() - 1)
        code, render, _ = self._run(verb_show.cmd_render, issue=str(self.issue))
        self.assertEqual(0, code)
        self.assertIn(f"F-{self.issue}-01", render)
        self.assertIn("rounds=[1, 2]", render)
        self.assertIn("VD revision 1", render)
        self.assertIn("VD revision 2", render)
        self.assertEqual(2, len(self._karte().review_rounds))
        code, status, _ = self._run(verb_show.cmd_status, issue=str(self.issue), json=True)
        self.assertEqual(0, code)
        self.assertNotEqual("clean", json.loads(status)["verdict"])

    def test_solution_planning(self):
        self.assertEqual(0, self.activate_plan(phase="solution_planning")[0])
        report = self.plan_header(phase="solution_planning") + "\n\n" + _report()
        self.assertEqual(0, self._ingest_raw(report, "plan-reviewer--plan.md")[0])

    def test_empty_plan_review_has_explicit_completion_and_round_receipt(self):
        self.assertEqual(0, self.activate_plan()[0])
        report = self.plan_header() + "\n\n<!-- plan-review-complete: no-findings -->\n"
        self.assertEqual(0, self._ingest_raw(report, "plan-reviewer--empty.md")[0])
        self.assertEqual(1, self._next_round() - 1)
        self.assertEqual(1, len(self._karte().review_rounds))

    def test_empty_plan_review_cannot_erase_open_finding(self):
        self.assertEqual(0, self.activate_plan()[0])
        self.assertEqual(0, self._ingest_raw(self.plan_header() + "\n\n" + _report(), "plan-reviewer--one.md")[0])
        self.assertEqual(0, self.activate_plan()[0])
        report = self.plan_header(2) + "\n\n<!-- plan-review-complete: no-findings -->\n"
        self.assertEqual(5, self._ingest_raw(report, "plan-reviewer--empty.md")[0])
        self.assertEqual("real", self._finding(f"F-{self.issue}-01").harm)

    def test_render_ignores_repeated_owner_only_fields_like_ingest(self):
        self.assertEqual(0, self.activate_plan()[0])
        report = self.plan_header() + "\n\n" + _report() + "disposition: waived\ndisposition: deferred\n"
        self.assertEqual(0, self._ingest_raw(report, "plan-reviewer--owner-keys.md")[0])
        code, render, err = self._run(verb_show.cmd_render, issue=str(self.issue))
        self.assertEqual(0, code, err)
        self.assertIn("PlanReview history", render)

    def test_history_identifies_multiple_new_findings(self):
        self.assertEqual(0, self.activate_plan()[0])
        first = _report("new", evidence="first evidence")
        second = _report("new", evidence="second evidence", summary="別の問題", locus="b.py::other")
        self.assertEqual(0, self._ingest_raw(self.plan_header() + "\n\n" + first + "\n" + second,
                                             "plan-reviewer--multiple.md")[0])
        code, render, err = self._run(verb_show.cmd_render, issue=str(self.issue))
        self.assertEqual(0, code, err)
        self.assertIn(f"F-{self.issue}-01 evidence: first evidence", render)
        self.assertIn(f"F-{self.issue}-02 evidence: second evidence", render)

    def test_invalid_binding_and_path_fail_closed(self):
        header = self.plan_header()
        for old, new in (("phase=verification_design", "phase=solution_planning"),
                         ("producer=plan-reviewer", "producer=pr-reviewer"),
                         (f"issue={self.issue}", f"issue={self.issue + 1}"),
                         ("input_digest=" + "b" * 64, "input_digest=" + "c" * 64),
                         ("snapshot_oid=" + "a" * 40, "snapshot_oid=" + "c" * 40)):
            with self.subTest(field=old):
                self.assertEqual(0, self.activate_plan()[0])
                report = header.replace(old, new) + "\n\n" + _report()
                self.assertNotEqual(0, self._ingest_raw(report, "plan-reviewer--bad.md")[0])
        self.assertEqual(0, self.activate_plan()[0])
        self.assertNotEqual(0, self._ingest_raw(header + "\n\n" + _report(), "pr-reviewer--bad.md")[0])
        self._run(owner_cli.cmd_activate, issue=str(self.issue))
        self.assertNotEqual(0, self._ingest_raw(header + "\n\n" + _report(), "plan-reviewer--bad.md")[0])

    def test_write_is_role_and_path_bound(self):
        (self.root / ".git").mkdir()
        def check(role, target, tool="Write"):
            return decision(dict(agent_type=role, tool_name=tool, cwd=str(self.root),
                                 tool_input={"file_path": str(self.root / target)}))
        from unittest import mock
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root)}):
            path = "tmp/_handoff/plan-reviewer--new.md"
            self.assertIsNone(check("plan-reviewer", path))
            self.assertIsNotNone(check("pr-reviewer", path))
            self.assertIsNotNone(check("plan-reviewer", "tmp/_handoff/pr-reviewer--x.md"))
            self.assertIsNotNone(check("plan-reviewer", f"tmp/_karte/issue-{self.issue}.md"))
            self.assertIsNotNone(check("plan-reviewer", path, "Edit"))
            (self.root / path).write_text("original", encoding="utf-8")
            self.assertIsNotNone(check("plan-reviewer", path))
