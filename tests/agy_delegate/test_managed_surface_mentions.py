"""UT-TC-607-managed（hook の置き場に名前が出る directory と実行面 E）: UT-TD-607-managed-37。対象は agy_delegate.managed_surfaces。"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.closure_repo_builder import BASE_CLOSURE, build_repo
from tests.agy_delegate.hook_directory_mentions import NOT_LAUNCHED, unexplained_mentions
from tests.agy_delegate.managed_support import require_attr
from tests.agy_delegate.settings_fixtures import CP_EXECUTION_NON_PACKAGES

MODULE, HOOK = "agy_delegate.managed_surfaces", ".claude/hooks/lonely.sh"
EPSILON = {(".claude/hooks/a.sh", "epsilon"): "合成の W の a.sh は、注釈と文言で epsilon を名指しする"}
FORGOTTEN = (  # E に無い kappa の起動。(1)〜(4) は F-607-123 の evidence の番号。
    "python3 -m kappa", '"$PY" -mkappa',
    'PY="$(command -v python3)"\n"$PY" - <<\'PY\'\nimport kappa\nPY',  # (1)
    'PY="$(command -v python3)"\n"$PY" -c \'import kappa\'',  # (1)
    'bash "$CLAUDE_PROJECT_DIR/iota/k.sh" python3 -m kappa',  # (2)
    'CMD="python3 -m kappa" bash "$CLAUDE_PROJECT_DIR/iota/k.sh"',  # (2)
    'python3 - <<A\nx = "$(python3 -m kappa)"\nA',  # (3)
    'D="$CLAUDE_PROJECT_DIR/iota"\nrun() { bash "$D/k.sh"; }\nD="$CLAUDE_PROJECT_DIR/kappa"\nrun')  # (4)


class SurfaceMentionsTest(unittest.TestCase):
    def mentions(self, exceptions: dict, surfaces: set | frozenset = frozenset(), scripts: dict | None = None, **overrides) -> list[str]:
        with tempfile.TemporaryDirectory() as temporary:
            scripts = {".gitignore": "tmp/\n__pycache__/\n", "tmp/x.py": "", ".codex/hooks/__pycache__/x.pyc": "kappa", **(scripts or {})}
            root = build_repo(Path(temporary).resolve(), scripts=scripts, **overrides)
            return unexplained_mentions(root, BASE_CLOSURE | CP_EXECUTION_NON_PACKAGES | surfaces, EPSILON | exceptions)

    def test_repository_has_no_forgotten_surface(self):
        """UT-TC-607-managed-37a: 実リポジトリの hook の置き場に名前が出る directory は、E か G にあるか、起動でない理由がある。"""
        denied = {*require_attr(MODULE, "EXECUTION_SURFACE_PATHS"), *require_attr(MODULE, "AGENT_INSTRUCTION_PATHS")}
        self.assertEqual(unexplained_mentions(Path(__file__).resolve().parents[2], denied, NOT_LAUNCHED), [])

    def test_forgotten_surface_is_reported(self):
        """UT-TC-607-managed-37b: E に無い package を hook の置き場に足すと、起動の書き方を読まずに名前で捕まえ、直し方を示す。"""
        cases: list[tuple[str, dict]] = [(HOOK, {"scripts": {HOOK: f"#!/bin/sh\n{body}\n"}}) for body in FORGOTTEN]
        cases += [(file, {"scripts": {file: FORGOTTEN[0]}}) for file in (".githooks/pre-commit", ".codex/hooks/new.txt")]
        cases += [(".claude/settings.json", {"claude_commands": [FORGOTTEN[0]]})]
        for file, overrides in cases:
            with self.subTest(file=file, overrides=overrides):
                message, = self.mentions({}, **overrides)
                for part in (f"{file} に kappa の名前が出る", "EXECUTION_SURFACE_PATHS", "NOT_LAUNCHED"):
                    self.assertIn(part, message)

    def test_exceptions_need_a_reason_and_a_use(self):
        """UT-TC-607-managed-37c: .md と gitignore 済みの directory は数えない。例外は理由が要り、使われなくなれば失敗になる。"""
        launch, exception = {HOOK: "python3 -m kappa > tmp/log\n"}, {(HOOK, "kappa"): "理由"}
        self.assertEqual(self.mentions({}), [])  # notes.md は kappa を名指しする
        self.assertEqual(self.mentions(exception, scripts=launch), [])
        self.assertIn("kappa の名前が出る", "".join(self.mentions({(HOOK, "kappa"): " "}, scripts=launch)))
        for unused in (self.mentions(exception), self.mentions(exception, {"kappa"}, launch)):
            self.assertIn("使われていない", "".join(unused))


if __name__ == "__main__":
    unittest.main()
