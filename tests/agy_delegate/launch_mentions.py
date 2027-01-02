"""shell の本文に出る起動の語のうち、辿った起動でも決めた例外でも説明できないものを problem にする（試験の支援）。

起動の語は python・-m・shell の名前・.sh と .py の file 名。書き方を数え上げずに語の出現を数える。例外や辿った起動の語として引いて黙る形と、
起動の語が1つも出ない形は拾えない（UT-TD-607-managed の J26）。補いは、名前だけを見る hook_directory_mentions.py（J41）。
"""

import re
from collections import Counter

from tests.agy_delegate.shell_prefixes import command_words

LAUNCH_WORDS = re.compile(r"""(?x)
    (?P<python>(?<![\w*.-])(?i:python|pypy)[0-9.]*(?![\w*]))
    | (?P<option>(?<![\w-])-m(?![\w-]))
    | (?P<shell>(?<![\w*.-])(?:ba|da|z|k)?sh(?![\w*.-]))
    | (?P<script>(?<!\*)\.(?:sh|py)(?![\w*]))""")
SUBSTITUTION = re.compile(r"\$\(.*\)|`.*`", re.S)
TEXT_COMMANDS = ("echo", "printf", "warn")
EXISTENCE_CHECKS = {("command", "-v"), ("command", "-V")}


def unexplained_launch_words(text: str, commands: list, explained: set[int], origin: str) -> list[str]:
    """explained は、起動か problem を取り出せた単純コマンドの添字。1つのコマンドは、種類ごとに1語と heredoc の本文を説明する。"""
    remaining, previous = _count(text), []
    for index, (words, heredocs) in enumerate(commands):
        # 置換の中は別の単純コマンドとして数えるので、外側の語からは除く（注釈の中は置換でない）。
        comment = "".join(words[:1]).startswith("#")
        own = _count(words[0] if comment else SUBSTITUTION.sub("", " ".join(words)))
        launch = command_words(words) or []
        if index in explained:
            remaining -= (own & Counter(dict.fromkeys(own, 1))) + _count("".join(heredocs[:1]))
        elif comment or _is_exempt(words, launch, previous):
            remaining -= own
        previous = launch
    if not remaining:
        return []
    number = "(1)" if {"python", "option"} & set(remaining) else "(3)"
    return [f"{number} {origin}: 起動として説明できない語がある（種類と数）: {dict(remaining)}"]


def _count(text: str) -> Counter:
    return Counter(match.lastgroup for match in LAUNCH_WORDS.finditer(text))


def _is_exempt(words: list[str], launch: list[str], previous: list[str]) -> bool:
    """存在の確認・文言（注釈と合わせて葉 CP の照合の (1)）と、curl が network から取った script と、それを読む sh（J19）。"""
    if EXISTENCE_CHECKS & set(zip(words, words[1:])) or launch[:1] == ["curl"]:
        return True
    return "".join(launch[:1]) in TEXT_COMMANDS or launch in (["sh"], ["bash"]) and previous[:1] == ["curl"]
