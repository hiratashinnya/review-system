"""UT-TC-607-setup-04（setup apply は、保全した設定から W の管理形と baseline を作り、以後の run が動く）。UT-TD-607-setup の 2.。"""

import json
import os
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.settings_fixtures import global_document, write_settings
from tests.agy_delegate.setup_case import USER_PERMISSIONS, SetupCase, sha256

REAL_REPLACE = os.replace


class SetupApplyTest(SetupCase):
    def next_run(self):
        """前と違う会話 ID を返す依頼の run。"""
        return self.run_request(prompt=self.new_conversation_prompt())

    def test_user_settings_become_the_managed_form(self):
        """UT-TC-607-setup-04a: 何も無いマシンで、run lock の中で baseline、設定の順に書く。変えるのは permissions だけで、次の run がそのまま動く。"""
        original, backup, replaced = json.loads(self.global_file.read_bytes()), self.back_up(), []
        files, started = self.machine_files(), datetime.now(timezone.utc)

        def replace(source, target, **options):
            replaced.append((Path(target).name, self.is_held()))
            return REAL_REPLACE(source, target, **options)
        with patch("os.replace", side_effect=replace):
            report = self.apply(backup)
        self.assertEqual((report["reasons"], report["guidance"]), ([], []))
        self.assertEqual(replaced, [("baseline.json", True), ("settings.json", True)])
        applied, recorded = self.global_file.read_bytes(), self.baseline_file.read_bytes()
        self.assertEqual(self.machine_files(), files | {self.global_file: applied, self.baseline_file: recorded})
        self.assertEqual(self.write_root(), self.workspace)
        self.assertEqual(json.loads(applied) | {"permissions": None}, original | {"permissions": None})
        self.assertEqual((report["settings_sha256_before"], report["settings_sha256_after"]), (backup["sha256"], sha256(applied)))
        self.assertEqual(report["baseline"], json.loads(recorded))
        self.assert_times(started, report["baseline"]["recorded_utc"], report["applied_utc"])
        result = self.next_run()
        self.assertEqual((result.exit_code, result.settings_sha256_at_accept), (0, report["settings_sha256_after"]))

    def test_stopped_machine_is_recovered(self):
        """UT-TC-607-setup-04b: 適用の後に設定か層が変わって run が止まっても、保全からやり直せば、また動く。"""
        self.apply(self.back_up())
        without_credits = global_document(USER_PERMISSIONS)
        del without_credits["useG1Credits"]
        for name, change in (
                ("permissions-changed", lambda: write_settings(self.global_file, without_credits)),
                ("permissions-missing", lambda: self.machine.write_global(None)),
                ("permissions-malformed", lambda: self.machine.write_global("all")),
                ("other-member", lambda: self.machine.write_global(self.form(self.other), model="別のモデル")),
                ("project-layer", lambda: self.files["project"].write_bytes(b'{"grants":{"x":{"allow":[]},"permissions":{"deny":[]}}}')),
                ("shared-layer", self.files["shared"].unlink)):
            with self.subTest(change=name):
                change()
                self.assertEqual(self.next_run().exit_code, 1)
                self.assertEqual(self.apply(self.back_up())["reasons"], [])
                self.assertEqual(self.next_run().reasons, [])


if __name__ == "__main__":
    unittest.main()
