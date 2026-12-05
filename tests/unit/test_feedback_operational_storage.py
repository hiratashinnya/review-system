"""Operational selection tests using only synthetic checkouts."""

import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from feedback_ledger.operational_storage import (
    PRIVATE_ORIGIN, ROOT_ENV, REQUIRED_MARKER, StorageConfigurationError, operational_storage,
)
from tests.unit.feedback_external_fixture import ExternalCliFixture


class OperationalStorageTests(ExternalCliFixture):
    def setUp(self):
        super().setUp()
        self.git(self.ledger, "remote", "add", "origin", f"https://github.com/{PRIVATE_ORIGIN}.git")
        environment = patch.dict(os.environ, {ROOT_ENV: str(self.ledger)})
        environment.start()
        self.addCleanup(environment.stop)

    def test_configured_cli_and_consumers_use_external_storage(self):
        self.seed_entry()
        self.assertIn("total=1", self.cli("status", external=False))
        probe = """
import sys
from pathlib import Path
sys.path.append(sys.argv[1])
from adr.index import index
from karte.override_gate import require_ref
from weekly_report.ledger_feedback import capture
root = Path.cwd()
require_ref(root, sys.argv[2])
assert len(index(root / "adr-data", root)["nodes"]) == 1
assert capture(root)["rows"] == []
"""
        result = subprocess.run(
            [sys.executable, "-B", "-c", probe, str(Path(__file__).resolve().parents[2]),
             self.data["id"]], cwd=self.code, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.code / ".ai/feedback/ledger" / self.entry.name).exists())

    def test_missing_binding_with_cutover_marker_is_rejected(self):
        (self.code / REQUIRED_MARKER).write_text("required\n", encoding="utf-8")
        os.environ.pop(ROOT_ENV)
        self.assertIn(ROOT_ENV, self.cli("status", external=False, expected=4))
        self.assertIn(ROOT_ENV, self.cli("new-entry", "--from", self.draft,
                                         external=False, expected=4))

    def test_direct_public_store_and_write_are_rejected(self):
        from feedback_ledger.paths_guard import FeedbackPathError
        from feedback_ledger.schema import LEDGER_SPEC
        from feedback_ledger.store import load_store, write_document

        (self.code / REQUIRED_MARKER).write_text("required\n", encoding="utf-8")
        with self.assertRaises(FeedbackPathError):
            load_store(self.code)
        with self.assertRaises(FeedbackPathError):
            write_document(self.code, LEDGER_SPEC, self.data)
        self.assertFalse((self.code / ".ai/feedback/ledger" / self.entry.name).exists())

    def test_wrong_push_url_and_empty_configuration_are_rejected(self):
        self.git(self.ledger, "remote", "set-url", "--push", "origin",
                 "https://github.com/example/public.git")
        self.assertIn("approved repository", self.cli("status", external=False, expected=4))
        os.environ[ROOT_ENV] = ""
        self.assertIn("is empty", self.cli("status", external=False, expected=4))

    def test_explicit_conflict_and_missing_origin_fail_closed(self):
        with self.assertRaises(StorageConfigurationError):
            with operational_storage(self.code, self.code):
                self.fail("accepted conflicting configuration")
        self.git(self.ledger, "remote", "remove", "origin")
        with self.assertRaises(StorageConfigurationError):
            with operational_storage(self.code):
                self.fail("accepted missing origin")
