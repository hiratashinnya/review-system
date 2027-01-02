"""passwd に実行 UID の entry が無いとき: UT-TC-607-lock-05c と UT-TC-607-managed-38（F-607-135・138）。

置き場を決められない失敗も、run lock と baseline が約束した理由になる（UT-TD-607-lock の 1.、UT-TD-607-managed の 2.）。
HOME も無ければ symlink の実行ファイルを調べられないが、これも例外でなく固定の理由になる（UT-TD-607-managed の 11.）。
"""

import os
import unittest
from unittest.mock import patch

from tests.agy_delegate.baseline_case import MISSING, BaselineCase
from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes, require_module
from tests.agy_delegate.private_home import PrivateHomeCase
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


class SettingsSourcesWithoutHomeTest(PrivateHomeCase):
    def test_only_the_symlinked_executable_needs_the_home(self):
        """UT-TC-607-managed-38c: HOME も無ければ symlink の実行ファイルは固定の理由。symlink でなければ今までどおり。"""
        executable, alias = self.home / "Users/u/AppData/Local/agy/bin/agy.exe", self.home / ".local/bin/agy"
        for path in (executable, alias):
            path.parent.mkdir(parents=True)
        executable.touch()
        alias.symlink_to(executable)
        sources = require_module("agy_delegate.settings_sources")
        with without_passwd_entry(), patch.dict(os.environ):
            del os.environ["HOME"]
            linked, direct = map(sources.resolve_candidate_sources, (alias, executable))
        self.assertEqual(linked.reasons, (*sources.UNVERIFIED, "settings_executable_home_unavailable"))
        self.assertEqual(linked.layers, ())
        self.assertEqual(direct.reasons, sources.UNVERIFIED)
        self.assertEqual(len(direct.layers), 4)


if __name__ == "__main__":
    unittest.main()
