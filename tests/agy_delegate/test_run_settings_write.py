"""UT-TC-607-flow-04（設定の書込の失敗と、読み直しの不一致では、agy を起動しない）。UT-TD-607-flow の 2.。"""

import os
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.run_flow_case import RunFlowCase

REAL_REPLACE = os.replace
FAILED, UNVERIFIED = "settings_global_write_failed", "settings_global_write_unverified"


class SettingsWriteFailureTest(RunFlowCase):
    def setUp(self):
        super().setUp()
        self.original = self.machine.write_managed_global(self.other)

    def run_with_replacement(self, action):
        """global の置換のところで action を行う run の結果。ほかの置換（実行記録など）は変えない。"""
        def replace(source, target, **options):
            if Path(target) != self.global_file:
                return REAL_REPLACE(source, target, **options)
            return action(source, target, **options)
        with patch("os.replace", side_effect=replace):
            return self.run_request()

    def test_failed_replacement_keeps_the_settings_and_starts_no_agy(self):
        """UT-TC-607-flow-04a: 置換に失敗したら、元の設定のまま、版照会も起動せずに止まる。"""
        def failed(source, target, **options):
            raise OSError("private path")
        result = self.run_with_replacement(failed)
        self.assert_stopped(result, {FAILED}, os=1)
        self.assertEqual(self.global_file.read_bytes(), self.original)
        self.assert_recorded(result)

    def test_unverified_readback_starts_no_agy_and_is_not_restored(self):
        """UT-TC-607-flow-04b: 書いた後の読み直しが W の管理形と違えば止まり、設定を戻さない。次の run は分類で止まる。"""
        def replaced_and_changed(source, target, **options):
            REAL_REPLACE(source, target, **options)
            self.machine.write_global({"allow": []})
        result = self.run_with_replacement(replaced_and_changed)
        self.assert_stopped(result, {UNVERIFIED}, os=1)
        self.assert_recorded(result)
        self.assertIsNone(self.write_root())
        self.assertEqual(self.run_request().reasons, ["settings_global_unrecognized"])

    def test_requester_changed_during_the_helper_check_is_a_write_failure(self):
        """UT-TC-607-flow-04c: helper の照合の間に W が依頼元の条件を満たさなくなったら、設定を書かずに止まる。"""
        self.boundary.after["os"] = (self.workspace / ".git").unlink
        self.assert_stopped(self.run_request(), {FAILED}, os=1)
        self.assertEqual(self.global_file.read_bytes(), self.original)


if __name__ == "__main__":
    unittest.main()
