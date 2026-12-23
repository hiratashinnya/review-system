"""内部 adapter が返す層構成。CLI/設定ファイルからの自己申告入口はない。"""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, NamedTuple


class SettingsFiles(NamedTuple):
    """設定の3層の file。並びは baseline の記録と照合の引数と同じ。"""

    global_file: Path
    project_file: Path
    shared_file: Path


@dataclass(frozen=True)
class SettingsLayer:
    name: str
    path: Path | None
    decode_permissions: Callable[[object], object] | None = None
    absent: bool = False


@dataclass(frozen=True)
class SettingsResolution:
    layers: tuple[SettingsLayer, ...] = ()
    reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class PermissionGroups:
    rules: dict[str, list[str]]
    missing: tuple[str, ...] = ()
    invalid: tuple[str, ...] = ()
    omitted: tuple[str, ...] = ()
