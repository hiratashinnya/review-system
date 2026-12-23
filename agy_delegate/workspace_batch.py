"""1回の呼出しの複数の依頼を、入力の順に1件ずつ実行する。"""

from .types import Request, Result


def run_in_order(requests: list[Request]) -> list[Result]:
    """結果は入力の順。前の依頼が lock を放して返ってから次を始め、失敗した依頼があっても残りを続ける。"""
    from . import runner
    return [runner._run(request) for request in requests]
