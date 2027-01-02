"""private state の file の種別・権限・サイズの検査（private_file_bytes を直接呼ぶ）。"""

import os
from unittest.mock import patch

from tests.unit.test_agy_delegate_cohort_fixtures import CohortStoreFixture

NAME, CONTENT = "baseline.json", b"synthetic"


class CohortStorageTests(CohortStoreFixture):
    def setUp(self):
        super().setUp()
        self.file = self.store / NAME
        self.private_write(self.file, CONTENT)

    def assert_rejected(self, reason):
        with self.assertRaisesRegex(ValueError, f"^{reason}$"):
            self.private_read(NAME)

    def test_valid_private_snapshot_is_read_without_any_subprocess(self):
        with patch("subprocess.run") as child:
            self.assertEqual(self.private_read(NAME), CONTENT)
        child.assert_not_called()

    def test_missing_file_is_unavailable(self):
        self.file.unlink()
        self.assert_rejected("cohort_file_unavailable")

    def test_permission_symlink_hardlink_directory_and_fifo_fail_closed(self):
        self.file.chmod(0o644)
        self.assert_rejected("cohort_file_owner_or_mode_invalid")
        self.file.chmod(0o600)
        link = self.store / "alias"
        os.link(self.file, link)
        self.assert_rejected("cohort_file_type_invalid")
        self.file.unlink()
        for kind, create, reason in (
                ("symlink", lambda: self.file.symlink_to(link), "cohort_file_unavailable"),
                ("directory", self.file.mkdir, "cohort_file_unavailable"),
                ("fifo", lambda: os.mkfifo(self.file, mode=0o600), "cohort_file_type_invalid")):
            with self.subTest(kind=kind):
                create()
                self.assert_rejected(reason)
                self.file.rmdir() if kind == "directory" else self.file.unlink()

    def test_oversize_cannot_be_accepted(self):
        self.private_write(self.file, b"x" * 65536)
        self.assertEqual(len(self.private_read(NAME)), 65536)
        self.private_write(self.file, b"x" * 65537)
        self.assert_rejected("cohort_file_too_large")
