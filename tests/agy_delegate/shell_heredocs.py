"""shell の本文から heredoc の本文を抜き出し、その位置に参照の印を置く（試験の支援）。"""

import re

from tests.agy_delegate.shell_form_error import ShellFormError

HEREDOC_OPERATOR = re.compile(r"(?<!<)<<(-?)[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")
HEREDOC_TOKEN = re.compile(r"__HEREDOC_([0-9]+)__")


def extract_heredocs(text: str) -> tuple[str, list[str]]:
    """(heredoc の本文を除き印 __HEREDOC_<n>__ に替えた本文, heredoc の本文の列) を返す。"""
    lines, kept, bodies, position = text.split("\n"), [], [], 0
    while position < len(lines):
        line, pending = lines[position], []
        position += 1
        if not line.lstrip().startswith("#"):
            def mark(match, pending=pending):
                pending.append((match.group(3), match.group(1) == "-"))
                return f" __HEREDOC_{len(bodies) + len(pending) - 1}__ "
            line = HEREDOC_OPERATOR.sub(mark, line)
        kept.append(line)
        for tag, strip_tabs in pending:
            body = []
            while True:
                if position >= len(lines):
                    raise ShellFormError(f"heredoc_unterminated:{tag}")
                candidate = lines[position]
                position += 1
                if (candidate.lstrip("\t") if strip_tabs else candidate) == tag:
                    break
                body.append(candidate)
            bodies.append("\n".join(body))
    return "\n".join(kept), bodies
