"""UT-TC-607-managed（git の管理 file を読めず、内包を確かめられない依頼元）: UT-TD-607-managed-35（F-607-122）。

他の条件を満たす linked root で、W/.git・commondir・worktrees の列挙のどれかが欠けるか読めない形を、W を取る全関数と分類に渡す。
理由が1つも確定しないので、どれも受け付けない（UT-TD 2.・J3・J32）。distro の末尾の点（30c は規則だけを見る）もここで見る。
"""

import unittest

from tests.agy_delegate.global_settings_cases import file_state
from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.permission_reason_cases import TOO_BROAD
from tests.agy_delegate.settings_fixtures import distro_environment, global_document, write_settings
from tests.agy_delegate.switch_case import MODULE, SwitchCase
from tests.agy_delegate.worktree_layouts import add_linked, make_main

COMMONDIR_CONTENTS = {"commondir-invalid-utf8": b"\xff\n", "commondir-absent-target": b"../../absent\n",
                      "commondir-target-is-file": b"../../HEAD\n"}
CASES = ("marker-invalid-utf8", "marker-absent-target", "marker-without-commondir", "commondir-missing",
         "commondir-directory", *COMMONDIR_CONTENTS, "worktrees-is-file")


class UnconfirmedRequesterTest(SwitchCase):
    def unconfirmed(self, case):
        """case の壊れ方だけを持つ、別の repository の linked root。"""
        main = make_main(self.base / case / "main")
        root = add_linked(main, self.base / case / "wt", "wt")
        administration = main / ".git/worktrees/wt"
        commondir = administration / "commondir"
        if case == "marker-invalid-utf8":
            (root / ".git").write_bytes(b"gitdir: \xff\n")
        elif case == "marker-absent-target":
            (root / ".git").write_text("gitdir: ../main/.git/worktrees/absent\n", encoding="utf-8")
        elif case == "marker-without-commondir":  # submodule の root と同じ形
            (main / ".git/modules/sub").mkdir(parents=True)
            (root / ".git").write_text("gitdir: ../main/.git/modules/sub\n", encoding="utf-8")
        elif case == "worktrees-is-file":
            commondir.write_text(f"{main / '.git'}\n", encoding="utf-8")
            administration.rename(self.base / case / "administration")
            (root / ".git").write_text("gitdir: ../administration\n", encoding="utf-8")
            (main / ".git/worktrees").rmdir()
            (main / ".git/worktrees").write_text("", encoding="utf-8")
        elif case in COMMONDIR_CONTENTS:
            commondir.write_bytes(COMMONDIR_CONTENTS[case])
        else:
            commondir.unlink()
            if case == "commondir-directory":
                commondir.mkdir()
        return root

    def assert_refused_without_writing(self, calls, workspace) -> None:
        before = file_state(self.settings)
        for name, call, arguments in calls:
            with self.subTest(function=name), no_child_processes():
                with self.assertRaises(ValueError) as caught:
                    call(*arguments, workspace)
                self.assertNotIn(str(self.base), str(caught.exception))
                self.assertEqual(file_state(self.settings), before)
                self.assertEqual(self.listing(), ["settings.json"])

    def calls(self, *writers) -> list:
        generate = require_attr("agy_delegate.managed_permissions", "managed_permissions")
        return [("managed_permissions", generate, ()),
                *((name, require_attr(MODULE, name), (self.settings,)) for name in writers)]

    def test_unconfirmed_root_is_refused_by_every_function(self):
        """UT-TC-607-managed-35a: 検証・生成・書込・切替（現在は別の P の管理形）とも path を含まない ValueError で、設定を変えない。"""
        validate = require_attr("agy_delegate.managed_workspace", "workspace_reasons")
        calls = [("workspace_reasons", validate, ()),
                 *self.calls("write_managed_permissions", "switch_managed_permissions")]
        write_settings(self.settings, global_document(self.form(self.other)))
        for case in CASES:
            with self.subTest(case=case):
                self.assert_refused_without_writing(calls, self.unconfirmed(case))

    def test_unconfirmed_root_in_settings_is_too_broad(self):
        """UT-TC-607-managed-35b: global の管理形の P が同じ形なら、分類と切替は allow_too_broad で止まり、書かない。"""
        for case in CASES:
            with self.subTest(case=case):
                self.assert_document_refused(global_document(self.form(self.unconfirmed(case))), {TOO_BROAD})

    def test_distribution_ending_in_dot_is_refused(self):
        """UT-TC-607-managed-35c: distro の末尾が点なら、正しい W でも生成と書込は ValueError で書かない（Windows が点を落とす）。"""
        write_settings(self.settings, global_document(self.form(self.other)))
        for distro in ("Test.", "..."):
            with self.subTest(distro=distro), distro_environment(distro):
                self.assert_refused_without_writing(self.calls("write_managed_permissions"), self.workspace)


if __name__ == "__main__":
    unittest.main()
