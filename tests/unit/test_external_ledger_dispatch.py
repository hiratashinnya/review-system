"""Native phase dispatch consumes separately committed ledger references."""

import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from codex_worktree_exec.external_ledger_snapshot import verify_ledger_snapshot
from feedback_ledger.cli import main as ledger_main
from feedback_ledger.operational_storage import PRIVATE_ORIGIN, ROOT_ENV
from feedback_ledger.schema import LEDGER_SPEC
from feedback_ledger.slugify_ref import slugify_topic
from feedback_ledger.tomlwrite import dumps
from issue_envelope.schema import SPECS
from issue_start.gate_support import IssueStartError
from tests.feedback_isolation import create_decoy
from tests.unit import test_phase_dispatch_binding as phase_fixture
from tests.unit.codex_worktree_exec_support import git
from tests.unit.test_feedback_ledger import ledger_data


class ExternalLedgerDispatchTests(unittest.TestCase):
    def setUp(self):
        self.fixture = phase_fixture.PhaseDispatchBindingTests()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.ledger = Path(temp.name).resolve()
        create_decoy(self.ledger)
        git(self.ledger, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.entry = next((self.ledger / ".ai/feedback/ledger").glob("*.toml"))
        self.enterContext(patch.dict(os.environ, {ROOT_ENV: str(self.ledger)}))
        self.bind_reference(self.entry.stem)

    def bind_reference(self, identifier):
        case = self.fixture
        data, path, _ = case.documents["ChangePlan"]
        data["owner_decisions"] = [identifier]
        plan = case.root / path
        plan.write_text(dumps(SPECS["ChangePlan"], data), encoding="utf-8")
        digest = hashlib.sha256(plan.read_bytes()).hexdigest()
        case.binding["artifact_digest"] = case.reviews[1]["artifact_digest"] = digest
        design, relative, _ = case.documents["TestDesign"]
        design["input_digest"] = digest
        target = case.root / relative
        target.write_text(dumps(SPECS["TestDesign"], design), encoding="utf-8")
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        case.reviews[2]["artifact_digest"] = digest
        case.binding["expected"]["test_design"]["artifact_digest"] = digest
        git(case.root, "add", path, relative)
        git(case.root, "commit", "-qm", "bind synthetic ledger decision")

    def test_native_dispatch_accepts_committed_external_reference(self):
        self.fixture.validate()
        self.bind_reference("FBK-20260919-synthetic-missing")
        with self.assertRaisesRegex(IssueStartError, "repository artifact"):
            self.fixture.validate()

    def test_dirty_deleted_or_extra_ledger_input_is_rejected(self):
        original = self.entry.read_bytes()
        self.entry.write_bytes(original + b"\n")
        with self.assertRaisesRegex(IssueStartError, "uncommitted"):
            self.fixture.validate()
        self.entry.unlink()
        with self.assertRaisesRegex(IssueStartError, "input paths"):
            self.fixture.validate()
        self.entry.write_bytes(original)
        extra = self.entry.with_name("FBK-20260919-extra.toml")
        extra.write_bytes(original)
        with self.assertRaisesRegex(IssueStartError, "input paths"):
            self.fixture.validate()
        extra.unlink()
        self.fixture.validate()

    def test_dirty_config_and_wrong_root_rejected(self):
        config = self.ledger / ".ai/feedback/migration_allowlist.json"
        config.write_text("[ ]\n", encoding="utf-8")
        with self.assertRaisesRegex(IssueStartError, "uncommitted"):
            self.fixture.validate()
        git(self.ledger, "add", str(config))
        git(self.ledger, "commit", "-qm", "local config change")
        self.fixture.validate()
        git(self.ledger, "remote", "set-url", "origin", "https://github.com/example/wrong.git")
        with self.assertRaisesRegex(IssueStartError, "approved repository"):
            self.fixture.validate()
        git(self.ledger, "remote", "set-url", "origin", f"https://github.com/{PRIVATE_ORIGIN}.git")
        with patch.dict(os.environ, {ROOT_ENV: str(self.fixture.root)}):
            with self.assertRaisesRegex(IssueStartError, "disjoint"):
                self.fixture.validate()

    def test_local_decision_commit_does_not_require_remote_integration(self):
        old_oid, _ = verify_ledger_snapshot(self.ledger)
        data = ledger_data(topic="Synthetic local decision", affected_assets=[".codex/config.toml"])
        data["id"] = f'FBK-{data["occurred_at"]:%Y%m%d}-{slugify_topic(data["topic"])}'
        draft = self.ledger / "tmp/_feedback" / (data["id"] + ".toml")
        draft.parent.mkdir(parents=True)
        draft.write_text(dumps(LEDGER_SPEC, data), encoding="utf-8")
        self.assertEqual(ledger_main(["--root", str(self.fixture.root), "new-entry",
                                      "--from", str(draft)]), 0)
        with self.assertRaisesRegex(IssueStartError, "input paths"):
            self.fixture.validate()
        target = self.ledger / ".ai/feedback/ledger" / draft.name
        git(self.ledger, "add", str(target))
        git(self.ledger, "commit", "-qm", "local synthetic decision")
        self.assertEqual(git(self.ledger, "rev-parse", "refs/remotes/origin/main"), old_oid)
        with self.assertRaisesRegex(ValueError, "HEAD changed"):
            verify_ledger_snapshot(self.ledger, old_oid)
        self.fixture.validate()  # Existing plan does not reference the new decision.
        self.bind_reference(data["id"])
        self.fixture.validate()  # New decision is usable before push or merge.
        git(self.ledger, "update-ref", "-d", "refs/remotes/origin/main")
        self.fixture.validate()
