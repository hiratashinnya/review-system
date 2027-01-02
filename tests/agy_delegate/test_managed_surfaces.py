"""UT-TC-607-managed（実行面 E と指示文 G）: UT-TD-607-managed-07〜09。対象は agy_delegate.managed_surfaces。

E の Python package の部分は、hook・gate の起動口から求めた import 閉包と集合として比べる（19件を期待値に書かない）。
閉包の計算の支援（tests/agy_delegate/hook_import_closure.py）の自己検査は test_support_hook_closure.py。
"""

import unittest
from pathlib import Path, PurePosixPath

from tests.agy_delegate.hook_import_closure import hook_import_closure
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.settings_fixtures import CP_EXECUTION_NON_PACKAGES, CP_INSTRUCTION_PATHS

MODULE = "agy_delegate.managed_surfaces"
REPO_ROOT = Path(__file__).resolve().parents[2]


class SurfaceConstantsTest(unittest.TestCase):
    def test_instruction_paths_are_the_seven_of_cp(self):
        """UT-TC-607-managed-07a: 指示文 G は CP の7件と集合として一致し、重複が無い。"""
        instruction = list(require_attr(MODULE, "AGENT_INSTRUCTION_PATHS"))
        self.assertEqual(set(instruction), CP_INSTRUCTION_PATHS)
        self.assertEqual(len(instruction), len(CP_INSTRUCTION_PATHS))

    def test_execution_surface_shape(self):
        """UT-TC-607-managed-08a: E は W の root からの相対名で、重複・絶対・..・末尾 / が無く、4件を含み G と交わらない。"""
        execution = list(require_attr(MODULE, "EXECUTION_SURFACE_PATHS"))
        instruction = set(require_attr(MODULE, "AGENT_INSTRUCTION_PATHS"))
        self.assertEqual(len(set(execution)), len(execution))
        for item in execution:
            with self.subTest(item=item):
                self.assertIsInstance(item, str)
                self.assertTrue(item and not item.startswith("/") and not item.endswith("/"))
                self.assertNotIn("\\", item)
                self.assertNotIn("..", PurePosixPath(item).parts)
        self.assertLessEqual(CP_EXECUTION_NON_PACKAGES, set(execution))
        self.assertEqual(set(execution) & instruction, set())

    def test_execution_packages_equal_hook_import_closure(self):
        """UT-TC-607-managed-09a: E の Python package の部分が起動口からの import 閉包と一致（不足も余分も失敗）。"""
        execution = set(require_attr(MODULE, "EXECUTION_SURFACE_PATHS"))
        packages, problems, routes = hook_import_closure(REPO_ROOT)
        self.assertEqual(problems, [], "閉包を求められない形がある")
        declared = execution - CP_EXECUTION_NON_PACKAGES
        missing = {name: routes[name] for name in sorted(packages - declared)}
        self.assertEqual(missing, {}, "E に足りない package（値は起動口からの経路）")
        self.assertEqual(sorted(declared - packages), [], "閉包に無い余分な package")


class HookClosureOnRepositoryTest(unittest.TestCase):
    def test_closure_of_repository_is_computable(self):
        """UT-TC-607-managed-09b（支援）: 実リポジトリの起動口から閉包を求められ、各 package が W の root 直下にある。"""
        packages, problems, routes = hook_import_closure(REPO_ROOT)
        self.assertEqual(problems, [])
        self.assertTrue(packages)
        for name in packages:
            self.assertTrue((REPO_ROOT / name / "__init__.py").is_file(), name)
            self.assertIn(name, routes)


if __name__ == "__main__":
    unittest.main()
