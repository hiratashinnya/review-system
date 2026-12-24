"""api_contract の契約検査。"""

import inspect
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import fields, replace
from unittest.mock import patch

from agy_delegate import runner
from agy_delegate.cli import main
from agy_delegate.types import Request, Result
from tests.agy_delegate.managed_support import require_attr
from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic


class ApiContractTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)

    def args(self):
        request = self.fake.request()
        return ["run", "--workspace", str(request.workspace),
                "--executable", str(request.executable), "--prompt", "text", "--print-timeout", "1"]

    def test_caller_missing_stopped_invalid_and_ready(self):
        for state, reason in ((None, "caller_state_unverified"), ("stopped", "caller_stopped"),
                              ("unknown", "caller_state_unverified")):
            result = run_synthetic(replace(self.fake.request(), caller_state=state))
            self.assertIn(reason, result.reasons)
        self.assertFalse((self.fake.workspace / "launched.json").exists())
        stderr = io.StringIO()
        with redirect_stderr(stderr), self.assertRaises(SystemExit):
            main(self.args())
        self.assertIn("--caller-state", stderr.getvalue())
        self.assertEqual(run_synthetic(self.fake.request()).exit_code, 0)

    def test_production_api_has_no_verifier_injection_or_inert_fields(self):
        run_in_order = require_attr("agy_delegate.runner", "run_in_order")
        self.assertEqual(list(inspect.signature(runner.run).parameters), ["request"])
        self.assertEqual(list(inspect.signature(run_in_order).parameters), ["requests"])
        self.assertFalse(hasattr(runner, "run_parallel"))
        with self.assertRaises(TypeError):
            runner.run(self.fake.request(), runtime_verifier=lambda _: [])
        self.assertEqual({"writes", "settings", "permission_root"} & {field.name for field in fields(Request)}, set())
        self.assertNotIn("completed", {field.name for field in fields(Result)})

    def test_cli_multiple_prompts_reach_api_and_report_each_failure(self):
        require_attr("agy_delegate.cli", "run_in_order")
        outcomes = [Result("one", classification="success_candidate"), Result("two", reasons=["failure"])]
        stdout = io.StringIO()
        with patch("agy_delegate.cli.run_in_order", return_value=outcomes) as child, redirect_stdout(stdout):
            code = main(self.args() + ["--caller-state", "ready", "--prompt", "other"])
        self.assertEqual(code, 1)
        self.assertEqual([json.loads(line)["run_id"] for line in stdout.getvalue().splitlines()],
                         ["one", "two"])
        self.assertEqual([r.prompt for r in child.call_args.args[0]], ["text", "other"])
        self.assertEqual({r.workspace for r in child.call_args.args[0]}, {self.fake.workspace})
        self.assertEqual((len(child.call_args.args), child.call_args.kwargs), (1, {}))

    def test_multiple_prompts_with_a_conversation_are_an_argument_error(self):
        stderr = io.StringIO()
        with patch("agy_delegate.cli.run") as run, redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
            main(self.args() + ["--caller-state", "ready", "--prompt", "other", "--conversation", "conversation-1"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("--conversation", stderr.getvalue().splitlines()[-1])
        run.assert_not_called()
