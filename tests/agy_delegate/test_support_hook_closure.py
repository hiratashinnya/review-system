"""閉包の計算の支援（tests/agy_delegate/hook_import_closure.py）の自己検査: UT-TD-607-managed-10。

TC ではない（対象 module を使わないので 2a でも通る）。合成の W で (a)〜(d) の受理と辿り方、(1)〜(5) の失敗を確かめる。
"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.closure_repo_builder import BASE_CLOSURE, build_repo
from tests.agy_delegate.hook_import_closure import hook_import_closure

LONELY = ".claude/hooks/lonely.sh"


class HookClosureSupportTest(unittest.TestCase):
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
        """UT-TC-607-managed-10b: (1) python3 -c、標準入力の本文が不明、W にも標準ライブラリにも無い module（前置きのコマンドの後を含む）、
        変数で指した python、eval の文字列。"""
        for body in ("python3 -c 'import alpha'\n", "printf x | python3 -\n", "python3 -m nosuchmodule\n",
                     "nice python3 -c 'import alpha'\n", "/usr/bin/env python3 -m nosuchmodule\n",
                     '"$PYTHON" -m kappa\n', "${PYTHON:-python3} -m kappa\n", 'eval "python3 -m kappa"\n'):
            with self.subTest(body=body):
                self.assert_problem("1", scripts={LONELY: "#!/bin/sh\n" + body})

    def test_python_after_other_commands_is_followed(self):
        """UT-TC-607-managed-10g: 既知の前置き以外のコマンド（nice・flock 等）と W の外の path（/usr/bin/env）の後の起動も辿る。"""
        bodies = ("nice python3 -m kappa\n", "/usr/bin/env python3 -m kappa\n", 'flock "$LOCK" python3 -m kappa\n',
                  "stdbuf -oL python3 -m kappa\n", "xargs -0 python3 -m kappa < /dev/null\n",
                  "sudo -u nobody python3 -m kappa\n", "nice -n 5 /usr/bin/env python3 -P -m kappa\n",
                  'nice bash "$CLAUDE_PROJECT_DIR/tools/k.sh"\n')
        for body in bodies:
            with self.subTest(body=body):
                scripts = {LONELY: "#!/bin/sh\npython3 -m iota\n" + body, "tools/k.sh": "#!/bin/sh\npython3 -m kappa\n"}
                packages, problems, _routes = self.closure(scripts=scripts)
                self.assertEqual(problems, [])
                self.assertEqual(packages, BASE_CLOSURE | {"kappa"})

    def test_inline_script_outside_b_and_d_fails(self):
        """UT-TC-607-managed-10c: (2) sys.path を変えずに W を import、先頭への挿入でない変更、構文の誤り。"""
        bodies = ("import alpha\n", "import sys\nsys.path.append('/x')\nimport alpha\n", "def (:\n")
        for code in bodies:
            with self.subTest(code=code):
                script = f"#!/bin/sh\npython3 - <<'PY'\n{code}PY\n"
                self.assert_problem("2", scripts={LONELY: script})

    def test_unresolvable_script_paths_fail(self):
        """UT-TC-607-managed-10d: (3) 解決できない変数・存在しない script・文字列で渡す shell の本文。"""
        for body in ('bash "$UNKNOWN_DIR/x.sh"\n', 'source "$(dirname "$0")/missing.sh"\n',
                     'bash -c "python3 -m alpha"\n', "cat <<'EOF'\nnever closed\n", 'nice sh -c "python3 -m alpha"\n'):
            with self.subTest(body=body):
                self.assert_problem("3", scripts={LONELY: "#!/bin/sh\n" + body})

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
