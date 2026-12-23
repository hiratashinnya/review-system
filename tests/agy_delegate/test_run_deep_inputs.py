"""UT-TC-607-flow-15（再帰の上限より深い依頼元と応答でも、run は例外を外へ出さず、記録を残す）。UT-TD-607-flow の 2. と 4. の R13。"""

import json
import sys
import unittest
from pathlib import Path

from tests.agy_delegate.run_flow_case import RunFlowCase
from tests.unit.agy_delegate_fixtures import synthetic_success


def deepen(directory: Path, depth: int) -> None:
    """directory/d/d/… を depth 段作る。長すぎる path を渡さないように、外側の段を後から被せる。"""
    inner, outer = directory / "d", directory / "outer"
    inner.mkdir()
    for _ in range(depth):
        outer.mkdir()
        inner.rename(outer / "d")
        outer.rename(inner)


def flatten(directory: Path) -> None:
    """deepen の段を外側から外す。深い directory のままでは、一時 directory の片付けが再帰の上限に達する版がある。"""
    inner, outer = directory / "d", directory / "outer"
    while (inner / "d").exists():
        (inner / "d").rename(outer)
        inner.rmdir()
        outer.rename(inner)


class DeepInputTest(RunFlowCase):
    def test_requester_deeper_than_the_recursion_limit(self):
        """UT-TC-607-flow-15a: 差分を取れなければ固定の理由で止まり、取れる作りなら成功する。どちらでも記録を残し、lock を放す。"""
        self.addCleanup(flatten, self.workspace)
        deepen(self.workspace, sys.getrecursionlimit())
        result = self.run_request()
        if result.reasons:
            self.assert_stopped(result, {"workspace_snapshot_incomplete"}, os=1)
        else:
            self.assertEqual(result.exit_code, 0)
        self.assert_recorded(result)
        self.assert_locks_released()

    def test_reply_nested_deeper_than_the_recursion_limit(self):
        """UT-TC-607-flow-15b: 読めても、記録に写すと再帰の上限に達する入れ子の応答。固定の名前の理由で失敗する（どの理由かは固定しない）。"""
        nested = "[" * 5000 + "]" * 5000
        output = json.dumps(synthetic_success()).replace('"denied_actions": []', '"denied_actions": ' + nested)
        result = self.run_request(prompt=json.dumps({"stdout": output}))
        self.assertEqual(result.exit_code, 1)
        for reason in result.reasons:
            self.assertRegex(reason, r"\A[a-z0-9_]+(:[a-z_]+)?\Z")
        self.assert_recorded(result)
        self.assert_locks_released()


if __name__ == "__main__":
    unittest.main()
