"""UT-TC-607-flow-14（.git を確かめられない依頼元の理由が、Python の版で変わらない）。UT-TD-607-flow の 2.、約束は UT-TD-607-managed の 2.。

辿れない path の在否の照会は 3.14 から、循環する symlink の resolve は 3.13 から、例外を出さない。どの版で実行しても、その形を差替えで確かめる。
"""

import errno
import json
import os
import stat
import unittest
from contextlib import ExitStack, contextmanager, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from agy_delegate import cli
from agy_delegate.managed_workspace import workspace_guidance, workspace_reasons
from tests.agy_delegate.managed_support import no_child_processes
from tests.agy_delegate.run_flow_case import RunFlowCase

UNREADABLE = "worktree_metadata_unreadable"
NEVER_RAISED = {errno.ENOENT, errno.ENOTDIR, errno.EBADF, errno.ELOOP}
QUERIES = {"exists": (os.stat, lambda mode: True), "is_dir": (os.stat, stat.S_ISDIR), "is_file": (os.stat, stat.S_ISREG),
           "is_symlink": (os.lstat, stat.S_ISLNK)}


def query(look_up, matches, raising: bool):
    def method(path, **options):
        try:
            return matches(look_up(path).st_mode)
        except OSError as error:
            if raising and error.errno not in NEVER_RAISED:
                raise
            return False
    return method


@contextmanager
def path_queries(raising: bool):
    """raising なら在否の照会だけを例外を出す形に、そうでなければ照会と resolve を例外を出さない形にする。"""
    with ExitStack() as stack:
        for name, (look_up, matches) in QUERIES.items():
            stack.enter_context(patch.object(Path, name, query(look_up, matches, raising)))
        if not raising:
            stack.enter_context(patch.object(Path, "resolve", lambda path, strict=False: Path(os.path.realpath(path, strict=strict))))
        yield


@unittest.skipIf(os.geteuid() == 0, "root は権限検査を回避するため")
class RequesterPathQueryTest(RunFlowCase):
    def verified(self, workspace: Path):
        try:
            return workspace_reasons(workspace)
        except ValueError as error:
            return str(error)

    def close(self, directory: Path) -> Path:
        directory.chmod(0)
        self.addCleanup(directory.chmod, 0o700)
        return directory

    def test_unreadable_marker_never_decides_the_requester(self):
        """UT-TC-607-flow-14a: .git を読めない依頼元は、root でないと確定しない。.git が symlink なら、その先を読めなくても確定する。"""
        closed, alias = self.close(self.other), self.workspace / ".git"
        for raising in (True, False):
            with self.subTest(raising=raising), path_queries(raising):
                self.assertEqual(self.verified(closed), UNREADABLE)
        alias.unlink()
        alias.symlink_to(closed / "inside")
        for raising in (True, False):
            with self.subTest(raising=raising), path_queries(raising):
                reasons = self.verified(self.workspace)
                self.assertEqual((reasons, bool(workspace_guidance(reasons))), (("workspace_not_linked_worktree",), True))

    def test_registration_through_a_symlink_loop_is_unreadable(self):
        """UT-TC-607-flow-14b: 登録の gitdir の指す先が循環する symlink で決まらなければ、内包を確かめられない（依頼元の中を指しても同じ）。"""
        registered = self.machine.main / ".git/worktrees" / self.other.name / "gitdir"
        for place in (self.workspace, self.other):
            (place / "loop").symlink_to(place / "loop")
            registered.write_text(f"{place}/loop/inner/.git\n", encoding="utf-8")
            for raising in (True, False):
                with self.subTest(place=place.name, raising=raising), path_queries(raising):
                    self.assertEqual(self.verified(self.workspace), UNREADABLE)

    def test_run_and_inspect_name_the_unreadable_metadata(self):
        """UT-TC-607-flow-14c: 14a の依頼元を渡した run と inspect。worktree の作り直しを案内せず、子プロセスも lock も記録も無い。"""
        request, closed = self.request, self.close(self.other)
        for raising in (True, False):
            with self.subTest(raising=raising), path_queries(raising):
                result, output = self.run_request(workspace=closed), StringIO()
                self.assert_stopped(result, {UNREADABLE})
                self.assertEqual((result.guidance, result.lock_attempts), ([], []))
                with no_child_processes(), redirect_stdout(output):
                    code = cli.main(["inspect", "--workspace", str(closed), "--executable", str(request.executable)])
                report = json.loads(output.getvalue())
                self.assertEqual((code, report["reasons"], report["guidance"]), (1, [UNREADABLE], []))


if __name__ == "__main__":
    unittest.main()
