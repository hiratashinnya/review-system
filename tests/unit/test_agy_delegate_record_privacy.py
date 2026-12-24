"""record_privacy の契約検査と、未確定の印の確定。"""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agy_delegate.records import confirm_record, save_record, state_root
from agy_delegate.types import Result
from tests.unit.agy_delegate_fixtures import FakeWorkspace


class RecordPrivacyTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeWorkspace()
        self.addCleanup(self.fake.close)

    def test_records_are_private_from_creation_and_no_double_response(self):
        request = self.fake.request()
        root = state_root(self.fake.workspace)
        result = Result("private", classification="success_candidate", response="private response",
                        agy_exit_code=0, status="SUCCESS", conversation_id="conversation-private", agy_prompt_launches=1)
        (root / result.run_id).mkdir()
        real_open = os.open
        observations = []

        def observe(path, flags, mode):
            descriptor = real_open(path, flags, mode)
            observations.append((mode, os.fstat(descriptor).st_mode & 0o777))
            return descriptor
        previous_umask = os.umask(0)
        try:
            with patch("agy_delegate.records.os.open", side_effect=observe):
                confirm_record(save_record(root, request, result))
        finally:
            os.umask(previous_umask)
        self.assertEqual(observations, [(0o600, 0o600)] * 5)
        summary = json.loads((root / "conversation-conversation-private.json").read_text())
        self.assertNotIn("response", summary)
        self.assertNotIn("error", summary)
        self.assertEqual(json.loads((root / "private/result.json").read_text())["response"],
                         "private response")


class RecordConfirmationTests(unittest.TestCase):
    def test_confirmation_removes_every_marker_and_keeps_the_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            markers = [root / "result.pending", root / "conversation-a.pending"]
            for path in (*markers, root / "result.json"):
                path.touch(mode=0o600)
            confirm_record(markers)
            self.assertEqual([path.name for path in root.iterdir()], ["result.json"])
