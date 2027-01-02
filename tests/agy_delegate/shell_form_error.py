"""shell の字句解析が、閉包を求められない形に当たったことを示す例外（試験の支援）。"""


class ShellFormError(ValueError):
    """閉包を求められない shell の形（未終端の heredoc や引用など）。"""
