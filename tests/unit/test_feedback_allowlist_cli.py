"""Validate the selected allowlist even when no narrative term matches."""

import json

from feedback_ledger.schema import LEDGER_SPEC
from feedback_ledger.tomlwrite import dumps
from tests.unit.feedback_external_fixture import ExternalCliFixture
from tests.unit.test_feedback_ledger import ENTRY_ID


class AllowlistCliTests(ExternalCliFixture):
    def location(self, external):
        if external:
            return self.ledger / ".ai/feedback/migration_allowlist.json"
        return self.code / "feedback_ledger/migration_allowlist.json"

    def entry_for(self, external):
        return (self.ledger if external else self.code) / ".ai/feedback/ledger" / self.entry.name

    def valid_exception(self):
        return dict(document_id=ENTRY_ID, rule="L4", term="おそらく",
                    value="おそらく合成データです。\n", reason="synthetic fixture")

    def check(self, external, expected=0):
        return self.cli("check", "--canonical", "--require-base",
                        external=external, expected=expected)

    def test_invalid_config_without_matching_terms(self):
        valid = self.valid_exception()
        invalid = (
            "{", "{}", '""', "null", "[1]", "[{}]",
            json.dumps([{**valid, "reason": ""}]),
            json.dumps([{**valid, "reason": "  "}]),
            json.dumps([{**valid, "rule": "L9"}]),
            json.dumps([{**valid, "reason": 123}]),
            json.dumps([valid, {**valid, "reason": ""}]),
        )
        for external in (False, True):
            path = self.location(external)
            entry = self.entry_for(external)
            for populated in (False, True):
                if populated:
                    entry.write_text(dumps(LEDGER_SPEC, self.data), encoding="utf-8")
                for value in invalid:
                    with self.subTest(external=external, populated=populated, value=value):
                        path.write_text(value, encoding="utf-8")
                        self.assertIn("invalid ledger allowlist", self.check(external, expected=4))
                for value in ("[]", json.dumps([valid])):
                    with self.subTest(external=external, populated=populated, valid=value):
                        path.write_text(value, encoding="utf-8")
                        self.check(external)
                path.unlink()
                self.check(external)

    def test_external_does_not_validate_unselected_public_file(self):
        self.location(False).write_text("{", encoding="utf-8")
        self.location(True).write_text("[]", encoding="utf-8")
        self.check(True)
        self.check(False, expected=4)

    def test_registration_diagnostics_and_selected_file(self):
        exception = self.valid_exception()
        self.data["narrative"]["owner_verbatim"] = exception["value"]
        for external in (False, True):
            with self.subTest(external=external):
                root = self.ledger if external else self.code
                draft = root / self.draft
                draft.write_text(dumps(LEDGER_SPEC, self.data), encoding="utf-8")
                path = self.location(external)
                output = self.cli("new-entry", "--from", self.draft,
                                  external=external, expected=4)
                self.assertIn("[L4]", output)
                self.assertIn(path.relative_to(root).as_posix(), output)
                other = self.location(not external).relative_to(
                    self.code if external else self.ledger
                ).as_posix()
                self.assertNotIn(other, output)
                self.assertFalse(self.entry_for(external).exists())
                path.write_text(json.dumps([exception]), encoding="utf-8")
                self.cli("new-entry", "--from", self.draft, external=external)
                self.check(external)
                path.unlink()

    def test_invalid_config_blocks_other_commands_before_writing(self):
        self.location(True).write_text("{}", encoding="utf-8")
        for command in (("status", "--now", "2026-09-19"), ("index",), ("render",),
                        ("new-entry", "--from", self.draft)):
            with self.subTest(command=command):
                self.assertIn("invalid ledger allowlist", self.cli(*command, expected=4))
        self.assertFalse(self.entry.exists())
