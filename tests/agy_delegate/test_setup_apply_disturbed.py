"""UT-TC-607-setup-07（setup apply の途中で設定が変わる・書けないとき、設定を壊さず、成功と報告しない）。UT-TD-607-setup の 2.。"""

import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.run_lock_case import REAL_FLOCK
from tests.agy_delegate.settings_fixtures import without_distro_environment
from tests.agy_delegate.setup_case import USER_PERMISSIONS, SetupCase, sha256

REAL_REPLACE = os.replace
DIFFERS, WRITE_FAILED = "settings_global_differs_from_backup", "settings_global_write_failed"


def intruding(name: str, action, *, replaced: bool = True):
    """name の file の置換を行った直後（replaced が偽なら、置換の代わり）に action を行う。"""
    def replace(source, target, **options):
        if replaced or Path(target).name != name:
            REAL_REPLACE(source, target, **options)
        if Path(target).name == name:
            action()
    return patch("os.replace", side_effect=replace)


def failed_replacement() -> None:
    raise OSError("private path")


class SetupApplyDisturbedTest(SetupCase):
    def setUp(self):
        super().setUp()
        self.original = self.global_file.read_bytes()
        self.backup = self.back_up()

    def assert_not_successful(self, report: dict, reason: str, settings: bytes) -> None:
        """baseline を書いた後の失敗。設定は settings のままで、報告は書いた baseline と前後の SHA-256 を示し、適用の時刻を持たない。"""
        self.assertEqual((report["reasons"], report["applied_utc"]), ([reason], None))
        self.assertEqual(self.global_file.read_bytes(), settings)
        self.assertEqual(report["baseline"], json.loads(self.baseline_file.read_bytes()))
        self.assertEqual((report["settings_sha256_before"], report["settings_sha256_after"]), (self.backup["sha256"], sha256(settings)))

    def test_change_just_before_the_lock_is_refused(self):
        """UT-TC-607-setup-07a: 照合は run lock の中で行う。lock を取る直前に終わった別の run の設定を、上書きしない。"""
        changed = []

        def flock(descriptor, operation):
            changed.append(self.machine.write_managed_global(self.other))
            return REAL_FLOCK(descriptor, operation)
        before = self.machine_files()
        with patch("fcntl.flock", side_effect=flock):
            report = self.apply(self.backup)
        self.assertEqual((report["reasons"], report["baseline"]), ([DIFFERS], None))
        self.assertEqual(self.machine_files(), before | {self.global_file: changed[-1]})

    def test_change_after_the_comparison_is_not_overwritten(self):
        """UT-TC-607-setup-07b: 照合の後、baseline を書く間に lock を取らない別のプログラムが global か層を変えたら、設定を書かない。"""
        project = self.files["project"]
        for reason, action in (
                ("settings_project_permissions_present", lambda: project.write_bytes(b'{"allow": ["read_file(C:/)"]}')),
                (DIFFERS, lambda: self.machine.write_global(USER_PERMISSIONS, model="並行"))):
            with self.subTest(reason=reason):
                original = project.read_bytes()
                with intruding("baseline.json", action):
                    report = self.apply(self.backup)
                project.write_bytes(original)
                self.assertIsNone(self.write_root())
                self.assert_not_successful(report, reason, self.global_file.read_bytes())

    def test_failed_write_keeps_the_settings(self):
        """UT-TC-607-setup-07c: baseline を書けなければ何も変えない。設定を書けなければ、設定は元のままで baseline は残る。直せば同じ保全物で適用できる。"""
        self.machine.record_baseline()
        with intruding("baseline.json", failed_replacement, replaced=False):
            self.assert_nothing_written({"settings_baseline_unwritable"}, self.apply, self.backup)
        with intruding("settings.json", failed_replacement, replaced=False):
            self.assert_not_successful(self.apply(self.backup), WRITE_FAILED, self.original)
        self.assertEqual(sorted(path.name for path in self.global_file.parent.iterdir()), ["settings.json"])
        with without_distro_environment():
            self.assertEqual(self.apply(self.backup)["reasons"], [WRITE_FAILED])
        self.assertEqual(self.global_file.read_bytes(), self.original)
        self.assertEqual(self.apply(self.backup)["reasons"], [])

    def test_change_after_the_write_is_not_reported_as_success(self):
        """UT-TC-607-setup-07d: 書いた直後に変わった permissions・ほかのメンバ・層は、それぞれの理由になる。設定は元へ戻さない。"""
        def member():
            self.machine.write_global(self.form(self.workspace), model="並行")
        for reason, action in (("settings_global_write_unverified", lambda: self.machine.write_global({"allow": []})),
                               ("settings_global_other_members_changed", member),
                               ("settings_shared_layer_changed", self.files["shared"].unlink)):
            with self.subTest(reason=reason):
                self.global_file.write_bytes(self.original)
                with intruding("settings.json", action):
                    report = self.apply(self.backup)
                self.assertNotEqual(self.global_file.read_bytes(), self.original)
                self.assert_not_successful(report, reason, self.global_file.read_bytes())


if __name__ == "__main__":
    unittest.main()
