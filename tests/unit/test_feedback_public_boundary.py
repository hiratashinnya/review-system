"""Check the public path guard before push, including intermediate commits."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from feedback_ledger.public_boundary import (
    PublicBoundaryError, check_outgoing, check_public_tree, guard_managed_push, protected_path,
)


class PublicBoundaryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Fixture")
        self.git("commit", "-qm", "base", "--allow-empty")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True,
                              text=True, check=True).stdout

    def commit_file(self, path):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("synthetic\n", encoding="utf-8")
        self.git("add", "--", path)
        self.git("commit", "-qm", "fixture")

    def test_clean_and_protected_paths(self):
        self.commit_file("docs/ordinary.md")
        check_outgoing(self.root, self.base)
        for path in (".ai/feedback/ledger/entry.toml", ".ai/feedback/queue/example",
                     "feedback_ledger/migration_allowlist.json",
                     "audit/2026-09-21-pipeline-redesign/history.md", "other/FBK-example.toml"):
            self.assertTrue(protected_path(path))
        self.assertFalse(protected_path("feedback_ledger/README.md"))
        self.assertFalse(protected_path(".ai/schema/feedback-ledger-v1.json"))

    def test_intermediate_add_then_remove_still_rejected(self):
        path = ".ai/feedback/ledger/FBK-example.toml"
        self.commit_file(path)
        self.git("rm", "--", path)
        self.git("commit", "-qm", "remove")
        with self.assertRaises(PublicBoundaryError):
            check_outgoing(self.root, self.base)
        with self.assertRaises(PublicBoundaryError):
            check_outgoing(self.root, "missing-base")

    def test_removal_only_is_allowed(self):
        path = ".ai/feedback/ledger/FBK-example.toml"
        self.commit_file(path)
        base = self.git("rev-parse", "HEAD").strip()
        self.git("rm", "--", path)
        self.git("commit", "-qm", "remove")
        check_outgoing(self.root, base)

    def test_cutover_rejects_protected_files_even_in_base(self):
        self.commit_file('.ai/feedback/ledger/FBK-example.toml')
        self.commit_file('.ai/feedback-external-required')
        with self.assertRaises(PublicBoundaryError):
            check_public_tree(self.root)
        self.git('rm', '--', '.ai/feedback/ledger/FBK-example.toml')
        self.git('commit', '-qm', 'remove private data')
        check_public_tree(self.root)

    def test_managed_public_push_rejects_new_ledger_data(self):
        self.git("remote", "add", "origin", "https://github.com/hiratashinnya/review-system.git")
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        guard_managed_push(self.root)
        self.commit_file(".ai/feedback/queue/FBP-example.toml")
        with self.assertRaises(PublicBoundaryError):
            guard_managed_push(self.root)
