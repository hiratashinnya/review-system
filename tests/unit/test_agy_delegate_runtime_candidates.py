"""runner→設定の置き場の解決→現在の設定の分類を、合成の Windows 配置で接続する。"""

import json
import unittest
from dataclasses import replace
from unittest.mock import patch

from agy_delegate.settings_sources import resolve_candidate_sources
from tests.agy_delegate.child_boundary import ChildBoundary
from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic


class RuntimeCandidateTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)
        self.exe = self.fake.executable
        self.profile = self.exe.parents[4]
        self.global_file = self.profile / ".gemini/antigravity-cli/settings.json"

    def assert_no_launch(self, **changes):
        before = self.global_file.read_bytes()
        boundary = ChildBoundary(self.exe)
        result = run_synthetic(replace(self.fake.request(), **changes), boundary)
        self.assertEqual(sum(boundary.counts.values()), 0)
        self.assertEqual(self.global_file.read_bytes(), before)
        self.assertNotIn(str(self.profile), repr(result.reasons))
        self.assertNotIn("private-rule-marker", repr(result.reasons))
        return result.reasons

    def test_fixed_candidates_are_derived_only_from_the_executable(self):
        layers = resolve_candidate_sources(self.exe).layers
        self.assertEqual([layer.name for layer in layers], ["global", "project", "shared_user", "admin"])
        self.assertEqual(layers[0].path, self.global_file)
        self.assertEqual(layers[1].path, self.profile / ".gemini/config/projects/default-cli-project.json")
        self.assertEqual(layers[2].path, self.profile / ".gemini/config/config.json")
        self.assertIsNone(layers[3].path)

    def test_excessive_allow_ask_and_deny_are_all_reported(self):
        self.global_file.write_text(json.dumps({"permissions": {
            "allow": ["command(private-rule-marker)"] * 2,
            "ask": ["write_file(private-rule-marker)"], "deny": ["read_file(private-rule-marker)"]}}))
        self.assertEqual(set(self.assert_no_launch()), {
            "settings_global_ask_present", "settings_global_unrecognized", "settings_global_other_members_changed"})

    def test_invalid_json_duplicate_key_unknown_schema_and_symlink_never_launch(self):
        original = self.global_file.read_bytes()
        invalid, unrecognized = "settings_global_unreadable_or_invalid", "settings_global_unrecognized"
        for raw, reason in (("{", invalid), ('{"permissions":{},"permissions":{}}', invalid),
                            ('{"permissions":{"unknown":[]}}', unrecognized), ('{"permissions":{"allow":false}}', unrecognized)):
            with self.subTest(raw=raw):
                self.global_file.write_text(raw)
                self.assertIn(reason, self.assert_no_launch())
        actual = self.global_file.with_name("actual.json")
        actual.write_bytes(original)
        self.global_file.unlink()
        self.global_file.symlink_to(actual)
        self.assertEqual(self.assert_no_launch(), [invalid])

    def test_observed_home_shim_resolves_only_to_fixed_layout_candidate(self):
        home = self.fake.workspace / "synthetic-home"
        shim = home / ".local/bin/agy"
        shim.parent.mkdir(parents=True)
        shim.symlink_to(self.exe)
        with patch("pathlib.Path.home", return_value=home):
            self.assertEqual(resolve_candidate_sources(shim).layers[0].path, self.global_file)
            result = run_synthetic(replace(self.fake.request(), executable=shim), ChildBoundary(self.exe))
        self.assertEqual(result.classification, "success_candidate", result.reasons)
        unknown = shim.with_name("other-agy")
        unknown.symlink_to(self.exe)
        self.assertIn("settings_executable_symlink_unsupported", resolve_candidate_sources(unknown).reasons)
        self.assertEqual(self.assert_no_launch(executable=unknown), ["executable_identity_unverified"])

    def test_unresolvable_executable_returns_fixed_reason_without_launch_or_path(self):
        """循環する shim、行き先の無い shim、存在しない実行ファイル。"""
        home = self.fake.workspace / "synthetic-home"
        shim, missing = home / ".local/bin/agy", self.exe.with_name("missing.exe")
        shim.parent.mkdir(parents=True)
        for executable, target, reason in ((shim, shim, "settings_executable_alias_unresolvable"),
                                           (shim, missing, "settings_executable_alias_unresolvable"),
                                           (missing, missing, "settings_executable_unreadable")):
            with self.subTest(executable=executable.name, target=target.name), patch("pathlib.Path.home", return_value=home):
                shim.unlink(missing_ok=True)
                shim.symlink_to(target)
                self.assertIn(reason, resolve_candidate_sources(executable).reasons)
                self.assertEqual(self.assert_no_launch(executable=executable), ["executable_unavailable"])
