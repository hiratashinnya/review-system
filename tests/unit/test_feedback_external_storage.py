"""External ledger checkout boundary tests (synthetic data only)."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from feedback_ledger.allowlist import is_allowlisted
from feedback_ledger.paths_guard import FeedbackPathError
from feedback_ledger.storage_context import asset_root, external_root, use_external_storage


class ExternalStorageTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        self.code = root / "code"
        self.ledger = root / "ledger"
        for path in (self.code, self.ledger):
            path.mkdir()
            subprocess.run(["git", "init", "-q", str(path)], check=True)
        for name in ("ledger", "queue", "triage"):
            (self.ledger / ".ai" / "feedback" / name).mkdir(parents=True)

    def test_binding_and_reset(self):
        with use_external_storage(self.code, self.ledger) as root:
            self.assertEqual(root, self.ledger)
            self.assertEqual(asset_root(root), self.code)
            self.assertEqual(external_root(), self.ledger)
        self.assertIsNone(external_root())
        self.assertEqual(asset_root(self.ledger), self.ledger)

    def test_legacy_mode(self):
        with use_external_storage(self.code, None) as root:
            self.assertEqual(root, self.code)
            self.assertIsNone(external_root())

    def test_reject_code_root_and_nested_path(self):
        for path in (self.code, self.code / "nested", self.ledger / ".ai"):
            with self.subTest(path=path), self.assertRaises(FeedbackPathError):
                with use_external_storage(self.code, path):
                    self.fail("invalid checkout accepted")

    def test_reject_symlink(self):
        alias = self.ledger.parent / "alias"
        alias.symlink_to(self.ledger, target_is_directory=True)
        with self.assertRaises(FeedbackPathError):
            with use_external_storage(self.code, alias):
                self.fail("symlink accepted")

    def test_no_public_allowlist_fallback(self):
        from unittest.mock import patch
        from feedback_ledger.allowlist import AllowlistEntry
        entry = AllowlistEntry(document_id="FBK-20260101-example", rule="L4",
                               term="example", value="example", reason="fixture")
        with patch("feedback_ledger.allowlist.ALLOWLIST", (entry,)):
            self.assertIsNotNone(is_allowlisted(entry.document_id, "L4", "example", "example"))
            with use_external_storage(self.code, self.ledger):
                self.assertIsNone(is_allowlisted(entry.document_id, "L4", "example", "example"))

    def test_nested_operations_reuse_snapshot_and_revalidate_after_exit(self):
        from unittest.mock import patch
        from feedback_ledger import allowlist
        from feedback_ledger.store import load_store

        with use_external_storage(self.code, self.ledger):
            with patch.object(allowlist, "_read_selected_allowlist", wraps=allowlist._read_selected_allowlist) as reader:
                with allowlist.validated_allowlist():
                    load_store(self.ledger)
                    load_store(self.ledger)
                    self.assertEqual(reader.call_count, 1)
                load_store(self.ledger)
                self.assertEqual(reader.call_count, 2)

    def test_nested_external_root_does_not_reuse_legacy_snapshot(self):
        from unittest.mock import patch
        from feedback_ledger import allowlist
        from feedback_ledger.store import load_store

        config = self.ledger / ".ai/feedback/migration_allowlist.json"
        config.write_text("{}", encoding="utf-8")
        with patch.object(allowlist, "ALLOWLIST", ()):
            with allowlist.validated_allowlist():
                with use_external_storage(self.code, self.ledger):
                    with self.assertRaises(FeedbackPathError):
                        load_store(self.ledger)
                self.assertFalse(load_store(self.code).findings)
