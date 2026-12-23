"""設定を W の管理形に切り替えた時点の値。版照会の後に、起動の直前まで変わっていないことを確かめる。"""

from dataclasses import dataclass

from .settings_layer_types import SettingsFiles


@dataclass(frozen=True)
class LaunchConditions:
    """settings_sha256 は切替の直後の global の bytes の SHA-256（読めなければ None で、再照合が止める）。"""

    files: SettingsFiles
    executable_sha256: str
    settings_sha256: str | None
