"""UT-TC-607-managed（同時に当たる理由の全件）: UT-TD-607-managed-31（F-607-116）。

葉 CP の「複数に当たれば全部を返す」を、依頼元 N に依らず決まる理由（ask_present・allow_too_broad・unrecognized）の併発で確かめる。
比較先の N が決まらない command と deny の理由は足さない（J11）。型の崩れた群からは規則を読まない（J23・J39）。
"""

import unittest

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.permission_reason_cases import ASK, COMMAND, CORPUS_MISSING, TOO_BROAD, UNRECOGNIZED
from tests.agy_delegate.settings_fixtures import CORPUS, expected_managed_form, global_document, native_root
from tests.agy_delegate.switch_case import MODULE, SwitchCase

UNKNOWN_GROUP = {"defaultMode": ["x"]}
UNKNOWN_OPERATION = "read_url(https://example.invalid)"


class ConcurrentReasonsTest(SwitchCase):
    def setUp(self):
        super().setUp()
        require_attr(MODULE, "switch_managed_permissions")
        native, other = native_root(self.workspace), native_root(self.other)
        self.complete = expected_managed_form(native)
        self.ask = {"ask": [f"read_file({native})"]}
        self.reads, self.writes = f"read_file({native})", f"write_file({native})"
        self.two_roots = {"allow": [*self.complete["allow"], f"read_file({other})", f"write_file({other})"]}
        self.corpus = f"write_file({native}/{CORPUS})"

    def without(self, group, *rules) -> dict:
        return {group: [rule for rule in self.complete[group] if rule not in rules]}

    def assert_reasons(self, cases) -> None:
        """分類と切替が同じ理由の集合を返し、設定を書かない（switch_case の assert_document_refused）。"""
        for name, changes, expected in cases:
            with self.subTest(case=name):
                self.assert_document_refused(global_document(self.complete | changes), expected)

    def test_ask_with_incomplete_or_unknown_permissions(self):
        """UT-TC-607-managed-31a: ask の規則と、allow の read・write・群の欠落、未知の群・操作の併発は両方を返す。"""
        without_allow = {key: value for key, value in (self.complete | self.ask).items() if key != "allow"}
        self.assert_reasons([
            ("no-read", self.ask | self.without("allow", self.reads), {ASK, UNRECOGNIZED}),
            ("no-write", self.ask | self.without("allow", self.writes), {ASK, UNRECOGNIZED}),
            ("empty-allow", self.ask | {"allow": []}, {ASK, UNRECOGNIZED}),
            ("unknown-group", self.ask | UNKNOWN_GROUP, {ASK, UNRECOGNIZED}),
            ("unknown-operation", self.ask | {"allow": [*self.complete["allow"], UNKNOWN_OPERATION]}, {ASK, UNRECOGNIZED})])
        with self.subTest(case="no-allow-group"):
            self.assert_document_refused(global_document(without_allow), {ASK, UNRECOGNIZED})

    def test_too_broad_with_other_independent_reasons(self):
        """UT-TC-607-managed-31b: 複数の対象か条件を満たさない既存の P と、ask・未知の群と操作・片方の欠落の併発は全部を返す。"""
        main = expected_managed_form(native_root(self.main))
        split = {"allow": [*self.two_roots["allow"][:1], *self.two_roots["allow"][-1:]]}
        self.assert_reasons([
            ("two-roots-ask", self.two_roots | self.ask, {TOO_BROAD, ASK}),
            ("two-roots-unknown-group", self.two_roots | UNKNOWN_GROUP, {TOO_BROAD, UNRECOGNIZED}),
            ("two-roots-unknown-allow", {"allow": [*self.two_roots["allow"], UNKNOWN_OPERATION]},
             {TOO_BROAD, UNRECOGNIZED}),
            ("two-roots-unknown-deny", self.two_roots | {"deny": [*self.complete["deny"], "fetch(x)"]},
             {TOO_BROAD, UNRECOGNIZED}),
            ("split-roots-unknown-group", split | UNKNOWN_GROUP, {TOO_BROAD, UNRECOGNIZED}),
            ("two-reads-no-write", {"allow": [r for r in self.two_roots["allow"] if not r.startswith("write_file(")]},
             {TOO_BROAD, UNRECOGNIZED}),
            ("main-unknown-group", main | UNKNOWN_GROUP, {TOO_BROAD, UNRECOGNIZED}),
            ("main-ask-unknown-group", main | self.ask | UNKNOWN_GROUP, {TOO_BROAD, ASK, UNRECOGNIZED}),
            ("all", self.two_roots | self.ask | UNKNOWN_GROUP, {TOO_BROAD, ASK, UNRECOGNIZED})])

    def test_malformed_group_with_reasons_of_other_groups(self):
        """UT-TC-607-managed-31c: ある群の型が崩れていても、読める群から決まる理由は返す。崩れた群の規則は理由にしない。"""
        self.assert_reasons([
            ("ask-with-deny-object", self.ask | {"deny": {}}, {ASK, UNRECOGNIZED}),
            ("ask-with-allow-string", self.ask | {"allow": "x"}, {ASK, UNRECOGNIZED}),
            ("two-roots-with-deny-null", self.two_roots | {"deny": None}, {TOO_BROAD, UNRECOGNIZED}),
            ("two-roots-with-ask-item", self.two_roots | {"ask": [1]}, {TOO_BROAD, UNRECOGNIZED}),
            ("command-with-deny-string", self.without("allow", self.complete["allow"][-1]) | {"deny": "x"},
             {COMMAND, UNRECOGNIZED}),
            ("corpus-with-ask-null", self.without("deny", self.corpus) | {"ask": None}, {CORPUS_MISSING, UNRECOGNIZED}),
            ("ask-rule-with-item", {"ask": [*self.ask["ask"], 1]}, {UNRECOGNIZED})])


if __name__ == "__main__":
    unittest.main()
