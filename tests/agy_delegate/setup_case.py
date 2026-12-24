"""setup backup と setup apply の試験の共通の前提（利用者の設定のマシン・CLI の呼出し・書いた file の一覧）。試験の支援。

対象は agy_delegate.cli の main。書く前に、保全の置き場が一時 home の下であることを確かめる（private_home.py）。
"""

import hashlib
import json
import shutil
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from agy_delegate import cli
from tests.agy_delegate.directory_entries import directory_entries
from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_module
from tests.agy_delegate.run_flow_case import RunFlowCase
from tests.agy_delegate.temporary_place import place_outside_git

USER_PERMISSIONS = {"allow": ["read_file(C:/Users)", "command(git)"], "ask": ["read_url(https://example.com)"], "deny": []}
VALUES = {"backup": ("backup_path", "sha256", "created_utc"),
          "apply": ("applied_utc", "settings_sha256_before", "settings_sha256_after", "baseline")}
KEYS = {"backup": {"reasons", *VALUES["backup"]}, "apply": {"reasons", "guidance", *VALUES["apply"]}}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


class SetupCase(RunFlowCase):
    """global は利用者が書いた設定で、一時 home には baseline も保全物も、その置き場も無い。"""

    def setUp(self):
        place = patch("tempfile.tempdir", place_outside_git())
        place.start()
        self.addCleanup(place.stop)
        super().setUp()
        backup, apply = map(require_module, ("agy_delegate.setup_backup", "agy_delegate.setup_apply"))
        for module in (backup, apply):
            names = vars(module) | {"baseline_path": backup.backup_directory}
            self.assert_private_destination(SimpleNamespace(**names))
        self.backup_dir = self.home / ".local/share/agy-delegate/backup"
        self.baseline_file = self.state_dir / "baseline.json"
        shutil.rmtree(self.home / ".local")
        self.machine.write_global(USER_PERMISSIONS)

    def setup_command(self, action: str, **options) -> dict:
        """CLI の報告。1行の JSON、終了コード、出力の欄と、path と設定の中身を出さないことを確かめる。"""
        argv = ["setup", action]
        for name, value in ({"executable": self.exe} | options).items():
            argv += ["--" + name.replace("_", "-"), str(value)]
        output, errors = StringIO(), StringIO()
        with no_child_processes(), redirect_stdout(output), redirect_stderr(errors):
            code = cli.main(argv)
        self.assertEqual((output.getvalue().count("\n"), errors.getvalue()), (1, ""))
        report = json.loads(output.getvalue())
        self.assertEqual(set(report), KEYS[action])
        self.assertEqual(code, 1 if reason_set(self, report["reasons"]) else 0)
        shown = json.dumps(report | {"backup_path": None}, ensure_ascii=False)
        for hidden in (self.home, self.machine.main.parent, "wsl.localhost", "モデル", "read_file"):
            self.assertNotIn(str(hidden), shown)
        return report

    def back_up(self) -> dict:
        report = self.setup_command("backup")
        self.assertEqual(report["reasons"], [])
        return report

    def apply(self, saved: dict, **options) -> dict:
        """saved（back_up の報告）の保全物で、既定の依頼元に適用する。options で引数を替える。"""
        report = self.setup_command("apply", **{"workspace": self.workspace, "backup": saved["backup_path"],
                                                "backup_sha256": saved["sha256"]} | options)
        self.assertFalse(self.lock_file.exists() and self.is_held(), "run lock を解放していない")
        return report

    def assert_nothing_written(self, expected: set[str], command, *args, **options) -> dict:
        """command が expected の理由だけで断り、値の欄は null で、file・directory・mode を1つも変えない（apply が作る run lock の file と置き場は除く）。"""
        before = self.machine_entries()
        report = command(*args, **options)
        self.assertEqual(set(report["reasons"]), expected)
        self.assertEqual([name for name, value in report.items() if name not in ("reasons", "guidance") and value is not None], [])
        lock_place = {self.lock_file, *self.lock_file.parents} - set(before) if "guidance" in report else ()
        self.assertEqual({path: entry for path, entry in self.machine_entries().items() if path not in lock_place}, before)
        return report

    def machine_entries(self) -> dict[Path, tuple[int, bytes | None]]:
        """依頼元・設定・一時 home にある全 entry の mode と中身。"""
        return directory_entries(self.machine.main.parent, self.home)

    def machine_files(self) -> dict[Path, bytes]:
        """machine_entries の file の bytes。run.lock は除く。"""
        return {path: raw for path, (_, raw) in self.machine_entries().items() if raw is not None and path != self.lock_file}

    def assert_times(self, started: datetime, *reported: str) -> None:
        """報告の時刻が UTC で、started から今までの間に、渡した順に並ぶ。"""
        moments = [started, *map(datetime.fromisoformat, reported), datetime.now(timezone.utc)]
        self.assertEqual({moment.utcoffset() for moment in moments}, {timedelta(0)})
        self.assertEqual(moments, sorted(moments))
