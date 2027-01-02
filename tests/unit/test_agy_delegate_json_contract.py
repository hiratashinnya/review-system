"""拒否の上書き、非標準 JSON、許可設定の曖昧性を拒否する。"""

import json
import unittest
from dataclasses import replace

from agy_delegate.results import normalize
from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic, synthetic_success


class JsonContractTests(unittest.TestCase):
    def test_duplicate_denial_cannot_be_hidden_by_empty_value(self):
        payload = json.dumps(synthetic_success())
        payload = payload.replace('"denied_actions": []',
                                  '"denied_actions": ["denied"], "denied_actions": []')
        result = normalize("run", payload, "", 0)
        self.assertEqual(result.classification, "failed")
        self.assertIn("json_invalid", result.reasons)
        self.assertNotEqual(result.exit_code, 0)

    def test_nested_duplicates_deep_nesting_and_nonstandard_numbers_fail(self):
        for value in ('[{"action": "deny", "action": "allow"}]', "[" * 100000 + "]" * 100000, '[NaN]', '[Infinity]'):
            payload = json.dumps(synthetic_success()).replace('"denied_actions": []',
                                                               '"denied_actions": ' + value)
            with self.subTest(value=value[:40]):
                self.assertIn("json_invalid", normalize("run", payload, "", 0).reasons)

    def test_duplicate_permission_layers_or_groups_never_launch(self):
        fake = FakeWorkspace()
        self.addCleanup(fake.close)
        global_file = fake.machine.layers["global"]
        settings = json.dumps(json.loads(global_file.read_text()))
        permissions = json.dumps(json.loads(settings)["permissions"])
        for malformed in (settings[:-1] + ', "permissions": ' + permissions + '}',
                          settings.replace('"ask": []', '"ask": ["unsafe"], "ask": []')):
            self.assertEqual(json.loads(malformed), json.loads(settings))
            global_file.write_text(malformed)
            result = run_synthetic(fake.request())
            self.assertEqual(result.reasons, ["settings_global_unreadable_or_invalid"])
            self.assertFalse((fake.workspace / "launched.json").exists())

    def test_duplicate_output_from_fake_process_is_failed(self):
        fake = FakeWorkspace()
        self.addCleanup(fake.close)
        output = json.dumps(synthetic_success()).replace('"status": "SUCCESS"',
                                                       '"status": "ERROR", "status": "SUCCESS"')
        request = replace(fake.request(), prompt=json.dumps({"stdout": output}))
        result = run_synthetic(request)
        self.assertIn("json_invalid", result.reasons)
        self.assertNotEqual(result.exit_code, 0)


if __name__ == "__main__":
    unittest.main()
