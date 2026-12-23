"""依頼元の path の境界と、許可を広げる・守りを欠く規則を持つ global の拒否。"""

from pathlib import Path

from agy_delegate.permission_paths import checked_directory
from tests.agy_delegate.settings_fixtures import CORPUS, expected_managed_form, native_root
from tests.unit.agy_runtime_cohort_fixture import RuntimeCohortFixture


class PermissionRootTests(RuntimeCohortFixture):
    def setUp(self):
        super().setUp()
        self.native = native_root(self.workspace)
        self.form = expected_managed_form(self.native)

    def test_alias_dotdot_and_missing_workspace_fail_before_any_child(self):
        alias = self.workspace.with_name("alias")
        alias.symlink_to(self.workspace, target_is_directory=True)
        for workspace, reason in ((alias, "permission_path_invalid"),
                                  (self.workspace / ".." / self.workspace.name, "permission_path_invalid"),
                                  (self.workspace.with_name("missing"), "workspace_missing")):
            with self.subTest(workspace=workspace.name):
                self.assertEqual(self.run_request(workspace=workspace).reasons, [reason])
        self.assertEqual(sum(self.counts.values()), 0)

    def test_relative_and_cyclic_directories_are_rejected(self):
        cyclic = self.workspace / "cyclic"
        cyclic.symlink_to(cyclic)
        for path in (Path("relative"), cyclic):
            with self.subTest(path=path.name), self.assertRaisesRegex(ValueError, "^permission_path_invalid$"):
                checked_directory(path)

    def test_extra_deny_unknown_syntax_and_outside_are_rejected(self):
        for extra in ("command(regex:.*)", f"write_file({self.native}/a/../b/{CORPUS})",
                      f"write_file({self.native}//{CORPUS})", f"write_file(/tmp/{CORPUS})",
                      f"write_file({self.native}/{CORPUS}/**)"):
            with self.subTest(extra=extra):
                self.machine.write_global(self.form | {"deny": [*self.form["deny"], extra]})
                self.assertEqual(self.run_request().reasons, ["settings_global_unrecognized"])
        self.assertEqual(sum(self.counts.values()), 0)

    def test_duplicated_managed_rules_are_accepted(self):
        """重複は規則の集合の差ではない。管理形として受理し、書き直さない。"""
        repeated = {group: rules + rules for group, rules in self.form.items()}
        raw = self.machine.write_global(repeated)
        self.assertEqual(self.run_request().reasons, [])
        self.assertEqual(self.files["global"].read_bytes(), raw)

    def test_corpus_deny_of_the_requester_is_required(self):
        deny = [rule for rule in self.form["deny"] if rule != f"write_file({self.native}/{CORPUS})"]
        self.machine.write_global(self.form | {"deny": deny})
        self.assertEqual(self.run_request().reasons, ["settings_global_corpus_deny_missing"])
        self.assertEqual(sum(self.counts.values()), 0)
