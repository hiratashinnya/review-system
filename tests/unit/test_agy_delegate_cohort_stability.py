"""private state の file を読めないとき、OS の詳細を外へ出さない。"""

from unittest.mock import patch

from agy_delegate.managed_state_directory import held_state_directory
from agy_delegate.cohort_private_io import private_file_bytes
from tests.unit.test_agy_delegate_cohort_fixtures import CohortStoreFixture

NAME = "baseline.json"


class CohortStabilityTests(CohortStoreFixture):
    def test_unreadable_file_error_does_not_leak_os_detail(self):
        self.private_write(self.store / NAME, b"synthetic")
        with held_state_directory() as directory, \
                patch("agy_delegate.cohort_private_io.os.open", side_effect=PermissionError("secret")):
            with self.assertRaises(ValueError) as error:
                private_file_bytes(directory, NAME)
        self.assertEqual(str(error.exception), "cohort_file_unavailable")
        self.assertNotIn("secret", str(error.exception))
