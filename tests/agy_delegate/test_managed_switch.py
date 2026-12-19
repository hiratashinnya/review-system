"""UT-TC-607-managed（設定の書込と読み直し）: UT-TD-607-managed-19〜22。対象は agy_delegate.managed_switch。

write_managed_permissions(settings_path, workspace) は現在の分類に依らず W の管理形を書く（setup apply 用）。
switch_managed_permissions(settings_path, workspace) は現在がある依頼元の管理形のときだけ W へ切り替える（run 用）。
"""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.settings_fixtures import (distro_environment, expected_managed_form,
                                                  global_document, native_root, write_settings)
from tests.agy_delegate.worktree_layouts import add_linked, make_main

MODULE = "agy_delegate.managed_switch"
CLASSIFY = ("agy_delegate.managed_classification", "classify_global_permissions")
UNVERIFIED = "settings_global_write_unverified"
REAL_REPLACE, REAL_RENAME = os.replace, os.rename


class SwitchCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        main = make_main(self.base / "main")
        self.workspace = add_linked(main, self.base / "wt-a", "wt-a")
        self.other = add_linked(main, self.base / "wt-b", "wt-b")
        (self.base / "cfg").mkdir()
        self.settings = self.base / "cfg" / "settings.json"
        environment = distro_environment()
        environment.start()
        self.addCleanup(environment.stop)

    def call(self, name: str):
        function = require_attr(MODULE, name)
        with no_child_processes():
            return reason_set(self, function(self.settings, self.workspace))

    def form(self, path: Path) -> dict:
        require_attr(MODULE, "switch_managed_permissions")
        return expected_managed_form(native_root(path))

    def loaded(self) -> dict:
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def assert_workspace_form(self) -> None:
        result = require_attr(*CLASSIFY)(self.settings)
        self.assertEqual(tuple(result.reasons), ())
        self.assertEqual(result.write_root, self.workspace)

    def assert_other_members(self, original: dict) -> None:
        current = self.loaded()
        current.pop("permissions", None)
        self.assertEqual(current, {key: value for key, value in original.items() if key != "permissions"})

    def listing(self) -> list[str]:
        return sorted(path.name for path in self.settings.parent.iterdir())


class WriteTest(SwitchCase):
    def test_write_replaces_only_permissions(self):
        """UT-TC-607-managed-19a: 管理形でない元の設定からでも W の管理形を書き、permissions 以外の値を変えない。"""
        require_attr(MODULE, "write_managed_permissions")
        original = global_document({"allow": ["read_file(C:/)"], "ask": ["x"], "deny": []}, extra={"k": [1]})
        write_settings(self.settings, original)
        self.assertEqual(self.call("write_managed_permissions"), set())
        self.assert_workspace_form()
        self.assert_other_members(original)

    def test_write_without_permissions_member(self):
        """UT-TC-607-managed-19b: permissions の無い global にも書ける（他のメンバは変えない）。"""
        require_attr(MODULE, "write_managed_permissions")
        original = global_document(None)
        write_settings(self.settings, original)
        self.assertEqual(self.call("write_managed_permissions"), set())
        self.assert_workspace_form()
        self.assert_other_members(original)

    def test_write_does_not_touch_broken_json(self):
        """UT-TC-607-managed-19c: JSON でない global には書かない（理由を返すか ValueError。bytes は不変）。"""
        write = require_attr(MODULE, "write_managed_permissions")
        raw = write_settings(self.settings, b'{"permissions": ')
        try:
            with no_child_processes():
                reasons = write(self.settings, self.workspace)
            self.assertTrue(reason_set(self, reasons))
        except ValueError:
            pass
        self.assertEqual(self.settings.read_bytes(), raw)


class SwitchTest(SwitchCase):
    def test_switch_from_other_requester(self):
        """UT-TC-607-managed-20a: 別の依頼元の管理形から W の管理形へ切り替え、permissions 以外は変えない。"""
        require_attr(MODULE, "switch_managed_permissions")
        original = global_document(self.form(self.other))
        write_settings(self.settings, original)
        self.assertEqual(self.call("switch_managed_permissions"), set())
        self.assert_workspace_form()
        self.assert_other_members(original)

    def test_switch_does_not_write_when_already_workspace_form(self):
        """UT-TC-607-managed-20b: 既に W の管理形（並び・重複の違いを含む）なら書かない。2回目も書かない（冪等）。"""
        require_attr(MODULE, "switch_managed_permissions")
        form = self.form(self.workspace)
        form["allow"] = list(reversed(form["allow"])) + form["allow"][:1]
        raw = write_settings(self.settings, global_document(form))
        before = self.settings.stat()
        for _ in range(2):
            self.assertEqual(self.call("switch_managed_permissions"), set())
        after = self.settings.stat()
        self.assertEqual(self.settings.read_bytes(), raw)
        self.assertEqual((before.st_ino, before.st_mtime_ns), (after.st_ino, after.st_mtime_ns))

    def test_switch_refuses_unmanaged_settings(self):
        """UT-TC-607-managed-20c: 現在が管理形でなければ書かず、分類と同じ理由を返す。"""
        require_attr(MODULE, "switch_managed_permissions")
        asking = self.form(self.other) | {"ask": ["read_file(C:/)"]}
        broad = self.form(self.other)
        broad["allow"].append("command(regex:.*)")
        for document in (global_document(asking), global_document(broad), b"not json"):
            with self.subTest(document=type(document).__name__):
                raw = write_settings(self.settings, document)
                expected = set(require_attr(*CLASSIFY)(self.settings).reasons)
                self.assertEqual(self.call("switch_managed_permissions"), expected)
                self.assertTrue(expected)
                self.assertEqual(self.settings.read_bytes(), raw)

    def test_second_switch_after_writing_is_noop(self):
        """UT-TC-607-managed-20d: 切り替えた後の2回目の切替は書かない。"""
        require_attr(MODULE, "switch_managed_permissions")
        write_settings(self.settings, global_document(self.form(self.other)))
        self.call("switch_managed_permissions")
        first = self.settings.stat()
        self.assertEqual(self.call("switch_managed_permissions"), set())
        self.assertEqual(first.st_ino, self.settings.stat().st_ino)
        self.assertEqual(first.st_mtime_ns, self.settings.stat().st_mtime_ns)


class ReplacementTest(SwitchCase):
    def test_replacement_from_same_directory(self):
        """UT-TC-607-managed-21a: 同じ directory の一時 file から置換し（inode が変わる）、一時 file を残さない。"""
        require_attr(MODULE, "switch_managed_permissions")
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
        require_attr(MODULE, "switch_managed_permissions")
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
