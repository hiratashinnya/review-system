"""UT-TC-607-managed（置換と読み直し）: UT-TD-607-managed-21〜22。対象は agy_delegate.managed_switch。

I3 は run（switch_managed_permissions）と setup apply（write_managed_permissions）の両方の書込に掛かるので、どちらも試す。
os.replace と os.rename を module 属性で差し替える（呼出しの形の約束は UT-TD-607-managed の 2.）。共通の前提は switch_case.py。
"""

import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.global_settings_cases import file_state, stage_global
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.readback_cases import mismatched_readback_documents
from tests.agy_delegate.settings_fixtures import global_document, normalized_managed_form, settings_bytes, write_settings
from tests.agy_delegate.switch_case import MODULE, REAL_REPLACE, UNVERIFIED, SwitchCase

FUNCTIONS = ("switch_managed_permissions", "write_managed_permissions")


class ReplacementTest(SwitchCase):
    def setUp(self):
        super().setUp()
        for name in FUNCTIONS:
            require_attr(MODULE, name)

    def test_replacement_from_same_directory(self):
        """UT-TC-607-managed-21a: 書込も切替も、同じ directory の一時 file から置換し（inode が変わる）、一時 file を残さない。"""
        for name in FUNCTIONS:
            with self.subTest(function=name):
                write_settings(self.settings, global_document(self.form(self.other)))
                before, sources = self.settings.stat().st_ino, []

                def spy(source, target, *args, **kwargs):
                    sources.append(Path(source))
                    return REAL_REPLACE(source, target, *args, **kwargs)
                with patch("os.replace", side_effect=spy), patch("os.rename", side_effect=spy):
                    self.assertEqual(self.call(name), set())
                self.assertNotEqual(before, self.settings.stat().st_ino)
                self.assertTrue(sources)
                self.assertTrue(all(source.parent == self.settings.parent for source in sources))
                self.assertEqual(self.listing(), ["settings.json"])

    def test_failed_replacement_keeps_original(self):
        """UT-TC-607-managed-21b: 書込も切替も、置換が失敗したら例外を返し、元の bytes を保ち、一時 file を残さない（J13）。"""
        failing = OSError("injected")
        for name in FUNCTIONS:
            with self.subTest(function=name):
                raw = write_settings(self.settings, global_document(self.form(self.other)))
                with patch("os.replace", side_effect=failing), patch("os.rename", side_effect=failing):
                    with self.assertRaises((OSError, ValueError)):
                        self.call(name)
                self.assertEqual(self.settings.read_bytes(), raw)
                self.assertEqual(self.listing(), ["settings.json"])


class ReadBackTest(SwitchCase):
    def test_readback_mismatch_is_reported_and_not_reverted(self):
        """UT-TC-607-managed-22a: 別の P（既存・不在）の完全形、permissions の形や規則の差、読めない・解釈できない global は
        書込・切替とも write_unverified、観測した状態を保つ。"""
        for name in FUNCTIONS:
            require_attr(MODULE, name)
        valid = global_document(self.form(self.workspace))
        target = self.settings.with_name("real.json")
        write_settings(target, valid)
        cases = list(mismatched_readback_documents(self.main, self.base, self.workspace, self.other, valid))
        initial = settings_bytes(global_document(self.form(self.other)))
        for name in FUNCTIONS:
            for case, content in cases:
                with self.subTest(function=name, case=case):
                    stage_global(self.settings, initial, target)
                    self.assert_readback_after_replacement(name, content, target, {UNVERIFIED})

    def test_readback_accepts_equivalent_permission_sets(self):
        """UT-TC-607-managed-22b: W の群の並び・重複と空の ask の省略が同時にあっても、集合が同じなら成功。"""
        content = settings_bytes(global_document(normalized_managed_form(self.form(self.workspace))))
        target = self.settings.with_name("real.json")
        for name in FUNCTIONS:
            with self.subTest(function=name):
                write_settings(self.settings, global_document(self.form(self.other)))
                self.assert_readback_after_replacement(name, content, target, set())

    def assert_readback_after_replacement(self, name, content, target, expected):
        written = []
        target_before = file_state(target)

        def replace_then_damage(source, destination, *args, **kwargs):
            REAL_REPLACE(source, destination, *args, **kwargs)
            stage_global(Path(destination), content, target)
            written.append(file_state(self.settings))

        with patch("os.replace", side_effect=replace_then_damage), patch("os.rename", side_effect=replace_then_damage):
            reasons = self.call(name)
        self.assertEqual(written, [file_state(self.settings)])
        self.assertEqual(file_state(target), target_before)
        self.assertEqual(reasons, expected)


if __name__ == "__main__":
    unittest.main()
