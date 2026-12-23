"""private state の試験が使う、一時の passwd home と private state の directory（managed/v1）。"""

from pathlib import Path

from agy_delegate.cohort_private_io import private_file_bytes
from agy_delegate.managed_state_directory import held_state_directory
from tests.agy_delegate.private_home import PrivateHomeCase


class CohortStoreFixture(PrivateHomeCase):
    """self.home は一時の passwd home、self.store は 0700 で作った managed/v1。"""

    def setUp(self):
        super().setUp()
        self.store = self.make_state_dir()

    def private_write(self, path: Path, content: bytes) -> None:
        path.write_bytes(content)
        path.chmod(0o600)

    def private_read(self, name: str) -> bytes:
        """production の辿り手で managed/v1 を開き、その中の file を読む。"""
        with held_state_directory() as directory:
            return private_file_bytes(directory, name)[0]
