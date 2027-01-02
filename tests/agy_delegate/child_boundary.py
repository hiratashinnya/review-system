"""子プロセスの起動（subprocess.run）の差替え。試験の支援。

Windows helper には偽の応答を返し、agy の起動には合成の script を実際に起動する。実際の agy と Windows helper は起動しない。
production は subprocess.run を module 属性として呼ぶ。別の形で起動すると偽の応答が届かず、試験が失敗する。
"""

import hashlib
import json
import subprocess
from pathlib import Path

from agy_delegate.windows_probe import POWERSHELL


def settings_layers(executable: Path) -> dict[str, Path]:
    """実行ファイルの配置から決まる、設定の3層の path。"""
    gemini = executable.resolve().parents[4] / ".gemini"
    return {"global": gemini / "antigravity-cli/settings.json",
            "project": gemini / "config/projects/default-cli-project.json",
            "shared": gemini / "config/config.json"}


def raising(error: BaseException):
    """呼ばれたら error を送出する hook。"""
    def hook():
        raise error
    return hook


class ChildBoundary:
    """起動の種類は os（Windows helper）・version（版照会）・model（依頼を渡す起動）。

    counts は種類ごとの数、calls は起動の順の (種類, argv, options)。before・after に種類ごとの hook を入れると、その起動の
    直前・直後に呼ぶ。reply_changes は helper の応答を書き換える。
    """

    def __init__(self, executable: Path):
        self.executable = executable
        self.counts = {"os": 0, "version": 0, "model": 0}
        self.calls: list[tuple] = []
        self.before: dict = {}
        self.after: dict = {}
        self.reply_changes: dict = {}
        self._real_run = subprocess.run

    def __call__(self, argv, **options):
        kind = "os" if argv[0] == POWERSHELL else "version" if "--version" in argv else "model"
        self.counts[kind] += 1
        self.calls.append((kind, argv, options))
        self.before.get(kind, lambda: None)()
        if kind == "os":
            reply = self.windows_reply(json.loads(options["input"])["nonce"])
            completed = subprocess.CompletedProcess(argv, 0, json.dumps(reply).encode("utf-8"), b"")
        else:
            completed = self._real_run(argv, **options)
        self.after.get(kind, lambda: None)()
        return completed

    def windows_reply(self, nonce: str) -> dict:
        """正常な環境での helper の応答。agy の残存は agy_process_running で示す。"""
        files = {label: _file_reply(path) for label, path in settings_layers(self.executable).items()}
        return {"ok": True, "nonce": nonce, "windows_os_sha256": "a" * 64, "windows_principal_sha256": "b" * 64,
                "executable_sha256": hashlib.sha256(self.executable.read_bytes()).hexdigest(), "files": files,
                "admin_gateway_candidate_absent": True, "gateway_environment_present": False,
                "update_disabled_for_child": True, "os_cwd_observed": False, "settings_writes": 0, "agy_launches": 0,
                "agy_process_running": False} | self.reply_changes


def _file_reply(path: Path) -> dict:
    if not path.exists():
        return {"exists": False, "sha256": None, "acl_sha256": None, "owner_sha256": None}
    return {"exists": True, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "acl_sha256": "d" * 64, "owner_sha256": "e" * 64}
