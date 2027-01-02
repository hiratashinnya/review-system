"""検査の間の実行ファイル・設定の変化では依頼を渡さず、時刻やコードの変化だけでは止まらない。"""

import fcntl
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import agy_delegate
from tests.unit.agy_runtime_cohort_fixture import RuntimeCohortFixture

REPOSITORY = Path(__file__).resolve().parents[2]
NORMAL_RUN = "tests.unit.test_agy_delegate_runtime_cohort.RuntimeCohortTests.test_supported_snapshot_runs_without_runtime_mock"
REAL_FLOCK = fcntl.flock


class RuntimeCohortChangeTests(RuntimeCohortFixture):
    def test_new_executable_bytes_and_old_records_alone_do_not_stop_the_run(self):
        """実行ファイルの bytes と記録の古さを過去の run と比べない（I7）。"""
        changed = self.exe.read_text(encoding="utf-8") + "\n# changed binary content\n"
        self.exe.write_text(changed, encoding="utf-8")
        baseline = self.store / "baseline.json"
        recorded = json.loads(baseline.read_text(encoding="utf-8")) | {"recorded_utc": "2000-01-01T00:00:00+00:00"}
        baseline.write_text(json.dumps(recorded), encoding="utf-8")
        result = self.run_request()
        self.assertEqual(result.classification, "success_candidate", result.reasons)
        self.assertEqual(self.counts, {"os": 1, "version": 1, "model": 1})
        self.assertEqual(self.exe.read_text(encoding="utf-8"), changed)

    def test_changed_package_directory_does_not_stop_the_run(self):
        """agy_delegate の内容を変えた写しから同じ正常系を実行する（I7。コードの hash で止めない）。写しの path は UTF-8 で表せない。"""
        copied = self.home / os.fsdecode(b"\xff") / "agy_delegate"
        shutil.copytree(Path(agy_delegate.__file__).parent, copied, ignore=shutil.ignore_patterns("__pycache__", "verify"))
        for module in copied.glob("*.py"):
            module.write_text(module.read_text(encoding="utf-8") + "\n# changed source\n", encoding="utf-8")
        (copied / "synthetic.py").write_text("synthetic_source = True\n", encoding="utf-8")
        with (copied / "__init__.py").open("a", encoding="utf-8") as stream:
            stream.write("import pathlib\npathlib.Path(__file__).with_name('imported').touch()\n")
        child = subprocess.run([sys.executable, "-B", "-m", "unittest", NORMAL_RUN], cwd=copied.parent, check=False,
                               capture_output=True, text=True, env=os.environ | {"PYTHONPATH": str(REPOSITORY)})
        self.assertTrue((copied / "imported").exists(), "変えた写しを使っていない")
        self.assertEqual(child.returncode, 0, child.stderr)

    def test_executable_changed_after_os_snapshot_never_gets_the_prompt(self):
        original = self.exe.read_text(encoding="utf-8")
        self.boundary.after["os"] = lambda: self.exe.write_text(original + "\n# late change\n", encoding="utf-8")
        self.assertEqual(self.run_request().reasons, ["executable_identity_mismatch"])
        self.assertEqual((self.counts["os"], self.counts["model"]), (1, 0))

    def test_settings_changed_before_the_lock_is_acquired_prevent_version_query(self):
        changed = '{"permissions":{"allow":["command(regex:.*)"]}}'

        def change_then_lock(descriptor, operation):
            self.files["global"].write_text(changed, encoding="utf-8")
            return REAL_FLOCK(descriptor, operation)
        with patch("fcntl.flock", side_effect=change_then_lock):
            result = self.run_request()
        self.assertIn("settings_global_unrecognized", result.reasons)
        self.assertNotEqual(result.exit_code, 0)
        self.assertEqual(self.counts, {"os": 0, "version": 0, "model": 0})
        self.assertEqual(self.files["global"].read_text(encoding="utf-8"), changed)

    def test_final_actual_version_check_requires_the_accepted_version(self):
        script = self.exe.read_text(encoding="utf-8")
        self.exe.write_text(script.replace("print('1.4.8')", "print('9.9.9')"), encoding="utf-8")
        self.assertEqual(self.run_request().reasons, ["agy_version_unverified_or_mismatch"])
        self.assertEqual(self.counts, {"os": 1, "version": 1, "model": 0})
