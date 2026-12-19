"""shell の本文の中の位置を求める: 対応する閉じ括弧と行の終わり（試験の支援）。"""

from tests.agy_delegate.shell_form_error import ShellFormError


def matching_close(source: str, index: int) -> int:
    """source[index] の開き括弧（( か {）に対応する閉じ括弧の位置。引用の中は数えない。"""
    opening = source[index]
    closing = ")" if opening == "(" else "}"
    depth, position, quote = 0, index, None
    while position < len(source):
        char = source[position]
        if char == "\\" and quote != "'":
            position += 2
            continue
        if quote:
            quote = None if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == opening:
            depth += 1
        elif char == closing:
            depth -= 1
            if depth == 0:
                return position
        position += 1
    raise ShellFormError("bracket_unterminated")


def line_end(source: str, index: int) -> int:
    """index から後の最初の改行の位置（無ければ末尾）。"""
    end = source.find("\n", index)
    return len(source) if end < 0 else end
