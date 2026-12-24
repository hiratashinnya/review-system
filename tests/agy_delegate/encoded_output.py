"""実際の stdout と同じく、符号化で表せない文字を書くと UnicodeEncodeError になる出力先。試験の支援。"""

from io import BytesIO, TextIOWrapper


class EncodedOutput(TextIOWrapper):
    """encoding の stdout の代わり（StringIO はどの文字も受けるので、この失敗を起こさない）。"""

    def __init__(self, encoding: str):
        written = BytesIO()
        super().__init__(written, encoding=encoding)
        self.written = written

    def getvalue(self) -> str:
        """書いた bytes を、同じ encoding で読んだ文字。"""
        self.flush()
        return self.written.getvalue().decode(self.encoding)
