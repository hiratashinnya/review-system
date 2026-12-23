"""一時 directory の下の合成のマシン: 依頼元の worktree、Windows の利用者 directory の agy と設定の3層、baseline。試験の支援。

run の検査を差し替えずに、正常な環境で production の経路を通すための配置。passwd の home は PrivateHomeCase の一時 home で、
実際の利用者の home・Windows 側の設定には触れない。
"""

from dataclasses import fields
from pathlib import Path

from agy_delegate import managed_baseline
from agy_delegate.types import Request
from tests.agy_delegate.child_boundary import settings_layers
from tests.agy_delegate.environment_preconditions import checked_temporary_directory
from tests.agy_delegate.private_home import PrivateHomeCase
from tests.agy_delegate.settings_fixtures import (distro_environment, expected_managed_form, global_document,
                                                  native_root, write_settings)
from tests.agy_delegate.worktree_layouts import add_linked, make_main

REMOVED_REQUEST_FIELDS = {"settings", "permission_root"}


def new_request(**values) -> Request:
    """新しい形の Request。旧い欄が残っていれば、組み込みが未実装であることを示して失敗する。"""
    remaining = REMOVED_REQUEST_FIELDS & {field.name for field in fields(Request)}
    if remaining:
        raise AssertionError(f"implementation_missing: Request から {sorted(remaining)} を除いた run の流れ")
    return Request(**values)


class SyntheticMachine:
    """main（本体の作業ツリー）・workspace（既定の依頼元）・executable・layers（global・project・shared）。

    global は workspace の管理形で、baseline は記録済み。
    """

    def __init__(self, case: PrivateHomeCase, agy_script: str):
        self._case = case
        self._base = checked_temporary_directory(case)
        environment = distro_environment()
        environment.start()
        case.addCleanup(environment.stop)
        self.main = make_main(self._base / "main")
        self.workspace = self.add_worktree("空白 日本語")
        self.executable = self._base / "Users/synthetic/AppData/Local/agy/bin/agy.exe"
        self.layers = settings_layers(self.executable)
        for path in (self.executable, *self.layers.values()):
            path.parent.mkdir(parents=True, exist_ok=True)
        self.executable.write_text(agy_script, encoding="utf-8")
        self.executable.chmod(0o700)
        self.write_managed_global(self.workspace)
        self.layers["project"].write_text('{"id":"default-cli-project","opaque":{}}', encoding="utf-8")
        self.layers["shared"].write_text('{"userSettings":{"opaque":true}}', encoding="utf-8")
        self.record_baseline()

    def add_worktree(self, name: str) -> Path:
        """本体の外に、登録済みの linked worktree を足す。"""
        return add_linked(self.main, self._base / name, name)

    def write_managed_global(self, requester: Path) -> bytes:
        """global を requester の管理形にし、書いた bytes を返す。"""
        return self.write_global(expected_managed_form(native_root(requester)))

    def write_global(self, permissions, **members) -> bytes:
        return write_settings(self.layers["global"], global_document(permissions, **members))

    def record_baseline(self) -> None:
        self._case.assert_private_destination(managed_baseline)
        managed_baseline.record_baseline(*self.layers.values())
