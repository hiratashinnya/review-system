"""UT-TC-607-managed（分類の各理由での切替）: UT-TD-607-managed-20f。対象は agy_delegate.managed_switch の switch_managed_permissions。

入力と期待は、分類の 17a〜17f・18a と同じ classification_reason_inputs.py。共通の前提は switch_case.py。
"""

import unittest

from tests.agy_delegate.classification_reason_inputs import reason_inputs
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.settings_fixtures import global_document
from tests.agy_delegate.switch_case import MODULE, SwitchCase


class SwitchReasonTest(SwitchCase):
    def test_switch_returns_each_classification_reason(self):
        """UT-TC-607-managed-20f: 分類の各理由（ask・allow・command・corpus・E・G・未知の差・複数）でも書かず、分類と同じ理由を返す。"""
        require_attr(MODULE, "switch_managed_permissions")
        for branch, cases in reason_inputs(self.main, self.base, self.workspace, self.other).items():
            for name, permissions, expected in cases:
                with self.subTest(branch=branch, case=name):
                    self.assert_document_refused(global_document(permissions), expected)


if __name__ == "__main__":
    unittest.main()
