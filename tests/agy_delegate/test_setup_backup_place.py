"""UT-TC-607-setup-02（保全物を Git の作業ツリーや安全でない置き場に作らず、途中の file を残さない）。UT-TD-607-setup の 2.。"""

import contextlib
import resource
import stat
import unittest
from unittest.mock import patch

from tests.agy_delegate.setup_case import SetupCase


@contextlib.contextmanager
def file_size_limit(size: int):
    """size バイトを超える書込を、空き容量の不足と同じく途中で OSError にする。"""
    limits = resource.getrlimit(resource.RLIMIT_FSIZE)
    resource.setrlimit(resource.RLIMIT_FSIZE, (size, limits[1]))
    try:
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, limits)


class SetupBackupPlaceTest(SetupCase):
    def refused(self, reason: str) -> None:
        self.assert_nothing_written({reason}, self.setup_command, "backup")

    def make_backup_dir(self) -> None:
        for directory in (".local", ".local/share", ".local/share/agy-delegate", self.backup_dir):
            (self.home / directory).mkdir(mode=0o700)

    def test_place_inside_a_git_worktree_is_refused(self):
        """UT-TC-607-setup-02a: 置き場か、home の上を含む祖先に .git（directory か file）が在れば断る。置き場が無ければ作らない。無くなれば写せる。"""
        for place in (self.home, self.home.parent, self.backup_dir):
            if place == self.backup_dir:
                self.make_backup_dir()
            marker = place / ".git"
            for create, remove in ((marker.mkdir, marker.rmdir), (marker.touch, marker.unlink)):
                with self.subTest(place=place.name, create=create.__name__):
                    create()
                    self.refused("settings_backup_inside_git_worktree")
                    remove()
        self.back_up()

    def test_symlink_into_a_worktree_is_not_followed(self):
        """UT-TC-607-setup-02b: 置き場の途中の symlink を辿らない（作業ツリーの中に directory も作らない）。"""
        inside, share = self.workspace / "inside", self.home / ".local/share"
        inside.mkdir()
        share.parent.mkdir(mode=0o700)
        share.symlink_to(inside)
        self.refused("settings_backup_unwritable")
        self.assertEqual(list(inside.iterdir()), [])

    def test_unusable_place_is_refused_without_a_partial_file(self):
        """UT-TC-607-setup-02c: 容量の不足・決められない home・他の利用者が読める directory。途中の file を残さず、mode を直さない。"""
        self.make_backup_dir()
        with self.subTest(place="full"), file_size_limit(100):
            self.refused("settings_backup_unwritable")
        with self.subTest(place="no-home"), patch("pwd.getpwuid", side_effect=KeyError("uid not found")):
            self.refused("settings_backup_unwritable")
        with self.subTest(place="mode"):
            self.backup_dir.chmod(0o755)
            self.refused("settings_backup_unwritable")
            self.assertEqual(stat.S_IMODE(self.backup_dir.stat().st_mode), 0o755)


if __name__ == "__main__":
    unittest.main()
