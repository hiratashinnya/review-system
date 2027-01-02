"""setup backup と setup apply の最初の段: 実行ファイルを run と同じ検査で確かめて、設定の3層の file を決める。"""

from collections.abc import Sequence
from pathlib import Path

from .launch_identity import located_launch
from .request_preflight import executable_reasons
from .settings_layer_types import SettingsFiles
from .stop_reasons import stop_on
from .types import Request


def admitted_settings_files(executable: Path, requester_problems: Sequence[str] = ()) -> SettingsFiles:
    """依頼元の理由（apply だけが渡す）か実行ファイルの理由があれば、当たった全部を持つ ValueError。

    実行ファイルの配置は、どちらの理由も無いときだけ見る。その検査は依頼元と依頼文を使わないので、空のまま渡す。
    """
    stop_on([*requester_problems, *executable_reasons(executable)])
    _, files = located_launch(Request(workspace=Path(), executable=executable, prompt=""))
    return files
