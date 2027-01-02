"""同じ依頼元の依頼の1件ずつの完走と、前の依頼が lock を解放してから次を始めること（lock を待たない）。"""

import io
import json
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from unittest.mock import call, patch

from agy_delegate.cli import main
from agy_delegate.types import Result
from tests.agy_delegate.child_boundary import ChildBoundary
from tests.agy_delegate.managed_support import require_attr
from tests.unit.agy_delegate_fixtures import FakeWorkspace, synthetic_success

LOCK_REASONS = {"workspace_lock_busy", "agy_run_lock_busy"}


class WorkspaceBatchTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)

    def test_two_prompts_longer_than_ten_seconds_finish_through_cli(self):
        """1件目の実行が10秒を超えても（起動の間に進めた時計で示す。実時間は待たない）、2件目は1件目の lock の解放の後に始まる。"""
        request = self.fake.request()
        lock = self.fake.workspace / "tmp/agy/workspace.lock"
        boundary, clock, held = ChildBoundary(self.fake.executable), [0.0], []

        def eleven_seconds_pass():
            clock[0] += 11
        boundary.before = {"os": lambda: held.append(lock.is_dir()), "model": eleven_seconds_pass}
        arguments = ["run", "--workspace", str(self.fake.workspace), "--executable", str(request.executable),
                     "--print-timeout", "12", "--caller-state", "ready"]
        for identity in ("first", "second"):
            arguments += ["--prompt", json.dumps({"output": synthetic_success(identity)})]
        output = io.StringIO()
        # time.sleep は差し替えない: 子の終了を待つ subprocess も呼ぶ。lock を待たないことは試行の記録で見る。
        with patch("subprocess.run", side_effect=boundary), patch("time.monotonic", side_effect=lambda: clock[0]), \
                redirect_stdout(output):
            self.assertEqual(main(arguments), 0)
        results = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual([result["conversation_id"] for result in results], ["first", "second"])
        self.assertTrue(all(result["classification"] == "success_candidate" for result in results))
        self.assertTrue(all(LOCK_REASONS.isdisjoint(result["reasons"]) for result in results))
        self.assertEqual([[attempt["acquired"] for attempt in result["lock_attempts"]] for result in results], [[True] * 2] * 2)
        self.assertEqual(held, [True, True])
        self.assertFalse(lock.exists())

    def test_requests_of_one_workspace_run_one_by_one_in_input_order(self):
        run_in_order = require_attr("agy_delegate.runner", "run_in_order")
        requests = [replace(self.fake.request(), print_timeout=timeout) for timeout in (12, 30, 5)]
        outcomes = [Result(name) for name in ("first", "second", "third")]
        with patch("agy_delegate.runner._run", side_effect=outcomes) as run:
            self.assertEqual(run_in_order(requests), outcomes)
        self.assertEqual(run.call_args_list, [call(request) for request in requests])
