"""workspace_lock の契約検査（取得は1回だけ試み、保持中は待たずに失敗する）。"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agy_delegate.records import execution_lock, state_root


class WorkspaceLockTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = state_root(Path(temporary.name))
        self.lock = self.root / "workspace.lock"

    def test_held_workspace_lock_fails_without_waiting_and_is_kept(self):
        with execution_lock(self.root):
            with patch("time.sleep", side_effect=AssertionError("waited_for_lock")):
                with self.assertRaisesRegex(ValueError, "^workspace_lock_busy$"):
                    with execution_lock(self.root):
                        self.fail("保持中の lock を取れた")
            self.assertTrue(self.lock.is_dir())
        self.assertFalse(self.lock.exists())
        with execution_lock(self.root):
            self.assertTrue(self.lock.is_dir())
