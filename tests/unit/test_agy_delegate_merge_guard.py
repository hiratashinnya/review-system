"""#607 の「普段使いで止まらない」の退行を、本番の runtime の照合で検査するマージガード。"""

from agy_delegate.cohort_executable import executable_sha256
from agy_delegate.runtime import verify_runtime
from tests.unit.agy_runtime_cohort_fixture import RuntimeCohortFixture


class RuntimeMergeGuardTests(RuntimeCohortFixture):
    def test_production_runtime_has_no_unverified_stop_reasons(self):
        request = self.request
        with self.replayed_children():
            reasons = verify_runtime(request, executable_sha256(request.executable))

        self.assertEqual(
            reasons,
            [],
            "Issue #607: 正常な環境で、本番の設定・層・Windows helper・実行ファイルの照合が停止理由を返しました。"
            "検査の mock・skip・期待値の反転で回避しない。実機の確認は別に行う。"
            f"本番 runtime の停止理由: {reasons}",
        )
