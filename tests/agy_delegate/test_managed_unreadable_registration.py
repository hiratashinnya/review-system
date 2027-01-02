"""UT-TC-607-managed（読めない git の管理 file と依頼元の理由）: UT-TD-607-managed-32（F-607-117）。

確定した理由は、読めない管理 file があっても返す。理由が1つも確定せず内包を確かめられない W は ValueError（J3）。
"""

import unittest

from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.workspace_case import CONTAINS, MAIN, MODULE, NOT_LINKED, WorkspaceCase
from tests.agy_delegate.worktree_layouts import add_linked


def replace_with_directory(path):
    path.unlink()
    path.mkdir()


def write_invalid_utf8(path):
    path.write_bytes(b"\xff\n")


BREAKAGES = (("directory", replace_with_directory), ("invalid-utf8", write_invalid_utf8))


class UnreadableRegistrationTest(WorkspaceCase):
    def setUp(self):
        super().setUp()
        require_attr(MODULE, "workspace_reasons")

    def broken_registration(self, name, breakage) -> None:
        """外側に worktree を1つ登録し、その登録の gitdir を読めない形にする。"""
        add_linked(self.main, self.base / name, name)
        breakage(self.main / ".git" / "worktrees" / name / "gitdir")

    def test_confirmed_reasons_survive_unreadable_registration(self):
        """UT-TC-607-managed-32a: 本体の作業ツリーと root でない directory は、別の登録の gitdir が読めなくても理由と案内を返す。"""
        for label, breakage in BREAKAGES:
            self.broken_registration(f"broken-{label}", breakage)
            for workspace, reason in ((self.main, MAIN), (self.main / f"sub-{label}", NOT_LINKED),
                                      (self.linked / f"sub-{label}", NOT_LINKED)):
                workspace.mkdir(exist_ok=True)
                with self.subTest(breakage=label, workspace=workspace.relative_to(self.base)):
                    self.assertEqual(self.reasons(workspace), {reason})
                    self.assertTrue(self.guidance_text([reason]))

    def test_confirmed_reasons_survive_unreadable_common_directory(self):
        """UT-TC-607-managed-32b: worktrees の列挙か commondir の読取に失敗しても、確定した理由を返す。"""
        inside = self.linked / "sub"
        inside.mkdir()
        commondir = self.main / ".git" / "worktrees" / "wt-a" / "commondir"
        for label, breakage in (*BREAKAGES, ("absent-target", lambda path: path.write_text("../../absent\n"))):
            breakage(commondir)
            with self.subTest(commondir=label):
                self.assertEqual(self.reasons(inside), {NOT_LINKED})
            if commondir.is_dir():
                commondir.rmdir()
            commondir.write_text("../..\n", encoding="utf-8")
        registrations = self.main / ".git" / "worktrees"
        registrations.rename(self.base / "moved")
        registrations.write_text("", encoding="utf-8")
        with self.subTest(worktrees="file"):
            self.assertEqual(self.reasons(self.main), {MAIN})

    def test_containment_confirmed_by_a_readable_registration(self):
        """UT-TC-607-managed-32c: 内側の worktree を読める登録で確かめられれば、前後に読めない登録があっても内包の理由を返す。"""
        for name in ("a-broken", "z-broken"):
            self.broken_registration(name, replace_with_directory)
        add_linked(self.main, self.linked / "inner", "m-inner")
        self.assertEqual(self.reasons(self.linked), {CONTAINS})
        add_linked(self.main, self.main / "nested", "m-nested")
        self.assertEqual(self.reasons(self.main), {MAIN, CONTAINS})

    def test_unconfirmed_containment_is_rejected_without_a_reason(self):
        """UT-TC-607-managed-32d: 他の条件を満たす root で内包を確かめられなければ、path を含まない ValueError で受け付けない。"""
        validate = require_attr(MODULE, "workspace_reasons")
        for label, breakage in BREAKAGES:
            self.broken_registration(f"broken-{label}", breakage)
            with self.subTest(breakage=label), no_child_processes(), self.assertRaises(ValueError) as caught:
                validate(self.linked)
            self.assertNotIn(str(self.base), str(caught.exception))

    def test_entries_without_gitdir_are_not_registrations(self):
        """UT-TC-607-managed-32e: gitdir の無い管理 directory と、directory でない entry は登録とみなさず、残りの登録で判定する（J4）。"""
        registrations = self.main / ".git" / "worktrees"
        (registrations / "a-without-gitdir").mkdir()
        (registrations / "b-stray").write_text("", encoding="utf-8")
        self.assertEqual(self.reasons(self.linked), set())
        add_linked(self.main, self.linked / "inner", "m-inner")
        self.assertEqual(self.reasons(self.linked), {CONTAINS})


if __name__ == "__main__":
    unittest.main()
