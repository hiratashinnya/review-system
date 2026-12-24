"""version_contract の契約検査。"""

import json
import unittest

from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic


class VersionContractTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)

    def test_version_mismatch_prevents_prompt_and_verified_version_is_recorded(self):
        executable = self.fake.executable
        accepted = executable.read_text()
        for printed in ("print('9.9.9')", "print('1.4.8'); sys.exit(1)", "print('1.4.8'); print('warning', file=sys.stderr)"):
            with self.subTest(printed=printed):
                executable.write_text(accepted.replace("print('1.4.8')", printed))
                result = run_synthetic(self.fake.request())
                self.assertEqual(result.reasons, ["agy_version_unverified_or_mismatch"])
                self.assertFalse((self.fake.workspace / "launched.json").exists())
        executable.write_text(accepted)
        result = run_synthetic(self.fake.request())
        self.assertEqual(result.agy_version, "1.4.8")
        record = self.fake.workspace / "tmp/agy" / result.run_id / "result.json"
        self.assertEqual(json.loads(record.read_text())["agy_version"], "1.4.8")
