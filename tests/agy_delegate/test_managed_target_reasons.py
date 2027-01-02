"""UT-TC-607-managed（read_file・write_file の対象の組合せと理由）: UT-TD-607-managed-34（F-607-116）。

対象の数と有無で決まる理由と、対象 P だけで決まる理由（P_REASONS）を、対象の全組合せで落とさない（J11）。
共通の対象が1つで妥当なときは、command と deny をその N の管理形にし、他の理由が混ざらない入力にする。
"""

import itertools
import unittest

from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.permission_reason_cases import ASK, TOO_BROAD, UNRECOGNIZED
from tests.agy_delegate.settings_fixtures import expected_managed_form, global_document, native_root
from tests.agy_delegate.switch_case import MODULE, SwitchCase
from tests.agy_delegate.worktree_layouts import add_linked, make_main

VALID = ("workspace", "other", "absent")
P_REASONS = {**dict.fromkeys(VALID, frozenset()),
             **dict.fromkeys(("main", "inside-main", "parent", "holder", "unconfirmed", "unknown-existence"), {TOO_BROAD}),
             **dict.fromkeys(("foreign-distro", "dot-dot", "windows-path", "absent-trailing-dot"), {UNRECOGNIZED})}
EXTRAS = (({}, frozenset()), ({"ask": ["read_file(C:/x)"], "defaultMode": ["x"]}, {ASK, UNRECOGNIZED}))


class TargetReasonsTest(SwitchCase):
    def setUp(self):
        super().setUp()
        require_attr(MODULE, "switch_managed_permissions")
        (self.main / "sub").mkdir()
        holder = add_linked(self.main, self.base / "holder", "holder")
        add_linked(self.main, holder / "inner", "holder-inner")
        paths = {"workspace": self.workspace, "other": self.other, "absent": self.base / "absent", "main": self.main,
                 "inside-main": self.main / "sub", "parent": self.base, "holder": holder,
                 "unconfirmed": self.unconfirmed_root(), "unknown-existence": self.base / ("a" * 300),
                 "dot-dot": self.other / ".." / "wt-a", "absent-trailing-dot": self.base / "absent."}
        self.natives = {name: native_root(path) for name, path in paths.items()}
        self.natives |= {"foreign-distro": native_root(self.workspace, "Other.Distro"), "windows-path": "C:/Users/x"}
        self.assertEqual(set(self.natives), set(P_REASONS))

    def unconfirmed_root(self):
        """別の登録の gitdir が directory なので、内包を確かめられない linked root。"""
        repository = make_main(self.base / "second")
        root = add_linked(repository, self.base / "second-wt", "second-wt")
        (repository / ".git/worktrees/broken/gitdir").mkdir(parents=True)
        return root

    def permissions(self, reads, writes) -> dict:
        common = [name for name in reads if name in writes and name in VALID]
        form = expected_managed_form(self.natives[common[0] if len(common) == 1 else "workspace"])
        files = [f"{operation}({self.natives[name]})" for operation, names in (("read_file", reads), ("write_file", writes))
                 for name in names]
        return form | {"allow": files + [rule for rule in form["allow"] if rule.startswith("command(")]}

    def assert_combinations(self, combinations) -> None:
        """分類と切替が、対象ごとの理由・対象の数・片方の欠落・他の群の理由の和を返し、設定を書かない。"""
        for (reads, writes), (groups, extra) in itertools.product(combinations, EXTRAS):
            targets = {*reads, *writes}
            expected = set(extra).union(*(P_REASONS[name] for name in targets))
            expected |= {TOO_BROAD} if len(targets) > 1 else set()
            expected |= set() if reads and writes else {UNRECOGNIZED}
            if expected:
                with self.subTest(reads=reads, writes=writes, groups=tuple(groups)):
                    self.assert_document_refused(global_document(self.permissions(reads, writes) | groups), expected)

    def test_one_sided_targets(self):
        """UT-TC-607-managed-34a: read_file か write_file の片方だけ（と両方無し）。欠落の unrecognized と P の理由の両方を返す。"""
        self.assert_combinations([((), ())] + [sides for name in P_REASONS for sides in (((name,), ()), ((), (name,)))])

    def test_one_target_on_each_side(self):
        """UT-TC-607-managed-34b: read_file と write_file が1つずつの全組合せ（同じ対象を含む）。"""
        self.assert_combinations([((read,), (write,)) for read, write in itertools.product(P_REASONS, repeat=2)])

    def test_additional_target_beside_the_workspace(self):
        """UT-TC-607-managed-34c: W の管理形に、read_file か write_file の対象を1つ足す。"""
        extra = [name for name in P_REASONS if name != "workspace"]
        self.assert_combinations([sides for name in extra for sides in ((("workspace", name), ("workspace",)),
                                                                       (("workspace",), ("workspace", name)))])


if __name__ == "__main__":
    unittest.main()
