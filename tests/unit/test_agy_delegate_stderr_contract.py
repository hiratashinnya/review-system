"""stderr_contract の契約検査。"""

import json
import unittest

from agy_delegate.results import normalize
from tests.unit.agy_delegate_fixtures import synthetic_success


class StderrContractTests(unittest.TestCase):
    def test_unknown_stderr_stops_without_unmeasured_d0_classification(self):
        for text in ("authentication", "unauthorized", "security denied", "private warning"):
            result = normalize("run", json.dumps(synthetic_success()), text, 0)
            self.assertEqual(result.classification, "failed")
            self.assertEqual(result.reasons, ["stderr_unrecognized"])
            self.assertEqual(result.stderr_length, len(text))
