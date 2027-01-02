"""UT-TC-607-setup-05（setup apply は、条件を満たさなければ、設定・baseline・保全物を変えずに理由を返す）。UT-TD-607-setup の 2.。"""

import json
import unittest
from pathlib import Path

from tests.agy_delegate.global_settings_cases import UNREADABLE_CASES, stage_global
from tests.agy_delegate.setup_case import USER_PERMISSIONS, SetupCase, sha256

UNREADABLE, MISMATCH = "settings_backup_unreadable", "settings_backup_sha256_mismatch"
DIFFERS, INVALID = "settings_global_differs_from_backup", "settings_global_unreadable_or_invalid"
CREDITS = "settings_global_credits_not_disabled"
RULE = ["read_file(C:/)"]


class SetupApplyRefusalTest(SetupCase):
    def refused(self, saved: dict, *reasons: str, **options) -> None:
        report = self.assert_nothing_written(set(reasons), self.apply, saved, **options)
        self.assertEqual(report["guidance"], [])

    def test_backup_that_is_not_the_current_settings_is_refused(self):
        """UT-TC-607-setup-05a: 保全物が、渡した SHA-256 か今の設定と違うか、読めなければ断る。揃えば、同じ保全物で適用できる。"""
        backup, original = self.back_up(), self.global_file.read_bytes()
        path, other = Path(backup["backup_path"]), b'{"permissions": {}}'
        for argument in (sha256(other), "保全物"):
            with self.subTest(argument=argument):
                self.refused(backup, MISMATCH, backup_sha256=argument)
        with self.subTest(changed="settings"):
            self.machine.write_global(USER_PERMISSIONS, model="保全の後に変えた")
            self.refused(backup, DIFFERS)
            self.global_file.write_bytes(original)
        with self.subTest(changed="backup"):
            path.write_bytes(other)
            self.refused(backup, MISMATCH, DIFFERS)
            path.write_bytes(original)
        for name, unreadable in (("missing", path.with_name("none.json")), ("directory", path.parent),
                                 ("long-name", path.with_name("x" * 300)), ("not-utf8", path.with_name("\udcff"))):
            with self.subTest(backup=name):
                self.refused(backup, UNREADABLE, backup=unreadable)
        self.assertEqual(self.apply(backup)["reasons"], [])

    def test_unusable_global_is_refused(self):
        """UT-TC-607-setup-05b: useG1Credits が欠落でも厳密な false でもない、または解釈できないか、保全の後に読めなくなった global。"""
        for value in (True, 0, "false", None):
            with self.subTest(credits=value):
                self.machine.write_global(USER_PERMISSIONS, useG1Credits=value)
                self.refused(self.back_up(), CREDITS)
        for raw in (b"", b"[]", b'{"permissions": {}, "permissions": {}}', b'{"model": "\xff"}'):
            with self.subTest(settings=raw):
                self.global_file.write_bytes(raw)
                self.refused(self.back_up(), INVALID)
        backup = self.back_up()
        for case in UNREADABLE_CASES:
            with self.subTest(settings=case):
                stage_global(self.global_file, case, self.files["project"])
                self.refused(backup, INVALID)

    def test_layer_with_its_own_permissions_is_refused(self):
        """UT-TC-607-setup-05c: project か shared が、どの深さでも空でない permissions・allow・ask・deny を持つか、中を確かめられない。"""
        backup = self.back_up()
        permitted = [{name: RULE} for name in ("allow", "ask", "deny")] + [
            {"permissions": {"allow": RULE}}, {"permissions": "all"}, {"id": "x", "grants": {"local": {"allow": RULE}}},
            {"list": [{"deny": RULE}]}]
        deep = b'{"x":' * 3000 + b'{"allow":["x"]}' + b"}" * 3000
        for layer in ("project", "shared"):
            present, invalid = f"settings_{layer}_permissions_present", f"settings_{layer}_layer_unreadable_or_invalid"
            original = self.files[layer].read_bytes()
            for document in permitted:
                with self.subTest(layer=layer, document=document):
                    self.files[layer].write_text(json.dumps(document), encoding="utf-8")
                    self.refused(backup, present)
            for case in (b"", b"[]", b'{"id": "\xff"}', b'{"id": 1, "id": 2}', "directory", "symlink"):
                with self.subTest(layer=layer, content=case):
                    stage_global(self.files[layer], case, self.global_file)
                    self.refused(backup, invalid)
            stage_global(self.files[layer], deep, self.global_file)
            with self.subTest(layer=layer, content="deep"):
                self.assertIn(self.apply(backup)["reasons"], ([present], [invalid]))
            self.files[layer].write_bytes(original)
        self.assertEqual(self.apply(backup)["reasons"], [])

    def test_every_reason_is_reported(self):
        """UT-TC-607-setup-05d: 保全物・global・2つの層の理由を、1回で全部返す。"""
        backup = self.back_up()
        self.machine.write_global(USER_PERMISSIONS, useG1Credits=True)
        self.files["project"].write_text(json.dumps({"allow": RULE}), encoding="utf-8")
        self.files["shared"].write_bytes(b"")
        self.refused(backup, MISMATCH, DIFFERS, CREDITS, "settings_project_permissions_present",
                     "settings_shared_layer_unreadable_or_invalid", backup_sha256="0" * 64)


if __name__ == "__main__":
    unittest.main()
