"""CLI が stdout に書く文字（報告の1行と --help）。stdout の符号化で伝わらない文字を、ASCII の escape に替える。"""

import argparse
import json
import sys


def report_line(report: dict) -> str:
    """報告の JSON。stdout で元のまま伝わらない文字が1つでもあれば、全体を ASCII だけで書く（JSON として読めば同じ値に戻る）。

    符号化できても、読むと別の文字になることがある（cp932 の U+301C など）。UTF-8 でない byte を含む path は、UTF-8 でも表せない。
    """
    line = json.dumps(report, ensure_ascii=False)
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        unchanged = line.encode(encoding).decode(encoding) == line
    except UnicodeError:
        unchanged = False
    return line if unchanged else json.dumps(report)


class CommandParser(argparse.ArgumentParser):
    """--help を stdout に書けなければ、表せない文字を escape にして書き直す。副コマンドの parser も、この class になる。"""

    def print_help(self, file=None) -> None:
        try:
            super().print_help(file)
        except UnicodeEncodeError:
            print(self.format_help().encode("ascii", "backslashreplace").decode("ascii"), end="", file=file)
