"""UT-TC-607-flow-12（依頼の path を辿れない・依頼元の中を使えない run も、例外を外へ出さない）。UT-TD-607-flow の 2. と 4. の R13。"""

import json
import os
import shutil
import unittest
from contextlib import nullcontext, redirect_stdout
from dataclasses import replace
from io import StringIO
from unittest.mock import patch

from agy_delegate import cli
from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.run_flow_case import RunFlowCase

REASONS = {"workspace": "permission_path_invalid", "executable": "executable_unavailable", "brain": "brain_unavailable"}


@unittest.skipIf(os.geteuid() == 0, "root は権限検査を回避するため")
class UnreachablePathTest(RunFlowCase):
    def setUp(self):
        super().setUp()
        self.base = self.machine.main.parent
        closed = self.base / "closed"
        closed.mkdir(mode=0)
        self.addCleanup(closed.chmod, 0o700)
        self.unreachable = {"辿る権限の無い directory の下": closed / "inside", "長すぎる名前": self.base / ("x" * 300)}

    def test_unreachable_path_stops_the_run_by_a_fixed_reason(self):
        """UT-TC-607-flow-12a: 依頼元・実行ファイル・brain のどれか、または全部。当たる理由を全部返し、子プロセスも lock も記録も無い。"""
        for name, path in self.unreachable.items():
            for fields in (("workspace",), ("executable",), ("brain",), tuple(REASONS)):
                with self.subTest(path=name, fields=fields):
                    result = self.run_request(images="brain" in fields, **dict.fromkeys(fields, path))
                    self.assert_stopped(result, {REASONS[field] for field in fields})
                    self.assertEqual((result.lock_attempts, result.guidance), ([], []))
                    self.assert_no_record()

    def test_unreachable_path_is_reported_by_inspect(self):
        """UT-TC-607-flow-12b: inspect も終了コード 1 で同じ理由を返し、path を出さない。"""
        for name, path in self.unreachable.items():
            for fields in (("workspace",), ("executable",), ("workspace", "executable")):
                with self.subTest(path=name, fields=fields):
                    request, output = replace(self.request, **dict.fromkeys(fields, path)), StringIO()
                    with no_child_processes(), redirect_stdout(output):
                        code = cli.main(["inspect", "--workspace", str(request.workspace), "--executable", str(request.executable)])
                    report = json.loads(output.getvalue())
                    self.assertEqual((code, report["classification"], sorted(report["reasons"])),
                                     (1, "invalid", sorted(REASONS[field] for field in fields)))
                    self.assertNotIn(str(self.base), output.getvalue())

    def test_other_requests_run_after_an_unreachable_one(self):
        """UT-TC-607-flow-12c: 1回の呼出しの複数の依頼で、path を辿れない依頼だけが失敗し、後の依頼は実行する。"""
        run_in_order, first = require_attr("agy_delegate.runner", "run_in_order"), self.request
        broken = [replace(first, **{field: path}) for path in self.unreachable.values() for field in ("workspace", "executable")]
        with self.replayed_children():
            results = run_in_order([first, *broken, replace(first, prompt=self.new_conversation_prompt())])
        refused = [[REASONS["workspace"]], [REASONS["executable"]]]
        self.assertEqual([result.reasons for result in results], [[], *refused, *refused, []])
        self.assertEqual(self.counts, {"os": 2, "version": 2, "model": 2})


@unittest.skipIf(os.geteuid() == 0, "root は権限検査を回避するため")
class UnusableRequesterTest(RunFlowCase):
    def test_requester_that_cannot_hold_the_records_stops_by_a_fixed_reason(self):
        """UT-TC-607-flow-12d: 依頼元の中に lock と記録を置けなければ、子プロセスを起動せずに止まる。置けるように直せば、次の run が動く。"""
        place = self.workspace / "tmp"
        for name, arrange, restore, reason in (
                ("symlink", lambda: place.symlink_to(self.other), place.unlink, "record_path_symlink"),
                ("file", lambda: place.write_bytes(b""), place.unlink, "execution_io_error"),
                ("closed", lambda: place.mkdir(mode=0), place.rmdir, "execution_io_error"),
                ("read-only", lambda: self.records.mkdir(mode=0o500, parents=True), lambda: shutil.rmtree(place), "execution_io_error")):
            with self.subTest(place=name):
                arrange()
                try:
                    result = self.run_request()
                finally:
                    restore()
                self.assert_stopped(result, {reason})
                self.assertFalse(self.lock_file.exists(), "run lock に触れている")
        self.assertEqual(self.run_request().exit_code, 0)

    def test_request_that_cannot_be_observed_before_the_run_stops_by_a_fixed_reason(self):
        """UT-TC-607-flow-12e: directory が深すぎて差分を取れない依頼元（再帰の上限）と、在るが開けない brain。記録を残し、lock を放す。"""
        brain = self.workspace.with_name("brain")
        brain.mkdir(mode=0)
        self.addCleanup(brain.chmod, 0o700)
        too_deep = patch("agy_delegate.workspace_changes._snapshot_directory", side_effect=RecursionError)
        for cause, changes, reason in ((too_deep, {}, "workspace_snapshot_incomplete"),
                                       (nullcontext(), {"images": True, "brain": brain}, "brain_invalid")):
            with self.subTest(reason=reason), cause:
                self.counts.update(dict.fromkeys(self.counts, 0))
                result = self.run_request(**changes)
                self.assert_stopped(result, {reason}, os=1)
                self.assert_recorded(result)
                self.assert_locks_released()


if __name__ == "__main__":
    unittest.main()
