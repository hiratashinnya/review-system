"""Synthetic two-checkout fixture for external ledger CLI tests."""

import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from feedback_ledger.schema import LEDGER_SPEC, PROPOSAL_SPEC
from tests.feedback_environment import isolate_feedback_environment
from feedback_ledger.tomlwrite import dumps
from tests.unit.test_feedback_ledger import ENTRY_ID, ISSUE_ASSET, NODE_ASSET, ledger_data


class ExternalCliFixture(unittest.TestCase):
    def setUp(self):
        isolate_feedback_environment(self.addCleanup)
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        self.code = root / "code"
        self.ledger = root / "ledger"
        for path in (self.code, self.ledger):
            path.mkdir()
            self.git(path, "init", "-q", "-b", "main")
            self.git(path, "config", "user.email", "fixture@example.invalid")
            self.git(path, "config", "user.name", "Fixture")
        source = Path(__file__).resolve().parents[2]
        shutil.copytree(source / "feedback_ledger", self.code / "feedback_ledger",
                        ignore=shutil.ignore_patterns("migration_allowlist.json", "__pycache__"))
        (self.code / "doc-system-v2").mkdir()
        shutil.copyfile(source / "doc-system-v2/slugify.py", self.code / "doc-system-v2/slugify.py")
        (self.code / "docs").mkdir()
        for relative in (NODE_ASSET, ISSUE_ASSET):
            (self.code / relative).write_text("synthetic asset\n", encoding="utf-8")
        for root in (self.code, self.ledger):
            for name in ("ledger", "queue", "triage"):
                (root / ".ai/feedback" / name).mkdir(parents=True)
            (root / "tmp/_feedback").mkdir(parents=True)
            self.commit(root)
        self.entry = self.ledger / ".ai/feedback/ledger" / (ENTRY_ID + ".toml")
        self.data = ledger_data()
        self.draft = self.write_draft(LEDGER_SPEC, self.data)

    def git(self, root, *args):
        result = subprocess.run(["git", *args], cwd=root, text=True,
                                capture_output=True, check=True)
        return result.stdout

    def commit(self, root):
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "fixture", "--allow-empty")

    def write_draft(self, spec, data):
        relative = Path("tmp/_feedback") / (data["id"] + ".toml")
        (self.ledger / relative).write_text(dumps(spec, data), encoding="utf-8")
        return relative.as_posix()

    def cli(self, *args, expected=0, ledger=None, external=True):
        command = [sys.executable, "-B", "-m", "feedback_ledger", "--root", str(self.code)]
        if external:
            command += ["--ledger-root", str(self.ledger if ledger is None else ledger)]
        result = subprocess.run(command + list(args), cwd=self.code, text=True,
                                capture_output=True, check=False)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, output)
        return output

    def seed_entry(self):
        self.cli("new-entry", "--from", self.draft)
        self.assertTrue(self.entry.is_file())
