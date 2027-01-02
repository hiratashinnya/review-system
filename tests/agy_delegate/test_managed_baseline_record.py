"""UT-TC-607-managed（baseline の記録: 置き場・形・再記録・書かない場合）: UT-TD-607-managed-23・26。

対象は agy_delegate.managed_baseline。private state は一時 home に置く（private_home.py）。実 home・実 HOME に触れない。
"""

import hashlib
import json
import os
import stat
import unittest
from datetime import datetime, timedelta

from tests.agy_delegate.baseline_case import KEYS, MODULE, OTHER_CHANGED, BaselineCase
from tests.agy_delegate.global_settings_cases import BROKEN_JSON, file_state, invalid_global_cases, stage_global
from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.settings_fixtures import write_settings


class PlaceAndShapeTest(BaselineCase):
    def test_path_uses_passwd_home(self):
        """UT-TC-607-managed-23a: 置き場は passwd の home の .local/state/agy-delegate/managed/v1/baseline.json。"""
        self.assertEqual(require_attr(MODULE, "baseline_path")(), self.baseline_file())

    def test_record_creates_private_file(self):
        """UT-TC-607-managed-23b: file は 0600・同 UID、agy-delegate・managed・v1 は 0700。HOME（囮）には書かない。"""
        self.record()
        info = self.baseline_file().stat()
        self.assertEqual(stat.S_IMODE(info.st_mode), 0o600)
        self.assertEqual(info.st_uid, os.getuid())
        for directory in (self.state_dir, self.state_dir.parent, self.state_dir.parent.parent):
            self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700, directory.name)
        self.assertEqual(list(self.decoy_home.iterdir()), [])

    def test_record_content_shape(self):
        """UT-TC-607-managed-23c: 内容は protocol 1・recorded_utc（UTC）・global_other_sha256・project/shared の exists と sha256。"""
        content = self.record()
        self.assertEqual(json.loads(self.baseline_file().read_text(encoding="utf-8")), content)
        self.assertEqual(set(content), KEYS)
        self.assertIs(type(content["protocol"]), int)
        self.assertEqual(content["protocol"], 1)
        recorded = datetime.fromisoformat(content["recorded_utc"])
        self.assertEqual(recorded.utcoffset(), timedelta(0))
        self.assertRegex(content["global_other_sha256"], r"\A[0-9a-f]{64}\Z")
        self.assertEqual(content["project"], {"exists": False, "sha256": None})
        self.assertIs(content["project"]["exists"], False)
        shared_sha = hashlib.sha256(self.shared_path.read_bytes()).hexdigest()
        self.assertEqual(content["shared"], {"exists": True, "sha256": shared_sha})
        self.assertIs(content["shared"]["exists"], True)


class RerecordTest(BaselineCase):
    def test_rerecord_replaces_content(self):
        """UT-TC-607-managed-26a: 2回目の記録は置換（内容を更新し、一時 file を残さない）。"""
        first = self.record()
        self.rewrite_global(model="更新")
        self.assertEqual(self.reasons(), {OTHER_CHANGED})
        second = self.record()
        self.assertNotEqual(first["global_other_sha256"], second["global_other_sha256"])
        self.assertEqual(self.reasons(), set())
        self.assertEqual(sorted(path.name for path in self.state_dir.iterdir()), ["baseline.json"])

    def test_record_refuses_unsafe_destination_or_invalid_global(self):
        """UT-TC-607-managed-26b: 書き先の祖先が symlink、または global が壊れた・読めない場合は ValueError。"""
        record_baseline = self.guarded_record_baseline()
        moved = self.home / "moved-state"
        for directory in (moved / "agy-delegate", moved / "agy-delegate/managed", moved / "agy-delegate/managed/v1"):
            directory.mkdir(mode=0o700, parents=True)
        (self.home / ".local").mkdir(mode=0o755)
        (self.home / ".local/state").symlink_to(moved)
        with self.assertRaises(ValueError):
            record_baseline(*self.paths())
        self.assertEqual(list((moved / "agy-delegate/managed/v1").iterdir()), [])
        (self.home / ".local/state").unlink()
        target = self.global_path.with_name("real.json")
        valid = write_settings(target, self.global_document)
        stage_global(self.global_path, BROKEN_JSON, target)
        with self.assertRaises(ValueError):
            record_baseline(*self.paths())
        self.assertFalse(self.baseline_file().exists())
        stage_global(self.global_path, valid, target)
        self.record()
        before = file_state(self.baseline_file())
        for name, content in invalid_global_cases(self.global_document).items():
            with self.subTest(case=name):
                stage_global(self.global_path, content, target)
                with no_child_processes(), self.assertRaises(ValueError):
                    record_baseline(*self.paths())
                self.assertEqual(file_state(self.baseline_file()), before)

    def test_record_does_not_change_settings(self):
        """UT-TC-607-managed-26c: baseline の記録は設定 file（global・project・shared）を変えない。"""
        self.guarded_record_baseline()
        write_settings(self.project_path, b"{}")
        before = [path.read_bytes() for path in self.paths()]
        self.record()
        self.assertEqual([path.read_bytes() for path in self.paths()], before)


if __name__ == "__main__":
    unittest.main()
