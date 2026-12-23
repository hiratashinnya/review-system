"""run lock の試験の共通の前提（一時 home・別の fd での保持と検査・取得の試行の観測）。試験の支援。

対象は agy_delegate.run_lock の held_run_lock()。取得の前に、書き先が一時 home の下であることを確かめる（private_home.py）。
"""

import contextlib
import fcntl
import os
from types import SimpleNamespace
from unittest.mock import patch

from agy_delegate.managed_state_directory import state_directory
from tests.agy_delegate.managed_support import require_attr, require_module
from tests.agy_delegate.private_home import PrivateHomeCase

MODULE = "agy_delegate.run_lock"
REAL_FLOCK = fcntl.flock


@contextlib.contextmanager
def observed_attempts():
    """取得の試行の flock の op を記録する。解放を待つ試行と sleep は、待たずにその場で失敗にする。"""
    operations = []

    def attempt(descriptor, operation):
        if not operation & fcntl.LOCK_UN:
            operations.append(operation)
            if not operation & fcntl.LOCK_NB:
                raise AssertionError("waiting_lock_attempt")
        return REAL_FLOCK(descriptor, operation)
    with patch("fcntl.flock", side_effect=attempt), \
            patch("time.sleep", side_effect=AssertionError("waited_for_lock")):
        yield operations


class RunLockCase(PrivateHomeCase):
    def setUp(self):
        super().setUp()
        self.lock_file = self.state_dir / "run.lock"
        self.held_run_lock = require_attr(MODULE, "held_run_lock")
        names = vars(require_module(MODULE))
        self.assert_private_destination(SimpleNamespace(**names, baseline_path=state_directory))
        bound = [name for name, value in names.items() if value is REAL_FLOCK]
        self.assertEqual(bound, [], "fcntl.flock を import 時に束縛している（試行を観測できない）")

    def refused_reason(self) -> str:
        """取得が ValueError で断られ、本体に入らないことを確かめて、理由を返す。"""
        with self.assertRaises(ValueError) as caught, self.held_run_lock():
            self.fail("lock を取れていないのに本体に入った")
        return str(caught.exception)

    @contextlib.contextmanager
    def other_holder(self):
        """別の run の代わりに、別の fd で run lock を保持する。"""
        descriptor = os.open(self.lock_file, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            REAL_FLOCK(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield descriptor
        finally:
            os.close(descriptor)

    def is_held(self) -> bool:
        """別の fd で共有 lock も取れなければ、排他で保持されている。"""
        self.assertTrue(self.lock_file.is_file(), f"run lock の file が無い: {self.lock_file}")
        descriptor = os.open(self.lock_file, os.O_RDONLY)
        try:
            REAL_FLOCK(descriptor, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        finally:
            os.close(descriptor)
        return False

    def lock_descriptors(self) -> list[int]:
        """このプロセスが run.lock に開いている fd。"""
        target, found = self.lock_file.stat(), []
        for descriptor in map(int, os.listdir("/proc/self/fd")):
            with contextlib.suppress(OSError):
                if os.path.samestat(os.fstat(descriptor), target):
                    found.append(descriptor)
        return found

    def lock_entry(self) -> tuple[int, bytes]:
        """file が作り直されず、中身も書かれていないことの比較用。"""
        return self.lock_file.stat().st_ino, self.lock_file.read_bytes()
