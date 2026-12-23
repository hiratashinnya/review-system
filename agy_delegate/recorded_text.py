"""外から来た文字列（file の名前と agy の応答）を、実行記録と標準出力に書ける形にする。"""

NESTING_LIMIT = 100  # 契約の応答は3段。記録に写す処理は1段に数 frame を使うので、再帰の上限（既定 1000）より十分浅くする。


def recordable_text(text: str) -> str:
    """UTF-8 で表せない文字だけを、\\udcff の形の6文字に替える。"""
    return text.encode("utf-8", "backslashreplace").decode("utf-8")


def recordable_value(value: object, depth: int = NESTING_LIMIT) -> object:
    """JSON の値の中の文字列をすべて替えた写し。記録に写せないほど深い入れ子は ValueError。"""
    if isinstance(value, str):
        return recordable_text(value)
    if not isinstance(value, (list, dict)):
        return value
    if not depth:
        raise ValueError("json_nesting_invalid")
    if isinstance(value, list):
        return [recordable_value(item, depth - 1) for item in value]
    return {recordable_text(name): recordable_value(item, depth - 1) for name, item in value.items()}
