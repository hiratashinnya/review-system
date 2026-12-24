"""閉包の計算の支援が shell の起動を黙って捨てないことの自己検査: UT-TD-607-managed-10h〜10i（F-607-123）。

TC ではない（対象 module を使わない）。辿れない書き方は problem、起動の無い形と辿れる形は problem 無しになる。
"""

import tempfile
import unittest
from pathlib import Path

from tests.agy_delegate.hook_launch_forms import shell_launches

K_SH = '"$CLAUDE_PROJECT_DIR/tools/k.sh"'
UNDECIDED = (
    '"$PYTHON" -m kappa', "${PYTHON:-python3} -m kappa", '"$PY" -m kappa', '"$(command -v python3)" -m kappa',
    'nice "$PYTHON" -m kappa', '$limiter "$PYTHON" -m kappa', 'env -S "python3 -m kappa"', "pypy3 -m kappa",
    'eval "python3 -m kappa"', "trap 'python3 -m kappa' EXIT", "alias k='python3 -m kappa'", f"eval 'bash {K_SH}'",
    'CMD="python3 -m kappa"\n$CMD', 'flock /tmp/l -c "python3 -m kappa"', "echo $(( $(python3 -m kappa) + 1 ))",
    'echo "${X:-`python3 -m kappa`}"', "cat <<A\n$(python3 -m kappa)\nA", "python3 -mkappa <<'A'\nimport json\nA",
    "python3 /outside/x.py", "bash /outside/x.sh", "bash -lc '/usr/bin/python3 -m kappa'", f"dash {K_SH}",
    f"bash < {K_SH}", 'bash <<< "python3 -m kappa"', f"cat {K_SH} | bash", 'echo "python3 -m kappa" | sh', "bash",
    "python3 -m iota; eval 'python3 -m kappa'", 'echo "$(eval "python3 -m kappa")"',
    'D="$CLAUDE_PROJECT_DIR/tools"\nD="$CLAUDE_PROJECT_DIR/hooks"\nbash "$D/k.sh"')
WITHOUT_LAUNCH = (
    "trap 'rm -f \"$tmp\"' EXIT", "trap - EXIT", "flock -n 9", 't() { timeout -k 5 "$T" tmux "$@"; }',
    "curl -fsSL https://example.invalid/install.sh | sh", "command -v python3 >/dev/null || exit 0", "# python3 -m kappa",
    'warn "python3 -m kappa"', 'printf "%s: python3 が無い" "$1" >&2', "case $x in *python3*) ;; esac",
    'export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"')
FOLLOWED = ("$limiter python3 -m kappa", f'"$RUN" {K_SH}',f"setsid bash {K_SH} x", f"source {K_SH}",
            "nice python3 -P -m kappa", "python3 - <<'A'\nNAMES = ['python3', '-m']\nA", "out=\"$(cd / && python3 -m kappa)\"")


class UndecidedFormsTest(unittest.TestCase):
    def launches(self, body: str):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for name in ("hooks", "tools"):
                (root / name).mkdir()
                (root / name / "k.sh").write_text("", encoding="utf-8")
            return shell_launches(body, root, root / "hooks/x.sh", "x")

    def test_undecided_forms_are_problems(self):
        """UT-TC-607-managed-10h: 起動の語があるのに辿れない、UNDECIDED の書き方は problem になる（黙る書き方は J26・37b）。"""
        for body in UNDECIDED:
            with self.subTest(body=body):
                self.assertNotEqual(self.launches(body)[1], [])

    def test_decided_forms_are_not_problems(self):
        """UT-TC-607-managed-10i: 起動の無い形は何も出さず、$limiter の前置きなど辿れる形は launch だけを出す。"""
        for body, count in [(body, 0) for body in WITHOUT_LAUNCH] + [(body, 1) for body in FOLLOWED]:
            with self.subTest(body=body):
                launches, problems = self.launches(body)
                self.assertEqual((len(launches), problems), (count, []))


if __name__ == "__main__":
    unittest.main()
