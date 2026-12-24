"""run の流れの試験の共通の前提（合成のマシン・起動の差替え・lock と記録の観測）。試験の支援。

対象は agy_delegate.runner の run と run_in_order。検査を差し替えず、subprocess.run だけを差し替えて production の経路を通す。
"""

import json
from dataclasses import asdict
from pathlib import Path

from agy_delegate.managed_classification import classify_global_permissions
from tests.agy_delegate.managed_support import reason_set
from tests.agy_delegate.run_lock_case import RunLockCase
from tests.agy_delegate.settings_fixtures import expected_managed_form, native_root
from tests.unit.agy_runtime_cohort_fixture import RuntimeCohortFixture

NO_LAUNCH = {"os": 0, "version": 0, "model": 0}
WORKSPACE_ATTEMPT = {"lock": "workspace", "blocking": False, "acquired": True}
RUN_ATTEMPT = {"lock": "run", "blocking": False, "acquired": True}


class RunFlowCase(RuntimeCohortFixture, RunLockCase):
    """self.other は依頼元の条件を満たす別の worktree、self.global_file は global の settings.json。"""

    def setUp(self):
        super().setUp()
        self.other = self.machine.add_worktree("wt-b")
        self.global_file = self.files["global"]
        self.records = self.workspace / "tmp/agy"
        self.workspace_lock = self.records / "workspace.lock"

    def form(self, requester: Path) -> dict:
        return expected_managed_form(native_root(requester))

    def write_root(self) -> Path | None:
        """現在の global が管理形なら、その依頼元。"""
        return classify_global_permissions(self.global_file).write_root

    def assert_stopped(self, result, expected, **launched) -> None:
        """理由が expected と一致し、起動した子プロセスが launched だけで、起動の数の記録もそれに合う。"""
        self.assertEqual(reason_set(self, result.reasons), set(expected))
        self.assertEqual(result.exit_code, 1)
        self.assertEqual(self.counts, NO_LAUNCH | launched)
        prompts = launched.get("model", 0)
        self.assertEqual((result.agy_launches, result.agy_prompt_launches), (launched.get("version", 0) + prompts, prompts))
        if not prompts:
            self.assertEqual((result.conversation_id, result.agy_started_utc, result.agy_finished_utc), (None,) * 3)
            self.assertEqual((result.settings_sha256_at_launch, result.settings_sha256_at_exit), (None, None))

    def assert_recorded(self, result) -> None:
        """実行記録が、返した Result の全欄と依頼元を持つ。"""
        saved = json.loads((self.records / result.run_id / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, asdict(result) | {"workspace": str(self.workspace)})

    def assert_no_record(self) -> None:
        """実行記録も会話記録も無く、run の directory も作っていない。"""
        entries = [path.name for path in self.records.iterdir()] if self.records.exists() else []
        self.assertEqual([name for name in entries if name != self.workspace_lock.name], [])

    def assert_locks_released(self) -> None:
        self.assertFalse(self.is_held())
        self.assertFalse(self.workspace_lock.exists())
