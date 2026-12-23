"""固定Windows exe配置から候補だけを導出する。適用/版/cwdの証明ではない。"""

import stat
from pathlib import Path

from .settings_decoders import decode_global_permissions
from .settings_layer_types import SettingsFiles, SettingsLayer, SettingsResolution

UNVERIFIED = (
    "settings_global_binding_unverified",
    "settings_project_binding_and_schema_unverified",
    "settings_shared_user_location_and_schema_unverified",
    "settings_admin_presence_or_precedence_unverified",
)


def settings_files(executable: Path) -> SettingsFiles:
    """canonical な実行ファイルの配置から、設定の3層の file を決める。決まらなければ、配置の理由の ValueError。"""
    resolution = resolve_candidate_sources(executable)
    unsupported = [reason for reason in resolution.reasons if reason not in UNVERIFIED]
    if unsupported:
        raise ValueError(*unsupported)
    return SettingsFiles(*(layer.path for layer in resolution.layers if layer.path))


def resolve_candidate_sources(executable: Path) -> SettingsResolution:
    """aliasや未知配置は探索せず停止。cache・別UUIDへfallbackしない。"""
    try:
        if not executable.is_absolute() or ".." in executable.parts:
            raise ValueError("settings_executable_layout_unsupported")
        if executable.is_symlink():
            if executable != _resolvable_alias():
                raise ValueError("settings_executable_symlink_unsupported")
            before = executable.lstat()
            try:
                canonical = executable.resolve(strict=True)
            except (OSError, RuntimeError):
                raise ValueError("settings_executable_alias_unresolvable") from None
            after = executable.lstat()
            attributes = ("st_dev", "st_ino", "st_mode", "st_mtime_ns", "st_ctime_ns")
            if any(getattr(before, key) != getattr(after, key) for key in attributes):
                raise ValueError("settings_executable_alias_changed")
            executable = canonical
        for path in (executable, *executable.parents):
            if stat.S_ISLNK(path.lstat().st_mode):
                raise ValueError("settings_executable_symlink_unsupported")
        if not stat.S_ISREG(executable.lstat().st_mode):
            raise ValueError("settings_executable_not_regular")
        if tuple(executable.parts[-5:]) != ("AppData", "Local", "agy", "bin", "agy.exe"):
            raise ValueError("settings_executable_layout_unsupported")
        profile = executable.parents[4]
        if profile.parent.name != "Users":
            raise ValueError("settings_profile_layout_unsupported")
    except (OSError, ValueError) as error:
        reason = str(error) if isinstance(error, ValueError) else "settings_executable_unreadable"
        return SettingsResolution(reasons=(*UNVERIFIED, reason))
    root = profile / ".gemini"
    return SettingsResolution((
        SettingsLayer("global", root / "antigravity-cli/settings.json", decode_global_permissions),
        SettingsLayer("project", root / "config/projects/default-cli-project.json"),
        SettingsLayer("shared_user", root / "config/config.json"),
        SettingsLayer("admin", None),
    ), UNVERIFIED)


def _resolvable_alias() -> Path:
    """解決を許す唯一の symlink の path。HOME も passwd の entry も無く home を引けなければ ValueError。"""
    try:
        return Path.home() / ".local/bin/agy"
    except RuntimeError:
        raise ValueError("settings_executable_home_unavailable") from None
