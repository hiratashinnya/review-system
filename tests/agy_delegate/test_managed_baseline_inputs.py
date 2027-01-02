"""UT-TC-607-managed（baseline の記録と照合が受け付ける入力）: UT-TD-607-managed-24g〜24j・26d。

対象は agy_delegate.managed_baseline。permissions の形の違い（J13・J33）、時刻の経過（I7）、project・shared の中身と種類（J35）。
private state は一時 home に置く（private_home.py）。共通の前提は baseline_case.py。
"""

import hashlib
import json
import unittest
from unittest.mock import patch

from tests.agy_delegate.baseline_case import PROJECT_CHANGED, SHARED_CHANGED, BaselineCase
from tests.agy_delegate.global_settings_cases import file_state, stage_global
from tests.agy_delegate.managed_support import no_child_processes
from tests.agy_delegate.permission_shape_cases import permissions_shape_documents
from tests.agy_delegate.settings_fixtures import write_settings
from tests.agy_delegate.worktree_layouts import tree_snapshot

AGED_UTC = "2000-01-01T00:00:00+00:00"
FAR_FUTURE = 4102444800


class GlobalShapeTest(BaselineCase):
    def test_permissions_shape_is_outside_the_fingerprint(self):
        """UT-TC-607-managed-24g: 欠落・空（全群が空を含む）・非 object・非 list の群・文字列でない要素・余分な allow も記録でき、照合は両方向で一致。"""
        self.guarded_record_baseline()
        valid = self.global_path.read_bytes()
        for case, raw in permissions_shape_documents(self.global_document["permissions"], "C:/x").items():
            with self.subTest(case=case):
                write_settings(self.global_path, raw)
                self.record()
                write_settings(self.global_path, valid)
                self.assertEqual(self.reasons(), set())
                self.record()
                write_settings(self.global_path, raw)
                self.assertEqual(self.reasons(), set())

    def test_elapsed_time_alone_is_not_a_reason(self):
        """UT-TC-607-managed-24h: 記録の時刻を過去へ戻し、時計を未来へ進めても一致（I7）。照合は baseline・設定・home を書かない。"""
        content = self.record()
        self.baseline_file().write_text(json.dumps(content | {"recorded_utc": AGED_UTC}), encoding="utf-8")
        before = file_state(self.baseline_file()), tree_snapshot(self.home), tree_snapshot(self.settings_dir)
        with patch("time.time", return_value=float(FAR_FUTURE)), patch("time.time_ns", return_value=FAR_FUTURE * 10**9):
            self.assertEqual(self.reasons(), set())
        self.assertEqual((file_state(self.baseline_file()), tree_snapshot(self.home), tree_snapshot(self.settings_dir)),
                         before)


class LayerTest(BaselineCase):
    def test_layers_are_hashed_without_parsing(self):
        """UT-TC-607-managed-24i: project・shared の bytes は JSON として解釈せず、その SHA-256 を記録して照合する（空白の違いも変更）。"""
        self.guarded_record_baseline()
        for raw in (b"not json", b"\xff\xfe", b""):
            with self.subTest(raw=raw):
                write_settings(self.project_path, raw)
                write_settings(self.shared_path, raw)
                expected = {"exists": True, "sha256": hashlib.sha256(raw).hexdigest()}
                content = self.record()
                self.assertEqual((content["project"], content["shared"]), (expected, expected))
                self.assertEqual(self.reasons(), set())
        for path, reason in ((self.project_path, PROJECT_CHANGED), (self.shared_path, SHARED_CHANGED)):
            with self.subTest(layer=path.stem):
                write_settings(path, b'{"value": true}\n')
                self.record()
                write_settings(path, b'{"value":true}')
                self.assertEqual(self.reasons(), {reason})

    def test_unreadable_layers(self):
        """UT-TC-607-managed-24j・26d: project・shared が directory か symlink なら、照合はその層の理由だけ（J35）、
        記録は ValueError で既存の記録を保つ。symlink の先は記録と同じ bytes の通常 file。"""
        record_baseline = self.guarded_record_baseline()
        write_settings(self.project_path, b'{"project": true}\n')
        self.record()
        before = file_state(self.baseline_file())
        target = self.settings_dir / "layer-target.json"
        for path, reason in ((self.project_path, PROJECT_CHANGED), (self.shared_path, SHARED_CHANGED)):
            original = path.read_bytes()
            target.write_bytes(original)
            for case in ("directory", "symlink"):
                with self.subTest(layer=path.stem, case=case):
                    stage_global(path, case, target)
                    self.assertEqual(self.reasons(), {reason})
                    with no_child_processes(), self.assertRaises(ValueError):
                        record_baseline(*self.paths())
                    self.assertEqual(file_state(self.baseline_file()), before)
                    stage_global(path, original, target)


if __name__ == "__main__":
    unittest.main()
