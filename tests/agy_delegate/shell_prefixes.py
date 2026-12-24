"""単純コマンドの語の列から、起動を判定する先頭の語までの前置きを外す（試験の支援）。

既知の前置き（代入・exec・timeout・env・$limiter 等）はここで外す。既知でないコマンド（nice・flock・
/usr/bin/env 等）の後の起動は、hook_launch_forms.py が later_launch_index で見つけて辿る（黙って捨てない）。
"""

import re

PREFIX_WORDS = {"exec", "!", "if", "then", "do", "else", "elif", "while", "until",
                "time", "nohup", "setsid", "{", "}"}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
VARIABLE_ONLY = re.compile(r"\$\{?[A-Za-z_][A-Za-z0-9_]*\}?")
PYTHON_NAME = re.compile(r"python(?:3(?:\.[0-9]+)?)?")
SHELL_NAMES = ("bash", "sh")


def command_words(words: list[str]) -> list[str] | None:
    """前置き（代入・exec・timeout・$limiter 等）を外した語の列。存在の確認だけなら None。"""
    index = 0
    while index < len(words):
        word = words[index]
        if word in PREFIX_WORDS or ASSIGNMENT.match(word):
            index += 1
        elif word == "timeout":
            index += 1
            while index < len(words) and words[index].startswith("-"):
                index += 2 if words[index] in ("-k", "-s") else 1
            index += 1
        elif word == "env":
            index += 1
            while index < len(words) and (words[index].startswith("-") or ASSIGNMENT.match(words[index])):
                index += 1
        elif word == "command":
            if index + 1 < len(words) and words[index + 1] in ("-v", "-V"):
                return None
            index += 1
        elif VARIABLE_ONLY.fullmatch(word) and index + 1 < len(words):
            index += 1
        else:
            return words[index:]
    return None


def launcher_name(word: str) -> str:
    """語が python か shell の実行ファイルを指すなら、その種類（python・shell）。そうでなければ空。"""
    if "$" in word:
        return ""
    name = word.rsplit("/", 1)[-1]
    return "python" if PYTHON_NAME.fullmatch(name) else "shell" if name in SHELL_NAMES else ""


def later_launch_index(words: list[str]) -> int | None:
    """既知でないコマンドの引数のうち、最初に python か shell の実行ファイルを指す語の位置。無ければ None。"""
    for index in range(1, len(words)):
        if launcher_name(words[index]):
            return index
    return None
