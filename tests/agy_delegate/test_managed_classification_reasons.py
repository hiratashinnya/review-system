"""UT-TC-607-managed（分類の理由: ask・allow・command・corpus・E・G）: UT-TD-607-managed-17a〜17e。

対象は agy_delegate.managed_classification。入力と期待は classification_reason_inputs.py（切替の 20f と同じ入力）。
共通の前提は classification_case.py。
"""

import unittest

from tests.agy_delegate.classification_case import ClassificationCase


class ReasonTest(ClassificationCase):
    def test_ask_present(self):
        """UT-TC-607-managed-17a: ask が空でなければ settings_global_ask_present。"""
        self.assert_reason_inputs("17a")

    def test_allow_too_broad(self):
        """UT-TC-607-managed-17b: 対象が複数（W の中の部分 path を含む）・read と write の対象が違う・条件を満たさない既存 directory。"""
        self.assert_reason_inputs("17b")

    def test_command_not_read_only(self):
        """UT-TC-607-managed-17c: command の規則が管理形の2規則と違う（余分・欠落・改変・別の依頼元の N の2規則）。"""
        self.assert_reason_inputs("17c")

    def test_corpus_deny_missing(self):
        """UT-TC-607-managed-17d: 依頼元の doc-system-v2/nodes の deny が無ければ（別の N の deny に替えても）corpus_deny_missing。
        deny 群の省略は3種類とも無い。"""
        self.assert_reason_inputs("17d")

    def test_each_execution_and_instruction_deny_missing(self):
        """UT-TC-607-managed-17e: E・G の各要素の deny を1つずつ外すか別の依頼元の N の同じ要素に替えると、それぞれの理由。"""
        self.assert_reason_inputs("17e")


if __name__ == "__main__":
    unittest.main()
