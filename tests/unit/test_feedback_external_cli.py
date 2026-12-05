"""Exercise independent storage through fresh CLI processes."""

import json

from feedback_ledger.schema import LEDGER_SPEC
from feedback_ledger.tomlwrite import dumps
from tests.unit.feedback_external_fixture import ExternalCliFixture
from tests.unit.test_feedback_ledger import ENTRY_ID, NODE_ASSET


class ExternalCliTests(ExternalCliFixture):
    def test_write_check_status_and_render_without_code_allowlist(self):
        self.assertFalse((self.code / "feedback_ledger/migration_allowlist.json").exists())
        self.seed_entry()
        self.assertEqual(self.entry.read_text(encoding="utf-8"), dumps(LEDGER_SPEC, self.data))
        self.assertFalse((self.code / ".ai/feedback/ledger" / self.entry.name).exists())
        self.assertEqual(self.git(self.code, "status", "--porcelain"), "")
        self.cli("check", "--canonical", "--require-base")
        self.assertIn(ENTRY_ID, self.cli("status", "--now", "2026-09-19"))
        self.assertIn(ENTRY_ID, self.cli("render"))
        self.assertIn("total=0", self.cli("status", "--now", "2026-09-19", external=False))

    def test_asset_must_exist_in_code_not_ledger(self):
        (self.code / NODE_ASSET).unlink()
        asset = self.ledger / NODE_ASSET
        asset.parent.mkdir()
        asset.write_text("wrong root", encoding="utf-8")
        self.assertIn("[L2]", self.cli("new-entry", "--from", self.draft, expected=4))
        self.assertFalse(self.entry.exists())

    def test_external_allowlist_exact_match(self):
        verbatim = "おそらく合成データです。\n"
        self.data["narrative"]["owner_verbatim"] = verbatim
        self.write_draft(LEDGER_SPEC, self.data)
        self.assertIn("[L4]", self.cli("new-entry", "--from", self.draft, expected=4))
        allowlist = self.ledger / ".ai/feedback/migration_allowlist.json"
        entry = dict(document_id=ENTRY_ID, rule="L4", term="おそらく",
                     value=verbatim, reason="synthetic fixture")
        allowlist.write_text(json.dumps([entry], ensure_ascii=False), encoding="utf-8")
        self.seed_entry()
        self.cli("check", "--canonical", "--require-base")
        self.data["narrative"]["owner_verbatim"] += "変更。\n"
        self.entry.write_text(dumps(LEDGER_SPEC, self.data), encoding="utf-8")
        self.assertIn("[L4]", self.cli("check", "--canonical", expected=4))

    def test_render_reads_external_history(self):
        self.seed_entry()
        base = self.ledger / ".ai/feedback"
        (base / "history.md").write_text("synthetic history", encoding="utf-8")
        (base / "migration.json").write_text(json.dumps({"items": []}), encoding="utf-8")
        (base / "render.json").write_text(json.dumps({
            "output": ".ai/feedback/view.md",
            "history": ".ai/feedback/history.md",
            "migration": ".ai/feedback/migration.json",
        }), encoding="utf-8")
        output = self.cli("render")
        self.assertIn("(history.md)", output)
        self.assertIn("(migration.json)", output)
        self.assertIn(ENTRY_ID, output)

    def test_linked_code_worktree_is_rejected(self):
        linked = self.code.parent / "linked"
        self.git(self.code, "worktree", "add", "-qb", "linked", str(linked))
        self.assertIn("cannot share", self.cli("status", expected=4, ledger=linked))
