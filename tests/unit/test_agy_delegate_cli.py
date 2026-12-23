"""通常 CLI の検査省略/任意フラグが無く、廃止した引数を受けず、正常でない設定では停止する。"""

import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

from agy_delegate.cli import main
from agy_delegate.records import save_record, state_root
from agy_delegate.types import Result
from tests.unit.agy_delegate_fixtures import FakeWorkspace


class CliTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)
        request = self.fake.request()
        self.target = ["--workspace", str(request.workspace), "--executable", str(request.executable)]
        self.args = ["run", *self.target, "--prompt", "text; $(not-executed)", "--print-timeout", "1",
                     "--caller-state", "ready"]

    def test_inspect_and_run_stop_on_unmanaged_settings(self):
        self.fake.machine.write_global({"allow": []})
        for arguments in (["inspect", *self.target], self.args):
            stdout = io.StringIO()
            with self.subTest(command=arguments[0]), patch("subprocess.run") as child, redirect_stdout(stdout):
                self.assertEqual(main(arguments), 1)
            child.assert_not_called()
            self.assertEqual(json.loads(stdout.getvalue())["reasons"], ["settings_global_unrecognized"])

    def test_no_opaque_bypass_or_retired_flags(self):
        """廃止した --settings・--max-concurrency も、値の有無に依らず引数の誤りで、設定・lock・記録に触れない。"""
        for flags in (["--skip-inspection"], ["--dangerously-skip-permissions"], ["--sandbox"], ["--agy-flag"],
                      ["--settings", "settings.json"], ["--max-concurrency", "1"], ["--max-concurrency", "2", "--prompt", "b"]):
            stderr = io.StringIO()
            with self.subTest(flags=flags), patch("subprocess.run") as child, redirect_stderr(stderr), \
                    self.assertRaises(SystemExit) as error:
                main(self.args + flags)
            self.assertEqual(error.exception.code, 2)
            self.assertIn("unrecognized arguments: " + flags[0], stderr.getvalue())
            child.assert_not_called()
        self.assertFalse((self.fake.workspace / "tmp").exists())
        self.assertFalse((self.fake.state_directory / "run.lock").exists())

    def test_public_diagnostics_redact_secrets_and_local_record_retains_them(self):
        result = Result("run-secret", classification="denied", agy_exit_code=3,
                        status="ERROR", reasons=["agy_error_present", "d0_denied_actions"],
                        error="private-error-token", response="private-response-token",
                        denied_actions=[{"action": "command", "display_name": "private-denial-token"}],
                        artifacts=["/private-user/private-artifact.png"])
        root = state_root(self.fake.workspace)
        (root / result.run_id).mkdir(mode=0o700)
        save_record(root, self.fake.request(), result)
        stdout = io.StringIO()
        with patch("agy_delegate.cli.run", return_value=result) as child, redirect_stdout(stdout):
            code = main(self.args)
        child.assert_called_once()
        public = json.loads(stdout.getvalue())
        self.assertEqual((code, public["agy_exit_code"], public["status"]), (1, 3, "ERROR"))
        self.assertEqual((public["reasons"], public["classification"]), (result.reasons, "denied"))
        for secret in (result.error, result.response, "private-denial-token", result.artifacts[0]):
            self.assertNotIn(secret, stdout.getvalue())
        for name in ("error", "response"):
            self.assertEqual(public[name], "[redacted: local result.json]")
        path = root / result.run_id / "result.json"
        local = json.loads(path.read_text())
        for name in ("error", "response", "denied_actions", "artifacts"):
            self.assertEqual(local[name], getattr(result, name))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_public_status_and_identifier_expose_only_known_or_valid_values(self):
        cases = (("SUCCESS", "conversation-1", "SUCCESS", "conversation-1"),
                 ("ERROR", None, "ERROR", None),
                 ("private-status-token", "private/id token", "[redacted: unrecognized status]",
                  "[redacted: invalid id]"))
        for status, identity, expected_status, expected_identity in cases:
            with self.subTest(status=status):
                result = Result("run-public", classification="failed", status=status,
                                conversation_id=identity, reasons=["status_not_success"])
                stdout = io.StringIO()
                with patch("agy_delegate.cli.run", return_value=result), redirect_stdout(stdout):
                    main(self.args)
                public = json.loads(stdout.getvalue())
                self.assertEqual(public["status"], expected_status)
                self.assertEqual(public["conversation_id"], expected_identity)
                for raw in ("private-status-token", "private/id token"):
                    self.assertNotIn(raw, stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
