"""passwd に実行 UID の entry が無いとき: UT-TC-607-lock-05c と UT-TC-607-managed-38（F-607-135）。

置き場を決められない失敗も、run lock と baseline が約束した理由になる（UT-TD-607-lock の 1.、UT-TD-607-managed の 2.）。
"""

import unittest
from unittest.mock import patch

from tests.agy_delegate.baseline_case import MISSING, BaselineCase
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes
from tests.agy_delegate.run_lock_case import RunLockCase


def without_passwd_entry():
    """pwd.getpwuid を、実行 UID の entry が無いときと同じく KeyError にする。"""
    return patch("pwd.getpwuid", side_effect=KeyError("getpwuid(): uid not found"))


class RunLockWithoutPasswdEntryTest(RunLockCase):
    def test_unresolvable_home_is_not_busy(self):
        """UT-TC-607-lock-05c: 置き場を決められないなら、本体に入らず unavailable。"""
        with without_passwd_entry():
            self.assertEqual(self.refused_reason(), "agy_run_lock_unavailable")


class BaselineWithoutPasswdEntryTest(BaselineCase):
    def test_comparison_reports_missing_baseline(self):
        """UT-TC-607-managed-38a: 記録が在っても、置き場を決められなければ照合の理由は settings_baseline_missing だけ。"""
        self.record()
        with without_passwd_entry():
            self.assertEqual(self.reasons(), {MISSING})

    def test_record_fails_and_keeps_the_existing_record(self):
        """UT-TC-607-managed-38b: 記録は固定の識別子の ValueError で断り、既存の記録を変えない。"""
        self.record()
        before, record_baseline = file_state(self.baseline_file()), self.guarded_record_baseline()
        self.rewrite_global(model="更新")
        with without_passwd_entry(), no_child_processes(), self.assertRaises(ValueError) as caught:
            record_baseline(*self.paths())
        self.assertRegex(str(caught.exception), r"\A[a-z0-9_]+\Z")
        self.assertEqual(file_state(self.baseline_file()), before)


if __name__ == "__main__":
    unittest.main()
