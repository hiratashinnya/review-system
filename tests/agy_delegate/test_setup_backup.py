"""UT-TC-607-setup-01（setup backup は、今の設定を新しい private な file へ写し、設定を変えない）。UT-TD-607-setup の 2.。"""

import os
import stat
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.file_open_moments import opens_of
from tests.agy_delegate.global_settings_cases import UNREADABLE_CASES, file_state, stage_global
from tests.agy_delegate.setup_case import USER_PERMISSIONS, SetupCase, sha256


class SetupBackupTest(SetupCase):
    def test_settings_are_copied_to_a_new_private_file(self):
        """UT-TC-607-setup-01a: umask に依らず 0700 の directory の 0600 の file に、解釈せず同じ bytes を写す。増えるのはその file だけ。"""
        self.addCleanup(os.umask, os.umask(0))
        for name, raw in (("user", self.global_file.read_bytes()), ("not-json", b"\xff{ not json\r\n")):
            with self.subTest(settings=name):
                self.global_file.write_bytes(raw)
                settings, files, started = file_state(self.global_file), self.machine_files(), datetime.now(timezone.utc)
                report = self.back_up()
                path = Path(report["backup_path"])
                self.assertEqual((path.parent, report["sha256"]), (self.backup_dir, sha256(raw)))
                self.assertEqual(self.machine_files(), files | {path: raw})
                self.assertEqual(file_state(self.global_file), settings)
                self.assertEqual([stat.S_IMODE(entry.stat().st_mode) for entry in (path, path.parent)], [0o600, 0o700])
                self.assert_times(started, report["created_utc"])

    def test_existing_backup_is_never_overwritten(self):
        """UT-TC-607-setup-01b: file の名前は created_utc で決まる。同じ名前の file が在れば変えずに断り、日時が進めば別の file に写す。"""
        clock = "agy_delegate.setup_backup.utc_now"
        original = self.global_file.read_bytes()
        with patch(clock, return_value="2026-12-24T01:02:03.000004+00:00"):
            first = self.back_up()
            changed = self.machine.write_global(USER_PERMISSIONS, model="変えた後")
            self.assert_nothing_written({"settings_backup_exists"}, self.setup_command, "backup")
        with patch(clock, return_value="2026-12-24T01:02:03.000005+00:00"):
            second = self.back_up()
        self.assertEqual(first["created_utc"], "2026-12-24T01:02:03.000004+00:00")
        self.assertEqual({str(path): path.read_bytes() for path in self.backup_dir.iterdir()},
                         {first["backup_path"]: original, second["backup_path"]: changed})
        self.assertEqual([Path(report["backup_path"]).name for report in (first, second)],
                         ["settings-20261224T010203000004Z.json", "settings-20261224T010203000005Z.json"])

    def test_reported_sha256_is_that_of_the_backup(self):
        """UT-TC-607-setup-01d: 設定を開くどの回の直前に別のプログラムが設定を変えても、報告する SHA-256 は、写した file の bytes のもの。"""
        original = self.global_file.read_bytes()
        with opens_of(self.global_file) as undisturbed:
            self.back_up()
        for moment in range(1, len(undisturbed) + 1):
            with self.subTest(moment=moment):
                self.global_file.write_bytes(original)
                with opens_of(self.global_file, moment, lambda: self.machine.write_global(USER_PERMISSIONS, model="並行")):
                    report = self.setup_command("backup")
                if not report["reasons"]:
                    self.assertEqual(report["sha256"], sha256(Path(report["backup_path"]).read_bytes()))

    def test_unreadable_settings_are_refused_before_anything_is_created(self):
        """UT-TC-607-setup-01c: 設定が無い・directory・symlink なら、置き場も作らずに断る。"""
        for case in UNREADABLE_CASES:
            with self.subTest(settings=case):
                stage_global(self.global_file, case, self.files["project"])
                self.assert_nothing_written({"settings_global_unreadable_or_invalid"}, self.setup_command, "backup")
                self.assertFalse((self.home / ".local").exists())


if __name__ == "__main__":
    unittest.main()
