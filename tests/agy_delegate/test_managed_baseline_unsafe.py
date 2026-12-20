"""UT-TC-607-managed（無い・壊れた・安全でない baseline）: UT-TD-607-managed-25。対象は agy_delegate.managed_baseline。

private state は一時 home に置く（tests/agy_delegate/private_home.py）。実 home・実 HOME に触れない。
"""

import json
import os
import unittest

from tests.agy_delegate.baseline_case import MISSING, BaselineCase


class MissingOrUnsafeBaselineTest(BaselineCase):
    def test_missing_baseline(self):
        """UT-TC-607-managed-25a: baseline が無い（setup apply の前）なら settings_baseline_missing。"""
        self.assertEqual(self.reasons(), {MISSING})

    def test_corrupt_baseline_content(self):
        """UT-TC-607-managed-25b: JSON でない・protocol 違い・鍵の欠落と余分・SHA-256 の形でない・exists が bool でない・
        exists と sha256 の食い違い（有るのに null・無いのに SHA-256）・過大。"""
        content = self.record()
        variants = [b"not json", {**content, "protocol": 2}, {**content, "protocol": True},
                    {k: v for k, v in content.items() if k != "shared"}, {**content, "extra": 1},
                    {**content, "global_other_sha256": "A" * 64}, {**content, "global_other_sha256": "a" * 63},
                    {**content, "project": {"exists": 0, "sha256": None}},
                    {**content, "shared": {"exists": True}},
                    {**content, "project": {"exists": True, "sha256": None}},
                    {**content, "shared": {"exists": False, "sha256": content["shared"]["sha256"]}},
                    json.dumps(content).encode() + b" " * (2 * 1024 * 1024)]
        for variant in variants:
            with self.subTest(variant=str(variant)[:60]):
                raw = variant if isinstance(variant, bytes) else json.dumps(variant).encode()
                self.baseline_file().write_bytes(raw)
                self.baseline_file().chmod(0o600)
                self.assertEqual(self.reasons(), {MISSING})

    def test_unsafe_baseline_file_or_directory(self):
        """UT-TC-607-managed-25c: 0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink は使わない。"""
        self.record()
        baseline = self.baseline_file()
        valid = baseline.read_bytes()

        def mode_0644():
            baseline.chmod(0o644)

        def hardlink():
            os.link(baseline, self.state_dir / "second")

        def symlink():
            other = self.settings_dir / "elsewhere.json"
            other.write_bytes(valid)
            other.chmod(0o600)
            baseline.unlink()
            baseline.symlink_to(other)

        def directory_mode():
            self.state_dir.chmod(0o755)

        def ancestor_symlink():
            state = self.home / ".local/state"
            moved = self.home / "moved-state"
            state.rename(moved)
            state.symlink_to(moved)
        for make_unsafe in (mode_0644, hardlink, symlink, directory_mode, ancestor_symlink):
            with self.subTest(case=make_unsafe.__name__):
                make_unsafe()
                self.assertEqual(self.reasons(), {MISSING})
                self.reset_state(valid)

    def reset_state(self, valid: bytes) -> None:
        state = self.home / ".local/state"
        if state.is_symlink():
            state.unlink()
            (self.home / "moved-state").rename(state)
        self.state_dir.chmod(0o700)
        for name in ("second", "baseline.json"):
            path = self.state_dir / name
            if path.is_symlink() or path.exists():
                path.unlink()
        self.baseline_file().write_bytes(valid)
        self.baseline_file().chmod(0o600)


if __name__ == "__main__":
    unittest.main()
