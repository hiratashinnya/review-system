"""実行記録に保存する内容。"""

from dataclasses import asdict

from .types import Request, Result


def execution_record(request: Request, result: Result) -> dict:
    """Result の全欄と依頼元。会話の継続は、この依頼元だけで束縛する。"""
    return asdict(result) | {"workspace": str(request.workspace)}
