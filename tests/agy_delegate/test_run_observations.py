"""UT-TC-607-flow-02（Result と実行記録の観測の欄）。欄の意味は UT-TD-607-flow の 1.。"""

import os
import unittest
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path

import agy_delegate
from agy_delegate.native_paths import text_sha256
from tests.agy_delegate.run_flow_case import RUN_ATTEMPT, WORKSPACE_ATTEMPT, RunFlowCase

MOMENTS = ("accepted_utc", "lock_acquired_utc", "agy_started_utc", "agy_finished_utc", "finished_utc")
POINTS = ("accept", "launch", "exit")


class RunObservationTest(RunFlowCase):
    def test_successful_run_reports_every_observation(self):
        """UT-TC-607-flow-02a: 時刻の順、起動の数、lock の試行、設定と書込範囲の指紋を返し、同じ値を実行記録に残す。"""
        accepted = text_sha256(self.machine.write_managed_global(self.other).decode("utf-8"))
        result = self.run_request()
        moments = [datetime.fromisoformat(getattr(result, name)) for name in MOMENTS]
        self.assertEqual(moments, sorted(moments))
        self.assertEqual({moment.utcoffset() for moment in moments}, {timedelta(0)})
        self.assertEqual((result.agy_launches, result.agy_prompt_launches), (2, 1))
        self.assertEqual(result.lock_attempts, [WORKSPACE_ATTEMPT, RUN_ATTEMPT])
        current = text_sha256(self.global_file.read_text(encoding="utf-8"))
        self.assertEqual([getattr(result, f"settings_sha256_at_{point}") for point in POINTS], [accepted, current, current])
        self.assertEqual([getattr(result, f"write_root_sha256_at_{point}") for point in POINTS],
                         [text_sha256(str(root)) for root in (self.other, self.workspace, self.workspace)])
        package = Path(os.path.realpath(agy_delegate.__file__)).parent
        self.assertEqual(result.wrapper_root_sha256, text_sha256(str(package)))
        self.assertEqual((result.guidance, result.agy_version), ([], "1.4.8"))
        self.assert_recorded(result)

    def test_settings_changed_by_agy_show_in_the_exit_observation(self):
        """UT-TC-607-flow-02b: agy の終了直後の値を記録する。設定が変わっていても、その run は止めず、次の run が分類で止まる。"""
        self.boundary.after["model"] = lambda: self.machine.write_global({"allow": []})
        result = self.run_request()
        self.assertEqual((result.exit_code, result.write_root_sha256_at_exit), (0, None))
        self.assertEqual(result.settings_sha256_at_exit, text_sha256(self.global_file.read_text(encoding="utf-8")))
        self.assertNotEqual(result.settings_sha256_at_exit, result.settings_sha256_at_launch)
        self.assertEqual(self.run_request().reasons, ["settings_global_unrecognized"])

    def test_run_stopped_before_the_locks_reports_its_own_times_only(self):
        """UT-TC-607-flow-02c: 事前検査で止まった run は、受付と終了の時刻だけを持ち、lock を試みず、設定も読まない。"""
        observed = asdict(self.run_request(prompt=""))
        self.assertEqual(observed["reasons"], ["prompt_empty"])
        self.assertLessEqual(observed["accepted_utc"], observed["finished_utc"])
        self.assertEqual([observed[name] for name in MOMENTS[1:4]], [None] * 3)
        self.assertEqual([observed[f"settings_sha256_at_{point}"] for point in POINTS], [None] * 3)
        self.assertEqual((observed["lock_attempts"], observed["agy_launches"]), ([], 0))
        self.assert_no_record()


if __name__ == "__main__":
    unittest.main()
