"""UT-TC-607-managed（baseline の読み書きと照合）: UT-TD-607-managed-23〜26。対象は agy_delegate.managed_baseline。

baseline_path()・record_baseline(global, project, shared)・baseline_reasons(global, project, shared)。
private state は一時 home に置く（tests/agy_delegate/private_home.py）。実 home・実 HOME に触れない。
"""

import hashlib
import json
import os
import stat
import unittest
from datetime import datetime, timedelta

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.private_home import PrivateHomeCase
from tests.agy_delegate.settings_fixtures import global_document, write_settings

MODULE = "agy_delegate.managed_baseline"
MISSING = "settings_baseline_missing"
OTHER_CHANGED = "settings_global_other_members_changed"
PROJECT_CHANGED = "settings_project_layer_changed"
SHARED_CHANGED = "settings_shared_layer_changed"
KEYS = {"protocol", "recorded_utc", "global_other_sha256", "project", "shared"}
REMOVE = object()


class BaselineCase(PrivateHomeCase):
    def setUp(self):
        super().setUp()
        self.global_path = self.settings_dir / "global.json"
        self.project_path = self.settings_dir / "project.json"
        self.shared_path = self.settings_dir / "shared.json"
        self.global_document = global_document({"allow": ["read_file(x)"], "ask": [], "deny": []})
        write_settings(self.global_path, self.global_document)
        write_settings(self.shared_path, b'{"shared": true}\n')

    def paths(self):
        return self.global_path, self.project_path, self.shared_path

    def record(self) -> dict:
        record_baseline = require_attr(MODULE, "record_baseline")
        with no_child_processes():
            return record_baseline(*self.paths())

    def reasons(self) -> set[str]:
        baseline_reasons = require_attr(MODULE, "baseline_reasons")
        with no_child_processes():
            return reason_set(self, baseline_reasons(*self.paths()))

    def baseline_file(self):
        return self.state_dir / "baseline.json"

    def rewrite_global(self, **changes) -> None:
        document = dict(self.global_document)
        for key, value in changes.items():
            if value is REMOVE:
                document.pop(key, None)
            else:
                document[key] = value
        write_settings(self.global_path, document)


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
        shared_sha = hashlib.sha256(self.shared_path.read_bytes()).hexdigest()
        self.assertEqual(content["shared"], {"exists": True, "sha256": shared_sha})

    def test_record_does_not_change_settings(self):
        """UT-TC-607-managed-26c: baseline の記録は設定 file（global・project・shared）を変えない。"""
        require_attr(MODULE, "record_baseline")
        write_settings(self.project_path, b"{}")
        before = [path.read_bytes() for path in self.paths()]
        self.record()
        self.assertEqual([path.read_bytes() for path in self.paths()], before)


class ComparisonTest(BaselineCase):
    def test_match_after_record(self):
        """UT-TC-607-managed-24a: 記録の直後は理由なし。"""
        self.record()
        self.assertEqual(self.reasons(), set())

    def test_permissions_order_and_false_credits_do_not_matter(self):
        """UT-TC-607-managed-24b: permissions だけの変更・鍵の順や空白・useG1Credits:false の削除は一致。"""
        self.record()
        variants = [lambda: self.rewrite_global(permissions={"allow": [], "deny": ["x"]}),
                    lambda: write_settings(self.global_path, json.dumps(
                        dict(reversed(list(self.global_document.items()))), separators=(",", ":")).encode()),
                    lambda: self.rewrite_global(useG1Credits=REMOVE)]
        for change in variants:
            with self.subTest(change=change):
                change()
                self.assertEqual(self.reasons(), set())

    def test_other_member_changes_are_detected(self):
        """UT-TC-607-managed-24c: permissions 以外の変更（値・追加・削除・useG1Credits の true/0/"false"/null）。"""
        self.record()
        for change in ({"model": "別"}, {"added": 1}, {"nested": REMOVE}, {"useG1Credits": True},
                       {"useG1Credits": 0}, {"useG1Credits": "false"}, {"useG1Credits": None}):
            with self.subTest(change=change):
                self.rewrite_global(**change)
                self.assertEqual(self.reasons(), {OTHER_CHANGED})

    def test_project_and_shared_layer_changes(self):
        """UT-TC-607-managed-24d: project・shared の有無か SHA-256 が変われば、それぞれの理由。"""
        self.record()
        write_settings(self.project_path, b"{}")
        self.assertEqual(self.reasons(), {PROJECT_CHANGED})
        self.project_path.unlink()
        write_settings(self.shared_path, b'{"shared": false}\n')
        self.assertEqual(self.reasons(), {SHARED_CHANGED})
        self.shared_path.unlink()
        write_settings(self.project_path, b"{}")
        self.assertEqual(self.reasons(), {PROJECT_CHANGED, SHARED_CHANGED})

    def test_unreadable_global_is_not_a_match(self):
        """UT-TC-607-managed-24e: global が壊れている・無いときは一致としない。"""
        self.record()
        for prepare in (lambda: write_settings(self.global_path, b"{"), self.global_path.unlink):
            with self.subTest(prepare=prepare):
                prepare()
                self.assertTrue(self.reasons())


class MissingOrUnsafeBaselineTest(BaselineCase):
    def test_missing_baseline(self):
        """UT-TC-607-managed-25a: baseline が無い（setup apply の前）なら settings_baseline_missing。"""
        self.assertIn(MISSING, self.reasons())

    def test_corrupt_baseline_content(self):
        """UT-TC-607-managed-25b: JSON でない・protocol 違い・鍵の欠落と余分・SHA-256 の形でない・exists が bool でない・過大。"""
        content = self.record()
        variants = [b"not json", {**content, "protocol": 2}, {**content, "protocol": True},
                    {k: v for k, v in content.items() if k != "shared"}, {**content, "extra": 1},
                    {**content, "global_other_sha256": "A" * 64}, {**content, "global_other_sha256": "a" * 63},
                    {**content, "project": {"exists": 0, "sha256": None}},
                    {**content, "shared": {"exists": True}},
                    json.dumps(content).encode() + b" " * (2 * 1024 * 1024)]
        for variant in variants:
            with self.subTest(variant=str(variant)[:60]):
                raw = variant if isinstance(variant, bytes) else json.dumps(variant).encode()
                self.baseline_file().write_bytes(raw)
                self.baseline_file().chmod(0o600)
                self.assertIn(MISSING, self.reasons())

    def test_unsafe_baseline_file_or_directory(self):
        """UT-TC-607-managed-25c: 0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink は使わない。"""
        self.record()
        baseline = self.baseline_file()
        valid = baseline.read_bytes()
        cases = []

        def mode_0644():
            baseline.chmod(0o644)

        def hardlink():
            os.link(baseline, self.state_dir / "second")

        def symlink():
            other = self.settings_dir / "elsewhere.json"
            other.write_bytes(valid)
            other.chmod(0o600)
            baseline.unlink()
            baseline.symlink_to(other)

        def directory_mode():
            self.state_dir.chmod(0o755)

        def ancestor_symlink():
            state = self.home / ".local/state"
            moved = self.home / "moved-state"
            state.rename(moved)
            state.symlink_to(moved)
        cases = [mode_0644, hardlink, symlink, directory_mode, ancestor_symlink]
        for make_unsafe in cases:
            with self.subTest(case=make_unsafe.__name__):
                make_unsafe()
                self.assertIn(MISSING, self.reasons())
                self.reset_state(valid)

    def reset_state(self, valid: bytes) -> None:
        state = self.home / ".local/state"
        if state.is_symlink():
            state.unlink()
            (self.home / "moved-state").rename(state)
        self.state_dir.chmod(0o700)
        for name in ("second", "baseline.json"):
            path = self.state_dir / name
            if path.is_symlink() or path.exists():
                path.unlink()
        self.baseline_file().write_bytes(valid)
        self.baseline_file().chmod(0o600)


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
        """UT-TC-607-managed-26b: 祖先が symlink・global が JSON でないときは ValueError で、何も書かない。"""
        record_baseline = require_attr(MODULE, "record_baseline")
        moved = self.home / "moved-state"
        (moved / "agy-delegate/managed/v1").mkdir(parents=True)
        (self.home / ".local").mkdir(mode=0o755)
        (self.home / ".local/state").symlink_to(moved)
        with self.assertRaises(ValueError):
            record_baseline(*self.paths())
        self.assertEqual(list((moved / "agy-delegate/managed/v1").iterdir()), [])
        (self.home / ".local/state").unlink()
        write_settings(self.global_path, b"{")
        with self.assertRaises(ValueError):
            record_baseline(*self.paths())
        self.assertFalse(self.baseline_file().exists())


if __name__ == "__main__":
    unittest.main()
