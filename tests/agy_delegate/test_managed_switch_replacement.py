"""UT-TC-607-managed（置換と読み直し）: UT-TD-607-managed-21〜22。対象は agy_delegate.managed_switch。

os.replace と os.rename を module 属性で差し替える（呼出しの形の約束は UT-TD-607-managed の 2.）。共通の前提は switch_case.py。
"""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.settings_fixtures import global_document, write_settings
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
        """UT-TC-607-managed-21b: 置換に失敗したら元の bytes が残り、一時 file を残さない（例外か理由で返す）。"""
        raw = write_settings(self.settings, global_document(self.form(self.other)))
        failing = OSError("injected")
        with patch("os.replace", side_effect=failing), patch("os.rename", side_effect=failing):
            try:
                self.assertTrue(self.call("switch_managed_permissions"))
            except (OSError, ValueError):
                pass
        self.assertEqual(self.settings.read_bytes(), raw)
        self.assertEqual(self.listing(), ["settings.json"])


class ReadBackTest(SwitchCase):
    def corrupting(self, source, target, *args, **kwargs):
        REAL_REPLACE(source, target, *args, **kwargs)
        document = json.loads(Path(target).read_text(encoding="utf-8"))
        document["permissions"]["allow"].append("command(regex:.*)")
        Path(target).write_text(json.dumps(document), encoding="utf-8")

    def test_readback_mismatch_is_reported_and_not_reverted(self):
        """UT-TC-607-managed-22a: 読み直しが W の管理形と違えば settings_global_write_unverified、自動では戻さない。"""
        for name in ("switch_managed_permissions", "write_managed_permissions"):
            require_attr(MODULE, name)
            with self.subTest(function=name):
                write_settings(self.settings, global_document(self.form(self.other)))
                with patch("os.replace", side_effect=self.corrupting), \
                        patch("os.rename", side_effect=self.corrupting):
                    self.assertEqual(self.call(name), {UNVERIFIED})
                self.assertIn("command(regex:.*)", self.loaded()["permissions"]["allow"])


if __name__ == "__main__":
    unittest.main()
