"""停止理由があれば、その名前や原因に依らず受入ガードが赤になることを検査。"""

import unittest
from unittest.mock import patch

from tests.unit import test_agy_delegate_merge_guard as guard_module


class MergeGuardContractTests(unittest.TestCase):
    def make_guard(self):
        guard = guard_module.RuntimeMergeGuardTests("test_production_runtime_has_no_unverified_stop_reasons")
        self.addCleanup(guard.doCleanups)
        guard.setUp()
        return guard

    def test_stop_reason_without_unverified_suffix_remains_red(self):
        guard = self.make_guard()
        with patch("tests.unit.test_agy_delegate_merge_guard.verify_runtime",
                   return_value=["settings_layer_inventory_incomplete"]):
            with self.assertRaisesRegex(AssertionError, "Issue #607"):
                guard.test_production_runtime_has_no_unverified_stop_reasons()

    def test_production_reason_fails_the_guard(self):
        """baseline の無い環境では、差し替えない verify_runtime の理由でガードが赤になる。"""
        guard = self.make_guard()
        (guard.store / "baseline.json").unlink()
        with self.assertRaisesRegex(AssertionError, "Issue #607.*settings_baseline_missing"):
            guard.test_production_runtime_has_no_unverified_stop_reasons()
