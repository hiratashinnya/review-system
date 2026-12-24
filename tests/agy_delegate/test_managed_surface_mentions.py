"""UT-TC-607-managed（hook の置き場に出る W 直下の名前と実行面 E）: UT-TD-607-managed-37。対象は agy_delegate.managed_surfaces。"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.closure_repo_builder import BASE_CLOSURE, build_repo
from tests.agy_delegate.hook_directory_mentions import NOT_LAUNCHED, unexplained_mentions
from tests.agy_delegate.hook_import_closure import hook_import_closure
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
OUTSIDE_SCRIPTS = (  # E の外の script の (file, 出る名前, 起動)。順に、Python の無い directory・Python のある directory・W の直下。
    ("ops/k.sh", "ops", 'bash "$CLAUDE_PROJECT_DIR/ops/k.sh"'), ("kappa/k.sh", "kappa", 'cd "$CLAUDE_PROJECT_DIR/kappa" && ./k.sh'),
    ("k.sh", "k.sh", 'bash "$CLAUDE_PROJECT_DIR/k.sh"'), ("solo.py", "solo", FORGOTTEN[2].replace("kappa", "solo")))


class SurfaceMentionsTest(unittest.TestCase):
    def results(self, exceptions: dict, surfaces: set | frozenset = frozenset(), scripts: dict | None = None,
                **overrides) -> tuple[list[str], set[str], list[str]]:
        """合成の W での (37 の失敗, 09a と同じ照合の不足と余分, 閉包を求められない形)。surfaces は E に足した名前。"""
        with tempfile.TemporaryDirectory() as temporary:
            scripts = {".gitignore": "tmp/\n__pycache__/\n", "tmp/x.py": "", ".codex/hooks/__pycache__/x.pyc": "kappa",
                       "iota/k.sh": "#!/bin/sh\n", **(scripts or {})}
            root = build_repo(Path(temporary).resolve(), scripts=scripts, **overrides)
            packages, problems, _routes = hook_import_closure(root)
            denied = BASE_CLOSURE | CP_EXECUTION_NON_PACKAGES | surfaces
            return unexplained_mentions(root, denied, EPSILON | exceptions), (BASE_CLOSURE | surfaces) ^ packages, problems

    def mentions(self, *arguments, **overrides) -> list[str]:
        return self.results(*arguments, **overrides)[0]

    def test_repository_has_no_forgotten_surface(self):
        """UT-TC-607-managed-37a: 実リポジトリの hook の置き場に出る W 直下の名前は、E か G にあるか、起動でない理由がある。"""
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
        """UT-TC-607-managed-37c: .md と gitignore 済みのものは数えない。例外は理由が要り、使われなければ理由の有無に依らず失敗になる。"""
        launch, exception = {HOOK: "python3 -m kappa > tmp/log  # README.md\n", "README.md": ""}, {(HOOK, "kappa"): "理由"}
        self.assertEqual(self.mentions({}), [])  # notes.md は kappa を名指しする
        self.assertEqual(self.mentions(exception, scripts=launch), [])
        self.assertIn("kappa の名前が出る", "".join(self.mentions({(HOOK, "kappa"): " "}, scripts=launch)))
        for unused in (self.mentions(exception), self.mentions(exception, {"kappa"}, launch), self.mentions({(HOOK, "kappa"): " "})):
            self.assertIn("使われていない", "".join(unused))

    def test_shown_fixes_pass_every_check(self):
        """UT-TC-607-managed-37d: E の外の script の起動も名前で知らせる。示した直し方に従うと、09a と同じ照合と 37 の両方が通る。"""
        hook = "#!/bin/sh\npython3 -m iota\n"
        self.assertEqual(self.results({}, {"kappa"}, {HOOK: f"{hook}{FORGOTTEN[0]}\n"}), ([], set(), []))
        for file, name, launch in OUTSIDE_SCRIPTS:
            with self.subTest(file=file):
                before, moved = {file: "", HOOK: f"{hook}{launch}\n"}, f".claude/hooks/{Path(file).name}"
                message, = self.mentions({}, scripts=before)
                self.assertIn(f"{name} の名前が出る", message)
                self.assertIn("その file を hook の置き場（E にある .claude/hooks など）へ移す", message)
                entry, runner = Path(file).parts[0], "python3" if file.endswith(".py") else "bash"
                self.assertEqual(self.results({}, {entry}, before)[1], {entry})  # E に足すだけでは、09a が余分とする
                after = {moved: "", HOOK: f'{hook}{runner} "$CLAUDE_PROJECT_DIR/{moved}"\n'}
                self.assertEqual(self.results({}, scripts=after), ([], set(), []))


if __name__ == "__main__":
    unittest.main()
