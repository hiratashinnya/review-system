"""祖先に .git の無い、一時 directory の置き場を選ぶ（試験の支援）。

setup backup は、保全の置き場の祖先に .git が在れば断る。/tmp に .git が残っているマシンでは、一時 home をほかの置き場に作る。
"""

import os
import tempfile
from pathlib import Path

from tests.agy_delegate.environment_preconditions import UNMET


def place_outside_git() -> str:
    for place in map(os.path.realpath, (tempfile.gettempdir(), "/var/tmp", "/dev/shm")):
        within = (Path(place), *Path(place).parents)
        if os.access(place, os.W_OK) and not any(os.path.lexists(directory / ".git") for directory in within):
            return place
    raise AssertionError(f"{UNMET}: 一時 directory の祖先に .git が在る。TMPDIR を、祖先に .git の無い directory にして実行し直す")
