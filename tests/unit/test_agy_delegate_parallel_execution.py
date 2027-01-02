"""1回の呼出しの依頼を入力の順に1件ずつ実行し、祖先と子孫を混ぜても依頼元の条件で1件ずつ判定する。"""

import json
import unittest
from dataclasses import replace
from unittest.mock import patch

from tests.agy_delegate.child_boundary import ChildBoundary
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.worktree_layouts import add_linked
from tests.unit.agy_delegate_fixtures import FakeWorkspace, run_synthetic, synthetic_success

CONTAINS, NOT_LINKED = "workspace_contains_other_worktree", "workspace_not_linked_worktree"


class ParallelExecutionTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)
        self.root = self.fake.workspace

    def run_in_order(self, requests, boundary=None):
        with patch("subprocess.run", side_effect=boundary or ChildBoundary(self.fake.executable)):
            return require_attr("agy_delegate.runner", "run_in_order")(requests)

    def request_from(self, workspace, identity="conversation-1"):
        return replace(self.fake.request(synthetic_success(identity)), workspace=workspace)

    def test_ancestor_and_descendant_are_judged_one_by_one(self):
        """登録済みの worktree を含む祖先と、root でない子孫だけが、それぞれの理由で失敗する。どちらの順でも残りは実行する。"""
        machine = self.fake.machine
        outer = machine.add_worktree("outer")
        inner = add_linked(machine.main, outer / "inner", "inner")
        plain = self.root / "plain"
        plain.mkdir()
        for name, qualified, refused, reason in (("registered", inner, outer, CONTAINS), ("plain", self.root, plain, NOT_LINKED)):
            for order in ((qualified, refused), (refused, qualified)):
                with self.subTest(case=name, first=order[0].name):
                    requests = [self.request_from(path, f"{name}-{order.index(qualified)}") for path in order]
                    results = self.run_in_order(requests)
                    self.assertEqual([result.reasons for result in results],
                                     [[] if path == qualified else [reason] for path in order])
                    self.assertEqual([result.agy_launches for result in results],
                                     [2 if path == qualified else 0 for path in order])
            self.assertFalse((refused / "tmp").exists())

    def test_requests_run_one_at_a_time_in_input_order_and_keep_records(self):
        other = self.fake.machine.add_worktree("wt-b")
        boundary, events = ChildBoundary(self.fake.executable), []
        for kind in ("os", "model"):
            boundary.before[kind] = lambda kind=kind: events.append((f"{kind} starts", boundary.calls[-1][2]["cwd"]))
        boundary.after["model"] = lambda: events.append(("model ends", boundary.calls[-1][2]["cwd"]))
        requests = [self.request_from(self.root, "a"), self.request_from(other, "b")]
        results = self.run_in_order(requests, boundary)
        self.assertEqual([result.conversation_id for result in results], ["a", "b"])
        self.assertTrue(all(result.exit_code == 0 for result in results))
        self.assertNotEqual(results[0].run_id, results[1].run_id)
        self.assertEqual(events, [(step, request.workspace) for request in requests
                                  for step in ("os starts", "model starts", "model ends")])
        self.assertLessEqual(results[0].finished_utc, results[1].accepted_utc)
        self.assertTrue(all((request.workspace / "tmp/agy" / result.run_id / "result.json").is_file()
                            for request, result in zip(requests, results)))

    def test_continuation_is_bound_to_the_workspace_and_rejects_legacy_summary(self):
        """会話の継続は依頼元だけで束縛する。permission_root の欄を持つ旧い記録は受け付けない。"""
        request = self.fake.request()
        self.assertEqual(run_synthetic(request).exit_code, 0)
        path = self.root / "tmp/agy/conversation-conversation-1.json"
        original = json.loads(path.read_text())
        self.assertEqual(original["workspace"], str(self.root))
        self.assertNotIn("permission_root", original)
        before = (self.root / "launch-count.txt").read_text()
        for change, reason in (({"permission_root": str(self.root)}, "conversation_record_missing_or_invalid"),
                               ({"workspace": str(self.root.parent)}, "conversation_workspace_mismatch")):
            path.write_text(json.dumps(original | change))
            result = run_synthetic(replace(request, conversation="conversation-1"))
            self.assertEqual(result.reasons, [reason])
        self.assertEqual((self.root / "launch-count.txt").read_text(), before)
