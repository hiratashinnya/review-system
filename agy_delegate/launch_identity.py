"""実行前に許可したleaf shimだけを一度解決し、同canonical pathと、その配置で決まる設定の file を後段へ渡す。"""

from dataclasses import replace
from pathlib import Path

from .settings_layer_types import SettingsFiles
from .settings_sources import settings_files
from .types import Request


def located_launch(request: Request) -> tuple[Request, SettingsFiles]:
    """canonical な実行ファイルを持つ依頼と、その配置で決まる設定の file。決まらなければ、理由の名前の ValueError。"""
    try:
        request = canonical_launch_request(request)
    except (OSError, RuntimeError, ValueError):
        raise ValueError("executable_identity_unverified") from None
    return request, settings_files(request.executable)


def canonical_launch_request(request: Request) -> Request:
    """runtime検査後に別aliasへ再解決してしまう起動を防ぐ。"""
    executable = request.executable
    for part in (executable, *executable.parents):
        if part.is_symlink() and (part != executable or part != Path.home() / ".local/bin/agy"):
            raise ValueError("executable_alias_unsupported")
    try:
        canonical = executable.resolve(strict=True)
    except (OSError, RuntimeError):
        raise ValueError("executable_identity_unverified") from None
    return replace(request, executable=canonical)
