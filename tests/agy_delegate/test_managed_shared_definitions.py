"""UT-TC-607-managed（既存 module と共有する定義）: UT-TD-607-managed-33（F-607-118）。

private directory の辿り方は cohort_paths、N の接頭辞と distro の読み方は native_paths、字種 S は permission_rules、
SHA-256 の形は cohort_validation の1か所だけに置く。
"""

import ast
import unittest
from pathlib import Path
from unittest.mock import patch

from agy_delegate import cohort_paths
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.private_home import PrivateHomeCase

PACKAGE = Path(cohort_paths.__file__).parent
STATE_MODULE = "agy_delegate.managed_state_directory"
WALK = "held_private_state_directory"
# 字種 S の範囲の端（CJK 拡張 A の U+4DBF）を、整数・文字・escape のどの書き方でも見つける。
SAFE_RANGE_END = (0x4DBF, chr(0x4DBF), "\\" + "u4dbf")


def code_constants(module: Path) -> list:
    """docstring を除く定数（f-string の中の固定部分を含む）。"""
    tree = ast.parse(module.read_text(encoding="utf-8"))
    documentation = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
    return [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and id(node) not in documentation]


def modules_defining(*fragments) -> set[str]:
    """fragments のどれかを code の定数に持つ module の名前（文字列どうしは部分一致、他は等しい値）。"""
    def found(constant) -> bool:
        return any(value in constant if isinstance(constant, str) and isinstance(value, str) else value == constant
                   for value in fragments)
    return {module.name for module in PACKAGE.glob("*.py") if any(map(found, code_constants(module)))}


class SharedDefinitionTest(PrivateHomeCase):
    def held_directories(self):
        """(置き場の末尾, その directory を辿る context manager を作る関数)。"""
        return ((("managed", "v1"), require_attr(STATE_MODULE, "held_state_directory")),
                (("cohorts", "v1"), cohort_paths.held_cohort_directory))

    def test_both_private_directories_use_one_walk(self):
        """UT-TC-607-managed-33a: baseline と cohort の directory は、同じ辿り手に末尾の2要素だけを変えて渡す。"""
        walk = require_attr("agy_delegate.cohort_paths", WALK)
        for leaf, held in self.held_directories():
            with self.subTest(leaf=leaf), patch.object(cohort_paths, WALK, wraps=walk) as shared:
                with held(create=True):
                    pass
                self.assertEqual([call.args[0] for call in shared.call_args_list], [leaf])
                self.assertTrue(self.home.joinpath(".local/state/agy-delegate", *leaf).is_dir())

    def test_both_walks_check_the_same_policies_at_call_time(self):
        """UT-TC-607-managed-33b: どちらも cohort_paths._check_directory を呼出しの時点で引き、同じ順の policy で検査する。"""
        policies = {}
        for leaf, held in self.held_directories():
            with patch.object(cohort_paths, "_check_directory") as check, held(create=True):
                policies[leaf] = [call.args[1] for call in check.call_args_list]
        ancestors = len(self.home.parts) - 1
        expected = ["ancestor"] * ancestors + ["shared"] * 3 + ["private"] * 3
        self.assertEqual(policies, {("managed", "v1"): expected, ("cohorts", "v1"): expected})

    def test_each_value_form_has_one_definition(self):
        """UT-TC-607-managed-33c: N の接頭辞・distro の環境変数と字種・字種 S の範囲・SHA-256 の形を code に書く module は1つずつ。"""
        for name, fragments, owner in (("host", ("localhost",), "native_paths.py"),
                                       ("distro-variable", ("WSL_DISTRO_NAME",), "native_paths.py"),
                                       ("distro-characters", ("[A-Za-z0-9_.-]",), "native_paths.py"),
                                       ("safe-characters", SAFE_RANGE_END, "permission_rules.py"),
                                       ("sha256-form", ("[0-9a-f]{64}",), "cohort_validation.py")):
            with self.subTest(definition=name):
                self.assertEqual(modules_defining(*fragments), {owner})


if __name__ == "__main__":
    unittest.main()
