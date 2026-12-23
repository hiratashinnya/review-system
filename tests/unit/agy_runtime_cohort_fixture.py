"""production の経路（分類・baseline・helper の照合・lock・切替）を通し、子プロセスの起動だけを差し替える fixture。"""

import itertools
import json
from dataclasses import replace
from unittest.mock import patch

from agy_delegate.runner import run
from tests.agy_delegate.child_boundary import ChildBoundary
from tests.agy_delegate.synthetic_machine import SyntheticMachine, new_request
from tests.unit.agy_delegate_fixtures import FAKE, synthetic_success
from tests.unit.test_agy_delegate_cohort_fixtures import CohortStoreFixture


class RuntimeCohortFixture(CohortStoreFixture):
    """self.workspace（依頼元）・self.exe・self.files（設定の3層）は、run が止まらない状態で用意する。

    self.boundary が Windows helper の偽の応答と起動の差替えで、self.counts は起動の種類ごとの数。
    """

    def setUp(self):
        super().setUp()
        self.machine = SyntheticMachine(self, FAKE)
        self.workspace, self.exe = self.machine.workspace, self.machine.executable
        self.files = self.machine.layers
        self.profile = self.exe.parents[4]
        self.boundary = ChildBoundary(self.exe)
        self.counts = self.boundary.counts
        self._conversations = itertools.count(2)

    @property
    def request(self):
        return new_request(workspace=self.workspace, executable=self.exe, print_timeout=1, caller_state="ready",
                           prompt=json.dumps({"output": synthetic_success()}))

    def new_conversation_prompt(self) -> str:
        """agy が新しい会話 ID を返す依頼（同じ依頼元の2件目からは、前と違う ID が要る）。"""
        return json.dumps({"output": synthetic_success(f"conversation-{next(self._conversations)}")})

    def windows_reply(self, nonce: str) -> dict:
        return self.boundary.windows_reply(nonce)

    def replayed_children(self):
        return patch("subprocess.run", side_effect=self.boundary)

    def run_request(self, **changes):
        request = replace(self.request, **changes)
        with self.replayed_children():
            return run(request)
