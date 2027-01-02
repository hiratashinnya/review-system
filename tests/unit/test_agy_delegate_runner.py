"""fake 子プロセス経由の起動禁止、失敗、継続、複数の依頼、画像差分。"""

import json
import subprocess
import unittest
from dataclasses import replace
from unittest.mock import patch

from agy_delegate.records import state_root
from tests.agy_delegate.child_boundary import ChildBoundary, raising
from tests.agy_delegate.managed_support import require_attr
from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic, synthetic_success


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)

    def execute(self, request, prompt_error=None):
        """prompt_error を渡すと、依頼を渡す agy の起動そのもの（継続の印の後）を失敗させる。"""
        boundary = ChildBoundary(request.executable)
        if prompt_error:
            boundary.before["model"] = raising(prompt_error)
        return run_synthetic(request, boundary)

    def test_production_unverified_never_launches(self):
        """baseline を記録していない（setup apply の前の）マシン。"""
        (self.fake.state_directory / "baseline.json").unlink()
        result = self.execute(self.fake.request())
        self.assertEqual((result.reasons, result.agy_launches), (["settings_baseline_missing"], 0))
        self.assertFalse((self.fake.workspace / "launched.json").exists())

    def test_bad_permissions_stopped_caller_and_bad_environment_never_launch(self):
        request = self.fake.request()
        cases = [replace(request, caller_state="stopped"), replace(request, print_timeout=0),
                 replace(request, executable=self.fake.workspace / "missing")]
        for candidate in cases:
            self.assertNotEqual(self.execute(candidate).exit_code, 0)
        self.fake.machine.layers["global"].write_text("{}")
        self.assertNotEqual(self.execute(request).exit_code, 0)
        self.assertFalse((self.fake.workspace / "launched.json").exists())

    def test_fake_denied_error_timeout_invalid_json_and_partial_response(self):
        variants = [dict(output=synthetic_success() | {"denied_actions": [{"action": "command", "display_name": "RunCommand"}]}),
                    dict(output=synthetic_success() | {"status": "ERROR"}),
                    dict(output=synthetic_success(), stderr="[agy] print timeout"),
                    dict(stdout="{"), dict(output=synthetic_success(), exit=4)]
        for data in variants:
            result = self.execute(replace(self.fake.request(), prompt=json.dumps(data)))
            self.assertNotEqual(result.exit_code, 0)
            self.assertEqual(result.classification != "success_candidate", result.exit_code != 0)
        launches = (self.fake.workspace / "launch-count.txt").read_text().splitlines()
        self.assertEqual(len(launches), len(variants))

    def test_outer_timeout_preserves_partial_output(self):
        timeout = subprocess.TimeoutExpired(["fake"], 1, output=json.dumps(synthetic_success()).encode())
        result = self.execute(self.fake.request(), timeout)
        self.assertTrue(result.truncated)
        self.assertIn("process_timeout", result.reasons)
        self.assertEqual(result.response, "result")
        self.assertNotEqual(result.exit_code, 0)

    def test_flags_precede_prompt_and_cwd_is_explicit(self):
        result = self.execute(self.fake.request())
        self.assertEqual(result.exit_code, 0)
        argv = json.loads((self.fake.workspace / "launched.json").read_text())
        self.assertLess(argv.index("--output-format"), argv.index("-p"))
        self.assertLess(argv.index("--print-timeout"), argv.index("-p"))
        self.assertNotIn("--dangerously-skip-permissions", argv)

    def test_continuation_failure_blocks_previous_success(self):
        self.assertEqual(self.execute(self.fake.request()).exit_code, 0)
        continued = self.fake.request(synthetic_success() | {"denied_actions": [{"action": "command", "display_name": "RunCommand"}]},
                                      conversation="conversation-1")
        self.assertNotEqual(self.execute(continued).exit_code, 0)
        blocked = self.execute(self.fake.request(conversation="conversation-1"))
        self.assertIn("conversation_previous_failure", blocked.reasons)
        unknown = self.execute(self.fake.request(conversation="unknown"))
        self.assertIn("conversation_record_missing_or_invalid", unknown.reasons)

    def test_workspace_record_mismatch_and_lock_fail_closed(self):
        self.execute(self.fake.request())
        root = state_root(self.fake.workspace)
        record = root / "conversation-conversation-1.json"
        data = json.loads(record.read_text())
        data["workspace"] = "/different"
        record.write_text(json.dumps(data))
        self.assertIn("conversation_workspace_mismatch", self.execute(
            self.fake.request(conversation="conversation-1")).reasons)
        (root / "workspace.lock").mkdir()
        with patch("time.sleep", side_effect=AssertionError("waited_for_lock")):
            busy = self.execute(self.fake.request())
        self.assertEqual((busy.reasons, busy.agy_launches), (["workspace_lock_busy"], 0))
        self.assertTrue((root / "workspace.lock").is_dir())

    def test_child_io_failure_releases_lock(self):
        result = self.execute(self.fake.request(), OSError("private path"))
        self.assertIn("execution_io_error", result.reasons)
        self.assertFalse((state_root(self.fake.workspace) / "workspace.lock").exists())

    def test_exception_and_mismatched_return_block_continuation(self):
        self.execute(self.fake.request())
        self.execute(self.fake.request(conversation="conversation-1"), OSError("failure"))
        blocked = self.execute(self.fake.request(conversation="conversation-1"))
        self.assertIn("conversation_previous_failure", blocked.reasons)
        new = self.fake.request(synthetic_success("new"))
        self.assertEqual(self.execute(new).exit_code, 0)
        changed = self.execute(self.fake.request(synthetic_success("changed"), conversation="new"))
        self.assertIn("conversation_return_mismatch", changed.reasons)

    def test_parallel_results_are_separate_and_failures_not_hidden(self):
        other = self.fake.machine.add_worktree("wt-b")
        requests = [self.fake.request(),
                    replace(self.fake.request(synthetic_success("other") | {"status": "ERROR"}), workspace=other)]
        with patch("subprocess.run", side_effect=ChildBoundary(self.fake.executable)):
            results = require_attr("agy_delegate.runner", "run_in_order")(requests)
        self.assertEqual([(r.exit_code, r.conversation_id) for r in results], [(0, "conversation-1"), (1, "other")])
        self.assertNotEqual(results[0].run_id, results[1].run_id)

    def test_new_image_collection_and_continuation_ignore_old_image(self):
        image = self.fake.brain / "conversation-1" / "new.jpg"
        payload = dict(output=synthetic_success(), image=str(image))
        request = replace(self.fake.request(images=True, brain=self.fake.brain), prompt=json.dumps(payload))
        first = self.execute(request)
        self.assertEqual(first.exit_code, 0)
        self.assertEqual(len(first.artifacts), 1)
        second = self.execute(self.fake.request(conversation="conversation-1", images=True, brain=self.fake.brain))
        self.assertIn("image_missing", second.reasons)
        self.assertNotEqual(second.exit_code, 0)

    def test_failure_images_are_diagnostic_only(self):
        image = self.fake.brain / "conversation-1" / "new.jpg"
        payload = dict(output=synthetic_success() | {"status": "ERROR"}, image=str(image))
        result = self.execute(replace(self.fake.request(images=True, brain=self.fake.brain),
                                      prompt=json.dumps(payload)))
        self.assertEqual(len(result.artifacts), 1)
        self.assertEqual(result.classification != "success_candidate", result.exit_code != 0)
        self.assertNotEqual(result.exit_code, 0)
