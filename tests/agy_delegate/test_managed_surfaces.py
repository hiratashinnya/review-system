"""UT-TC-607-managed（実行面 E と指示文 G）: UT-TD-607-managed-07〜10。対象は agy_delegate.managed_surfaces。

E の Python package の部分は、hook・gate の起動口から求めた import 閉包と集合として比べる（19件を期待値に書かない）。
閉包の計算の支援（tests/agy_delegate/hook_import_closure.py）の自己検査も同じ file に置く（2a の時点で通る）。
"""

import tempfile
import unittest
from pathlib import Path, PurePosixPath

from tests.agy_delegate.closure_repo_builder import BASE_CLOSURE, build_repo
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


class HookClosureSupportTest(unittest.TestCase):
    """UT-TD-607-managed-10（支援の自己検査）: 合成の W で (a)〜(d) の受理と (1)〜(5) の失敗を確かめる。"""

    def closure(self, **overrides):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        return hook_import_closure(build_repo(Path(temporary.name).resolve(), **overrides))

    def assert_problem(self, number: str, **overrides) -> None:
        packages, problems, _routes = self.closure(**overrides)
        self.assertTrue(any(problem.startswith(f"({number})") for problem in problems),
                        f"({number}) が出ない: {problems}")

    def test_accepted_forms_and_traversal(self):
        """UT-TC-607-managed-10a: (a)〜(d)・bash/setsid/source の辿り・到達しない script・-m の argv を閉包に入れる。"""
        packages, problems, routes = self.closure()
        self.assertEqual(problems, [])
        self.assertEqual(packages, BASE_CLOSURE)
        self.assertIn(".codex/hooks/ref.py", routes["theta"])
        self.assertIn("到達しない script", routes["iota"])

    def test_unknown_python_launch_forms_fail(self):
        """UT-TC-607-managed-10b: (1) python3 -c、標準入力の本文が不明、W にも標準ライブラリにも無い module。"""
        for body in ("python3 -c 'import alpha'\n", "printf x | python3 -\n", "python3 -m nosuchmodule\n"):
            with self.subTest(body=body):
                self.assert_problem("1", scripts={".claude/hooks/lonely.sh": "#!/bin/sh\n" + body})

    def test_inline_script_outside_b_and_d_fails(self):
        """UT-TC-607-managed-10c: (2) sys.path を変えずに W を import、先頭への挿入でない変更、構文の誤り。"""
        bodies = ("import alpha\n", "import sys\nsys.path.append('/x')\nimport alpha\n", "def (:\n")
        for code in bodies:
            with self.subTest(code=code):
                script = f"#!/bin/sh\npython3 - <<'PY'\n{code}PY\n"
                self.assert_problem("2", scripts={".claude/hooks/lonely.sh": script})

    def test_unresolvable_script_paths_fail(self):
        """UT-TC-607-managed-10d: (3) 解決できない変数・存在しない script・文字列で渡す shell の本文。"""
        for body in ('bash "$UNKNOWN_DIR/x.sh"\n', 'source "$(dirname "$0")/missing.sh"\n',
                     'bash -c "python3 -m alpha"\n', "cat <<'EOF'\nnever closed\n"):
            with self.subTest(body=body):
                self.assert_problem("3", scripts={".claude/hooks/lonely.sh": "#!/bin/sh\n" + body})

    def test_python_argv_not_in_m_package_form_fails(self):
        """UT-TC-607-managed-10e: (4) -m の無い argv、標準ライブラリの -m、展開・変数の -m。"""
        for argv in ("[sys.executable, 'tool.py']", "[sys.executable, '-m', 'unittest']",
                     "['python3', '-m', *SUITE]", "(sys.executable, '-m', name)"):
            with self.subTest(argv=argv):
                code = f"import subprocess\nimport sys\nSUITE = []\nname = 'x'\nsubprocess.run({argv})\n"
                self.assert_problem("4", packages={"beta/helper.py": code})

    def test_dynamic_launch_and_import_fail(self):
        """UT-TC-607-managed-10f: (5) shell=True・os.system・os.exec*・os.spawn*・runpy・importlib.import_module。"""
        for code in ("import subprocess\nsubprocess.run('x', shell=True)\n", "import os\nos.system('x')\n",
                     "import os\nos.execv('/bin/x', ['x'])\n", "import os\nos.spawnl(0, '/bin/x')\n",
                     "import runpy\nrunpy.run_module('x')\n", "import importlib\nimportlib.import_module('x')\n"):
            with self.subTest(code=code):
                self.assert_problem("5", packages={"beta/helper.py": code})


if __name__ == "__main__":
    unittest.main()
