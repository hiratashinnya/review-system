"""passwd の home の .local/state/agy-delegate/managed/v1（baseline と run lock の置き場）。

辿り方と検査（祖先 symlink・所有者・mode の拒否。直さない）は cohort_paths の held_private_state_directory が行い、ここは末尾の2要素と理由の名前だけを渡す。
"""

from pathlib import Path

from . import cohort_paths

MANAGED_LEAF = ("managed", "v1")


def state_directory() -> Path:
    return cohort_paths.passwd_home().joinpath(*cohort_paths.PRIVATE_STATE_PARENTS, *MANAGED_LEAF)


def held_state_directory(*, create: bool = False):
    """managed/v1 の記述子を渡す context manager。辿れなければ ValueError、create で作れなければ OSError。"""
    return cohort_paths.held_private_state_directory(MANAGED_LEAF, create=create, home_invalid="managed_home_invalid",
                                                     unavailable="managed_state_directory_unavailable")
