"""Fresh-process regression of direct feedback ledger API consumers."""

import json
from pathlib import Path
import subprocess
import sys

from feedback_ledger.schema import LEDGER_SPEC, PROPOSAL_SPEC
from feedback_ledger.tomlwrite import dumps
from tests.unit.feedback_external_fixture import ExternalCliFixture
from tests.unit.test_feedback_ledger import ENTRY_ID, PROPOSAL_ID, proposal_data


PROBE = """
import sys
from pathlib import Path
import tomllib
from unittest import TestCase

root = Path.cwd()
sys.path.append(sys.argv[1])
invalid, populated = (arg == "1" for arg in sys.argv[2:4])
from feedback_ledger import allowlist
from feedback_ledger.model_normalize import normalize_document
from feedback_ledger.schema import LEDGER_SPEC
from feedback_ledger.store import load_store, load_draft, write_document
from feedback_ledger.store_load import load_store as direct_load
from adr.index import index
from karte.override_gate import require_ref
from karte.errors import KarteUsageError
from weekly_report.ledger_feedback import capture

assert Path(allowlist.__file__).parent == root / "feedback_ledger"
case = TestCase()
draft = next((root / "tmp/_feedback").glob("*.toml"))
raw = tomllib.loads(draft.read_text(encoding="utf-8"))
entry = root / ".ai/feedback/ledger" / (raw["id"] + ".toml")
before = entry.read_bytes() if entry.exists() else None
if invalid:
    for operation in (
        lambda: load_store(root), lambda: direct_load(root),
        lambda: normalize_document(LEDGER_SPEC, raw, "fixture"),
        lambda: load_draft(root, LEDGER_SPEC, draft),
        lambda: write_document(root, LEDGER_SPEC, raw),
        lambda: index(root / "adr-data", root),
    ):
        with case.assertRaisesRegex(ValueError, "invalid ledger allowlist"):
            operation()
    with case.assertRaisesRegex(KarteUsageError, "invalid ledger allowlist"):
        require_ref(root, raw["id"])
    result = capture(root)
    case.assertIsNone(result["rows"])
    case.assertIsNotNone(result["reason"])
    case.assertEqual(entry.read_bytes() if entry.exists() else None, before)
else:
    for loader in (load_store, direct_load):
        store = loader(root)
        case.assertFalse(store.findings)
        case.assertEqual(len(store.of("ledger")), int(populated))
    case.assertEqual(len(index(root / "adr-data", root)["nodes"]), 2 if populated else 0)
    if populated:
        require_ref(root, raw["id"])
    else:
        with case.assertRaises(KarteUsageError):
            require_ref(root, raw["id"])
    result = capture(root)
    case.assertIsNone(result["reason"])
    case.assertEqual(len(result["rows"]), int(populated))
"""


class AllowlistDirectApiTests(ExternalCliFixture):
    def probe(self, invalid, populated):
        root = Path(__file__).resolve().parents[2]
        result = subprocess.run(
            [sys.executable, "-B", "-c", PROBE, str(root), str(int(invalid)), str(int(populated))],
            cwd=self.code, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_legacy_consumers_reject_invalid_settings_even_without_terms(self):
        config = self.code / "feedback_ledger/migration_allowlist.json"
        draft = self.code / self.draft
        draft.write_text(dumps(LEDGER_SPEC, self.data), encoding="utf-8")
        valid = dict(document_id=ENTRY_ID, rule="L4", term="おそらく",
                     value="おそらく合成データです。\n", reason="synthetic fixture")
        for populated in (False, True):
            if populated:
                (self.code / ".ai/feedback/ledger" / self.entry.name).write_text(
                    dumps(LEDGER_SPEC, self.data), encoding="utf-8")
                (self.code / ".ai/feedback/queue" / (PROPOSAL_ID + ".toml")).write_text(
                    dumps(PROPOSAL_SPEC, proposal_data()), encoding="utf-8")
            for raw in ("{", "{}", json.dumps([{**valid, "reason": ""}])):
                with self.subTest(populated=populated, invalid=raw):
                    config.write_text(raw, encoding="utf-8")
                    self.probe(True, populated)
            for raw in ("[]", json.dumps([valid])):
                with self.subTest(populated=populated, valid=raw):
                    config.write_text(raw, encoding="utf-8")
                    self.probe(False, populated)
            config.unlink()
            self.probe(False, populated)
