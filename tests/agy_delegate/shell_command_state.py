"""字句解析の途中の単純コマンド（語の列・heredoc の参照・redirect の対象の捨て）を組み立てる（試験の支援）。"""

from tests.agy_delegate.shell_heredocs import HEREDOC_TOKEN


def new_state() -> dict:
    return {"words": [], "refs": [], "word": None, "discard": False}


def redirection(source: str, index: int, state: dict) -> int:
    """< > の redirect を読み飛ばし、続く語（対象の file）を捨てる印を付ける。次に読む位置を返す。"""
    if state["word"] is not None and state["word"].isdigit():
        state["word"] = None
    end_word(state)
    while index < len(source) and source[index] in "<>&":
        index += 1
    if source[index - 1] == "&":
        while index < len(source) and (source[index].isdigit() or source[index] == "-"):
            index += 1
        return index
    state["discard"] = True
    return index


def end_word(state: dict) -> None:
    word, state["word"] = state["word"], None
    if word is None:
        return
    token = HEREDOC_TOKEN.fullmatch(word)
    if token:
        state["refs"].append(int(token.group(1)))
    elif state["discard"]:
        state["discard"] = False
    else:
        state["words"].append(word)


def end_command(state: dict, found: list) -> None:
    end_word(state)
    if state["words"] or state["refs"]:
        found.append((state["words"], state["refs"]))
    state["words"], state["refs"], state["discard"] = [], [], False
