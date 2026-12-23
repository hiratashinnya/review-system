"""WSL の path を native 表記へ射影する境界と、不正な native 表記を許可の規則へ入れないこと。"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agy_delegate.managed_permissions import managed_form
from agy_delegate.native_paths import digest_value, native_executable_path, native_workspace_path, text_sha256


class NativeBoundaryTests(unittest.TestCase):
    def test_projection_is_not_os_cwd_and_rejects_unknown_distribution(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"WSL_DISTRO_NAME": "Synthetic"}):
            native = native_workspace_path(Path(directory))
            self.assertEqual(native, "//wsl.localhost/Synthetic" + directory)
            self.assertEqual(managed_form(native)["allow"][:2], [f"read_file({native})", f"write_file({native})"])
            self.assertEqual(native_executable_path(Path(directory)), native, "WSL の中の実行ファイル")
        with patch.dict("os.environ", {"WSL_DISTRO_NAME": "../untrusted"}), self.assertRaises(ValueError):
            native_workspace_path(Path("/tmp"))
        with self.assertRaises(ValueError):
            native_executable_path(Path("relative"))
        self.assertEqual(native_executable_path(Path("/mnt/c/Users/synthetic/agy.exe")),
                         "C:\\Users\\synthetic\\agy.exe")

    def test_backslash_in_the_resolved_path_is_not_projected(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"WSL_DISTRO_NAME": "Synthetic"}):
            broken = Path(directory) / "a\\b"
            broken.mkdir()
            with self.assertRaises(ValueError):
                native_workspace_path(broken)

    def test_hashes_are_stable_and_distinguish_text_from_values(self):
        self.assertEqual(digest_value({"a": 1, "b": 2}), digest_value({"b": 2, "a": 1}))
        self.assertNotEqual(text_sha256("a"), digest_value("a"))

    def test_unknown_native_rule_path_is_not_quoted_into_permission_command(self):
        for value in ("/tmp/'injection", "/tmp/$(command)", "/tmp/x\nnext", None,
                      "//wsl.localhost/Synthetic/tmp/'injection", "//wsl.localhost/Synthetic/tmp/$(command)"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                managed_form(value)
