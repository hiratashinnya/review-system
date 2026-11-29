import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO

from content_policy_lint.cli import main, POLICY_PATH
from content_policy_lint.globs import path_matches
from content_policy_lint.policy import classify, load_policy
from content_policy_lint.scanner import scan_text

POLICY = Path(__file__).resolve().parents[2] / POLICY_PATH
REFERENCE = "#" + "123"


class ContentPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.config = self.root / POLICY_PATH
        self.config.parent.mkdir()
        self.raw = json.loads(POLICY.read_text(encoding="utf-8"))
        self.config.write_text(json.dumps(self.raw, ensure_ascii=False), encoding="utf-8")
        self.policy = load_policy(self.config)

    def write(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding="utf-8")
        return target

    def cli(self, *args):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["check", "--root", str(self.root), "--format", "json", *args])
        return code, out.getvalue(), err.getvalue()

    def test_matrix_all_rules(self):
        samples = [REFERENCE, "F-" + "123-01", "/issues/" + "123",
                   "/pull/" + "123", "以前" + "は", "再発防止" + "のため", "修正" + "経緯"]
        for rule, sample in zip(self.policy.rules, samples):
            with self.subTest(rule=rule):
                result = scan_text(self.policy, "code.py", "ok\n" + sample)
                self.assertEqual([(v.rule, v.line, v.match) for v in result], [(rule, 2, sample)])
                for path in (".ai/rationale/x.md", ".ai/troubleshooting/x.md", "audit/x.md",
                             "tool/adr/ADR-example.toml", "adr/rationale.md"):
                    self.assertEqual(scan_text(self.policy, path, sample), ())

    def test_config_errors(self):
        for mutate in (lambda p: p["matrix"].pop("history"),
                       lambda p: p["matrix"]["history"].pop("default"),
                       lambda p: p["matrix"]["history"].pop("adr"),
                       lambda p: p["matrix"]["history"].update(default=1),
                       lambda p: p["rules"]["history"].update(regex="["),
                       lambda p: p["rules"]["history"].update(remediation="missing"),
                       lambda p: p["remediations"].update(relocate_history=" "),
                       lambda p: p.pop("remediations")):
            raw = copy.deepcopy(self.raw)
            mutate(raw)
            self.config.write_text(json.dumps(raw), encoding="utf-8")
            self.assertEqual(self.cli()[0], 2)
        self.config.write_text('{"file_types":{},"file_types":{}}', encoding="utf-8")
        self.assertEqual(self.cli()[0], 2)

    def test_ambiguous_type(self):
        self.raw["file_types"]["records"].append(".ai/rationale/**")
        self.config.write_text(json.dumps(self.raw), encoding="utf-8")
        with self.assertRaises(ValueError):
            classify(load_policy(self.config), ".ai/rationale/x.md")

    def test_cli_tracked_and_explicit(self):
        self.write("new.py", REFERENCE + " " + REFERENCE)
        self.assertEqual(self.cli()[0], 0)
        code, out, _ = self.cli("--paths", "new.py")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["summary"]["violation_count"], 2)
        subprocess.run(["git", "-C", str(self.root), "add", "new.py"], check=True)
        self.assertEqual(self.cli()[0], 1)
        self.write("new.py", "clean")
        self.assertEqual(self.cli()[0], 0)

    def test_invalid_sources(self):
        self.assertEqual(self.cli("--paths", "../escape")[0], 2)
        self.assertEqual(self.cli("--paths", "missing")[0], 2)
        self.write("bad", "\0")
        self.assertEqual(self.cli("--paths", "bad")[0], 2)
        (self.root / "bad").write_bytes(b"\xff")
        self.assertEqual(self.cli("--paths", "bad")[0], 2)
        (self.root / "link").symlink_to(self.root / "bad")
        self.assertEqual(self.cli("--paths", "link")[0], 2)

    def test_policy_can_scan_itself(self):
        self.assertEqual(self.cli("--paths", POLICY_PATH)[0], 0)

    def test_regex_compiler_errors(self):
        for regex in ("a{4294967296}", "(" * 1000 + "a" + ")" * 1000):
            with self.subTest(length=len(regex)):
                self.raw["rules"]["history"]["regex"] = regex
                self.config.write_text(json.dumps(self.raw), encoding="utf-8")
                code, out, err = self.cli()
                self.assertEqual((code, out), (2, ""))
                self.assertIn("invalid regex: history", err)
                self.assertNotIn("Traceback", err)

    def test_adr_path_boundary(self):
        for path in ("tool/adr/ADR-name.toml", "new_tool/adr/ADR-new.toml"):
            self.assertEqual(classify(self.policy, path), "adr")
        for path in ("adr/ADR-name.toml", "tool/adr/README.md", "tool/adr/other.toml",
                     "tool/sub/adr/ADR-name.toml", "tool/adr/sub/ADR-name.toml",
                     ".claude/adr/ADR-name.toml", "tool/rationale.md", "adr/check.py"):
            self.assertEqual(classify(self.policy, path), "default")
            self.assertTrue(scan_text(self.policy, path, REFERENCE))
        self.assertEqual(classify(self.policy, "adr/rationale.md"), "rationale")
        self.assertTrue(path_matches("a/b/c/d", "a/**/d"))
        self.assertTrue(path_matches("a/d", "a/**/d"))
        self.assertFalse(path_matches("a/b/c/d", "a/*/d"))
        self.assertFalse(path_matches("x/a/d", "a/**/d"))

    def test_remediation_output_and_reuse(self):
        message = "Use current command."
        self.raw["remediations"]["replace_command"] = message
        self.raw["rules"]["finding_reference"]["remediation"] = "replace_command"
        self.config.write_text(json.dumps(self.raw), encoding="utf-8")
        self.write("new.py", REFERENCE + " F-" + "123-01")
        code, out, _ = self.cli("--paths", "new.py")
        self.assertEqual(code, 1)
        entries = json.loads(out)["violations"]
        self.assertEqual(entries[0]["remediation"], self.raw["remediations"]["relocate_history"])
        self.assertEqual(entries[1]["remediation"], message)
        for term in ("ADR", ".ai/rationale/", ".ai/troubleshooting/", "feedback_ledger", "等価な記述"):
            self.assertIn(term, entries[0]["remediation"])
        code, out, _ = self.cli("--paths", "new.py", "--format", "text")
        self.assertEqual(code, 1)
        self.assertIn(message, out)
        self.assertIn(entries[0]["remediation"], out)
