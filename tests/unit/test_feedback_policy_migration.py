"""Synthetic history and relocated-asset contract; real migration checks are private."""

import json

from feedback_ledger.schema import LEDGER_SPEC
from tests.unit.feedback_external_fixture import ExternalCliFixture
from tests.unit.test_feedback_ledger import ENTRY_ID, NODE_ASSET


class SyntheticMigrationTests(ExternalCliFixture):
    def prepare_history(self, target=ENTRY_ID):
        history = self.ledger / "audit/2026-09-21-pipeline-redesign"
        history.mkdir(parents=True)
        (history / "history.md").write_text("synthetic history\n", encoding="utf-8")
        (history / "migration.json").write_text(json.dumps({"items": [{
            "old_anchor": "fbk-synthetic-old", "old_id": "synthetic-old",
            "entry_id": target,
        }]}), encoding="utf-8")
        (self.ledger / ".ai/feedback/render.json").write_text(json.dumps({
            "output": "audit/2026-09-21-pipeline-redesign/README.md",
            "history": "audit/2026-09-21-pipeline-redesign/history.md",
            "migration": "audit/2026-09-21-pipeline-redesign/migration.json",
        }), encoding="utf-8")
        return history

    def test_relocated_assets_and_alias_are_preserved(self):
        history = self.prepare_history()
        (self.ledger / ".ai/feedback/migration_allowlist.json").write_text("[]", encoding="utf-8")
        self.data["affected_assets"] = [
            NODE_ASSET, "audit/2026-09-21-pipeline-redesign/history.md",
            "feedback_ledger/migration_allowlist.json",
        ]
        self.write_draft(LEDGER_SPEC, self.data)
        self.seed_entry()
        self.cli("check", "--canonical", "--require-base")
        output = self.cli("render")
        self.assertIn('<a id="fbk-synthetic-old"></a>', output)
        self.assertIn(ENTRY_ID, output)
        (history / "history.md").unlink()
        decoy = self.code / "audit/2026-09-21-pipeline-redesign"
        decoy.mkdir(parents=True)
        (decoy / "history.md").write_text("wrong root", encoding="utf-8")
        self.assertIn("[L2]", self.cli("check", "--canonical", expected=4))

    def test_missing_migration_target_is_rejected(self):
        self.prepare_history("FBK-20260919-synthetic-missing")
        self.seed_entry()
        self.assertIn("移行先", self.cli("render", expected=4))
