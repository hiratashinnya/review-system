"""UT-TC-607-managed（置換と読み直し）: UT-TD-607-managed-21〜22。対象は agy_delegate.managed_switch。

os.replace と os.rename を module 属性で差し替える（呼出しの形の約束は UT-TD-607-managed の 2.）。共通の前提は switch_case.py。
"""

import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.global_settings_cases import file_state, invalid_global_cases, stage_global
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.permission_reason_cases import absent_or_empty_permissions
from tests.agy_delegate.settings_fixtures import global_document, settings_bytes, write_settings
from tests.agy_delegate.switch_case import MODULE, REAL_REPLACE, UNVERIFIED, SwitchCase


class ReplacementTest(SwitchCase):
    def test_replacement_from_same_directory(self):
        """UT-TC-607-managed-21a: 同じ directory の一時 file から置換し（inode が変わる）、一時 file を残さない。"""
        write_settings(self.settings, global_document(self.form(self.other)))
        before = self.settings.stat().st_ino
        sources = []

        def spy(source, target, *args, **kwargs):
            sources.append(Path(source))
            return REAL_REPLACE(source, target, *args, **kwargs)
        with patch("os.replace", side_effect=spy), patch("os.rename", side_effect=spy):
            self.assertEqual(self.call("switch_managed_permissions"), set())
        self.assertNotEqual(before, self.settings.stat().st_ino)
        self.assertTrue(sources)
        self.assertTrue(all(source.parent == self.settings.parent for source in sources))
        self.assertEqual(self.listing(), ["settings.json"])

    def test_failed_replacement_keeps_original(self):
        """UT-TC-607-managed-21b: 置換が失敗したら例外を返し、元の bytes を保ち、一時 file を残さない（J13）。"""
        raw = write_settings(self.settings, global_document(self.form(self.other)))
        failing = OSError("injected")
        with patch("os.replace", side_effect=failing), patch("os.rename", side_effect=failing):
            with self.assertRaises((OSError, ValueError)):
                self.call("switch_managed_permissions")
        self.assertEqual(self.settings.read_bytes(), raw)
        self.assertEqual(self.listing(), ["settings.json"])


class ReadBackTest(SwitchCase):
    def test_readback_mismatch_is_reported_and_not_reverted(self):
        """UT-TC-607-managed-22a: W の管理形と違う・重複キー・読めない読み直しは write_unverified、自動では戻さない。"""
        require_attr(MODULE, "write_managed_permissions")
        require_attr(MODULE, "switch_managed_permissions")
        valid = global_document(self.form(self.workspace))
        target = self.settings.with_name("real.json")
        write_settings(target, valid)
        cases = invalid_global_cases(valid)
        cases.update({name: settings_bytes(document) for name, document, _ in absent_or_empty_permissions()})
        extra = self.form(self.workspace)
        extra["allow"].append("command(regex:.*)")
        cases["extra"] = settings_bytes(global_document(extra))
        initial = settings_bytes(global_document(self.form(self.other)))
        for name in ("switch_managed_permissions", "write_managed_permissions"):
            for case, content in cases.items():
                with self.subTest(function=name, case=case):
                    stage_global(self.settings, initial, target)
                    self.assert_unverified_after_replacement(name, content, target)

    def assert_unverified_after_replacement(self, name, content, target):
        written = []
        target_before = file_state(target)

        def replace_then_damage(source, destination, *args, **kwargs):
            REAL_REPLACE(source, destination, *args, **kwargs)
            stage_global(Path(destination), content, target)
            written.append(file_state(self.settings))

        with patch("os.replace", side_effect=replace_then_damage), patch("os.rename", side_effect=replace_then_damage):
            self.assertEqual(self.call(name), {UNVERIFIED})
        self.assertEqual(written, [file_state(self.settings)])
        self.assertEqual(file_state(target), target_before)


if __name__ == "__main__":
    unittest.main()
