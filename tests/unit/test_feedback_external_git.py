"""External L6/P1 must use the ledger checkout's own history."""

from feedback_ledger.schema import LEDGER_SPEC, PROPOSAL_SPEC
from feedback_ledger.tomlwrite import dumps
from tests.unit.feedback_external_fixture import ExternalCliFixture
from tests.unit.test_feedback_ledger import PROPOSAL_ID, proposal_data


class ExternalGitTests(ExternalCliFixture):
    def test_immutable_baseline_uses_external_git(self):
        self.seed_entry()
        self.commit(self.ledger)
        self.cli("check", "--canonical", "--require-base")
        self.data["narrative"]["background"] = "synthetic modification\n"
        self.entry.write_text(dumps(LEDGER_SPEC, self.data), encoding="utf-8")
        self.assertIn("[L6]", self.cli("check", "--canonical", "--require-base", expected=4))
        self.entry.unlink()
        self.assertIn("[L6]", self.cli("check", "--canonical", "--require-base", expected=4))

    def test_proposal_transition_uses_external_git(self):
        self.seed_entry()
        data = proposal_data(status="rejected", decision_reason="fixture")
        proposal = self.ledger / ".ai/feedback/queue" / (PROPOSAL_ID + ".toml")
        proposal.write_text(dumps(PROPOSAL_SPEC, data), encoding="utf-8")
        self.commit(self.ledger)
        self.cli("check", "--canonical", "--require-base")
        data["status"] = "pending"
        data["decision_reason"] = ""
        proposal.write_text(dumps(PROPOSAL_SPEC, data), encoding="utf-8")
        self.assertIn("[P1]", self.cli("check", "--canonical", "--require-base", expected=4))
