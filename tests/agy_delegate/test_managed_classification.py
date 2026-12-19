"""UT-TC-607-managed（現在の設定の分類）: UT-TD-607-managed-16〜18。対象は agy_delegate.managed_classification。

classify_global_permissions(settings_path) の結果の属性 reasons・write_root・settings_sha256 を見る。
"""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr
from tests.agy_delegate.settings_fixtures import (CORPUS, distro_environment, expected_managed_form,
                                                  global_document, native_root, write_settings)
from tests.agy_delegate.worktree_layouts import add_linked, make_main

MODULE = "agy_delegate.managed_classification"
ASK = "settings_global_ask_present"
TOO_BROAD = "settings_global_allow_too_broad"
COMMAND = "settings_global_command_not_read_only"
CORPUS_MISSING = "settings_global_corpus_deny_missing"
EXECUTION_MISSING = "settings_global_execution_deny_missing"
INSTRUCTION_MISSING = "settings_global_instruction_deny_missing"
UNRECOGNIZED = "settings_global_unrecognized"
INVALID = "settings_global_unreadable_or_invalid"


class ClassificationCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.main = make_main(self.base / "main")
        self.workspace = add_linked(self.main, self.base / "wt-a", "wt-a")
        self.other = add_linked(self.main, self.base / "wt-b", "wt-b")
        (self.base / "cfg").mkdir()
        self.settings = self.base / "cfg" / "settings.json"
        environment = distro_environment()
        environment.start()
        self.addCleanup(environment.stop)

    def classify(self):
        classify_global_permissions = require_attr(MODULE, "classify_global_permissions")
        with no_child_processes():
            return classify_global_permissions(self.settings)

    def form(self, path: Path) -> dict:
        require_attr(MODULE, "classify_global_permissions")
        return expected_managed_form(native_root(path))

    def reasons_for(self, permissions) -> set[str]:
        require_attr(MODULE, "classify_global_permissions")
        write_settings(self.settings, global_document(permissions))
        result = self.classify()
        reasons = reason_set(self, result.reasons)
        if reasons:
            self.assertIsNone(result.write_root, "管理形でないのに write_root がある")
        return reasons


class ManagedFormTest(ClassificationCase):
    def test_workspace_form_is_managed(self):
        """UT-TC-607-managed-16a: W の管理形は理由なし、write_root は W、settings_sha256 は bytes の SHA-256。"""
        require_attr(MODULE, "classify_global_permissions")
        raw = write_settings(self.settings, global_document(self.form(self.workspace)))
        result = self.classify()
        self.assertEqual(tuple(result.reasons), ())
        self.assertEqual(result.write_root, self.workspace)
        self.assertEqual(result.settings_sha256, hashlib.sha256(raw).hexdigest())

    def test_other_or_missing_requester_form_is_managed(self):
        """UT-TC-607-managed-16b: 別の依頼元 P の管理形も管理形（P は条件を満たす root か、存在しない directory）。"""
        require_attr(MODULE, "classify_global_permissions")
        for requester in (self.other, self.base / "gone" / "wt-z"):
            with self.subTest(requester=requester.name):
                write_settings(self.settings, global_document(self.form(requester)))
                result = self.classify()
                self.assertEqual(tuple(result.reasons), ())
                self.assertEqual(result.write_root, requester)

    def test_groups_compare_as_sets(self):
        """UT-TC-607-managed-16c: 規則の重複・並びの違い・ask の省略は同じ管理形として扱う。"""
        form = self.form(self.workspace)
        variant = {"allow": list(reversed(form["allow"])) + form["allow"][:1],
                   "deny": list(reversed(form["deny"])) + form["deny"][-1:]}
        self.assertEqual(self.reasons_for(variant), set())
        self.assertEqual(self.classify().write_root, self.workspace)

    def test_missing_or_empty_permissions_are_not_managed(self):
        """UT-TC-607-managed-16d: permissions が無い・空の global は管理形ではない（理由は固定しない）。"""
        require_attr(MODULE, "classify_global_permissions")
        for document in (global_document(None), global_document({})):
            with self.subTest(document=sorted(document)):
                write_settings(self.settings, document)
                result = self.classify()
                self.assertTrue(reason_set(self, result.reasons))
                self.assertIsNone(result.write_root)


class ReasonTest(ClassificationCase):
    def changed(self, group: str, remove=(), add=()) -> dict:
        form = self.form(self.workspace)
        form[group] = [rule for rule in form[group] if rule not in remove] + list(add)
        return form

    def test_ask_present(self):
        """UT-TC-607-managed-17a: ask が空でなければ settings_global_ask_present。"""
        native = native_root(self.workspace)
        self.assertEqual(self.reasons_for(self.changed("ask", add=[f"read_file({native})"])), {ASK})

    def test_allow_too_broad(self):
        """UT-TC-607-managed-17b: 対象が複数・read と write の対象が違う・条件を満たさない既存 directory。"""
        native, other = native_root(self.workspace), native_root(self.other)
        cases = [self.changed("allow", add=[f"read_file({other})", f"write_file({other})"]),
                 self.changed("allow", remove=[f"write_file({native})"], add=[f"write_file({other})"])]
        (self.main / "sub").mkdir()
        cases += [self.form(self.main), self.form(self.base), self.form(self.main / "sub")]
        for permissions in cases:
            with self.subTest(allow=permissions["allow"][:2]):
                self.assertIn(TOO_BROAD, self.reasons_for(permissions))

    def test_command_not_read_only(self):
        """UT-TC-607-managed-17c: command の規則が管理形の2規則と違う（余分・欠落・改変）。"""
        commands = [rule for rule in self.form(self.workspace)["allow"] if rule.startswith("command(")]
        broad = "command(regex:^Get-ChildItem.*$)"
        for permissions in (self.changed("allow", add=["command(regex:.*)"]),
                            self.changed("allow", remove=commands[:1]),
                            self.changed("allow", remove=commands[:1], add=[broad])):
            with self.subTest(allow=len(permissions["allow"])):
                self.assertEqual(self.reasons_for(permissions), {COMMAND})

    def test_corpus_deny_missing(self):
        """UT-TC-607-managed-17d: 依頼元の doc-system-v2/nodes の deny が無ければ settings_global_corpus_deny_missing。"""
        rule = f"write_file({native_root(self.workspace)}/{CORPUS})"
        self.assertEqual(self.reasons_for(self.changed("deny", remove=[rule])), {CORPUS_MISSING})

    def test_each_execution_and_instruction_deny_missing(self):
        """UT-TC-607-managed-17e: E の各要素・G の各要素の deny を1つずつ外すと、それぞれの理由。"""
        require_attr(MODULE, "classify_global_permissions")
        execution = require_attr("agy_delegate.managed_surfaces", "EXECUTION_SURFACE_PATHS")
        instruction = require_attr("agy_delegate.managed_surfaces", "AGENT_INSTRUCTION_PATHS")
        native = native_root(self.workspace)
        for items, reason in ((execution, EXECUTION_MISSING), (instruction, INSTRUCTION_MISSING)):
            for item in items:
                with self.subTest(item=item):
                    permissions = self.changed("deny", remove=[f"write_file({native}/{item})"])
                    self.assertEqual(self.reasons_for(permissions), {reason})

    def test_unrecognized_differences(self):
        """UT-TC-607-managed-17f: 余分な deny（未知の構文・外・..・//・/**・W の中の別 path）と未知の群・規則。"""
        require_attr(MODULE, "classify_global_permissions")
        native = native_root(self.workspace)
        extras = [f"write_file({native}/../x)", f"write_file({native}//x)", f"write_file({native}/x/**)",
                  "write_file(/outside)", f"write_file({native}/extra)", "fetch(https://example.invalid)",
                  f"read_file({native}/x)"]
        for extra in extras:
            with self.subTest(extra=extra):
                self.assertEqual(self.reasons_for(self.changed("deny", add=[extra])), {UNRECOGNIZED})
        with_group = self.form(self.workspace) | {"defaultMode": ["x"]}
        self.assertEqual(self.reasons_for(with_group), {UNRECOGNIZED})

    def test_unreadable_or_invalid(self):
        """UT-TC-607-managed-17g: 無い・directory・symlink・JSON でない・重複 key・object でない → unreadable_or_invalid。"""
        require_attr(MODULE, "classify_global_permissions")
        target = self.base / "cfg" / "real.json"
        write_settings(target, global_document(self.form(self.workspace)))
        documents = [b"not json", b'{"permissions": {}, "permissions": {}}', b"[]",
                     b'{"permissions": []}', b'{"permissions": "x"}', b'{"permissions": {"allow": "x"', b"\xff"]
        for document in documents:
            with self.subTest(document=document):
                write_settings(self.settings, document)
                result = self.classify()
                self.assertEqual(reason_set(self, result.reasons), {INVALID})
                self.assertEqual(result.settings_sha256, hashlib.sha256(document).hexdigest())
        self.settings.unlink()
        for prepare in (lambda: None, self.settings.mkdir, lambda: self.settings.symlink_to(target)):
            with self.subTest(prepare=prepare):
                prepare()
                result = self.classify()
                self.assertEqual(reason_set(self, result.reasons), {INVALID})
                self.assertIsNone(result.write_root)
                if self.settings.is_dir() and not self.settings.is_symlink():
                    self.settings.rmdir()
                elif self.settings.is_symlink():
                    self.settings.unlink()


class CombinedAndSideEffectTest(ClassificationCase):
    def test_all_reasons_are_returned(self):
        """UT-TC-607-managed-18a: 複数に当たれば全部を返す。"""
        native = native_root(self.workspace)
        form = self.form(self.workspace)
        form["ask"] = [f"read_file({native})"]
        form["deny"] = [rule for rule in form["deny"]
                        if rule not in (f"write_file({native}/{CORPUS})", f"write_file({native}/.git)",
                                        f"write_file({native}/AGENTS.md)")]
        self.assertEqual(self.reasons_for(form),
                         {ASK, CORPUS_MISSING, EXECUTION_MISSING, INSTRUCTION_MISSING})

    def test_classification_reads_only(self):
        """UT-TC-607-managed-18b: 分類は書かない（bytes・mtime・inode・directory の中身が不変）。子プロセスなし。"""
        require_attr(MODULE, "classify_global_permissions")
        for document in (global_document(self.form(self.workspace)), b"not json"):
            with self.subTest(kind=type(document).__name__):
                raw = write_settings(self.settings, document)
                before = self.settings.stat()
                self.classify()
                after = self.settings.stat()
                self.assertEqual(self.settings.read_bytes(), raw)
                self.assertEqual((before.st_ino, before.st_mtime_ns), (after.st_ino, after.st_mtime_ns))
                self.assertEqual(sorted(p.name for p in self.settings.parent.iterdir()), ["settings.json"])

    def test_time_and_new_worktrees_do_not_change_result(self):
        """UT-TC-607-managed-18c: 時刻の経過と worktree の追加だけでは結果が変わらない（I7）。"""
        require_attr(MODULE, "classify_global_permissions")
        write_settings(self.settings, global_document(self.form(self.workspace)))
        with patch("time.time", return_value=4102444800.0), patch("time.time_ns", return_value=4102444800 * 10**9):
            later = self.classify()
        add_linked(self.main, self.base / "wt-new", "wt-new")
        self.assertEqual(tuple(later.reasons), ())
        self.assertEqual(self.classify().write_root, self.workspace)


if __name__ == "__main__":
    unittest.main()
