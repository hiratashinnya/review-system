"""UT-TC-607-setup-07e・07f（適用のどの時点で設定や層が変わっても、確かめていない中身を認めも報告もしない）。UT-TD-607-setup の 2.。"""

import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.agy_delegate.file_open_moments import opens_of
from tests.agy_delegate.setup_case import SetupCase

REAL_REPLACE = os.replace
RULE, CREDITS, MODEL = {"allow": ["read_file(C:/)"]}, {"useG1Credits": True}, {"model": "並行"}


class SetupApplyChangeTest(SetupCase):
    """global は別の依頼元の管理形で、baseline は記録済み。保全し直して適用する途中で、lock を取らない別のプログラムが変える。"""

    def setUp(self):
        super().setUp()
        self.machine.write_managed_global(self.other)
        self.machine.record_baseline()
        self.backup = self.back_up()

    def disk(self) -> dict[Path, bytes]:
        return {path: path.read_bytes() for path in (*self.files.values(), self.baseline_file)}

    def restore(self, state: dict[Path, bytes]) -> None:
        for path, raw in state.items():
            path.write_bytes(raw)

    def disturbed_applies(self, layer: str, members: dict):
        """layer の file を開くどれか1回の直前に、members を書き足す適用。開く回ごとの (何回目か, 報告, 残りうる中身)。

        残りうる中身は、書き足された後の、書込のそれぞれの直後（そこで異常終了した場合）と、適用が返った後の、設定・層・baseline。
        """
        target, start = self.files[layer], self.disk()

        def change():
            target.write_text(json.dumps(json.loads(target.read_bytes()) | members), encoding="utf-8")

        def replace(source, destination, **options):
            REAL_REPLACE(source, destination, **options)
            if len(opens) >= moment:
                states.append(self.disk())
        with opens_of(target) as undisturbed:
            self.applied = self.apply(self.backup)
        self.assertEqual(self.applied["reasons"], [])
        for moment in range(1, len(undisturbed) + 1):
            self.restore(start)
            states = []
            with opens_of(target, moment, change) as opens, patch("os.replace", side_effect=replace):
                report = self.apply(self.backup)
            yield moment, report, [*states, self.disk()]
        self.restore(start)

    def test_change_at_any_moment_stops_the_next_run(self):
        """UT-TC-607-setup-07e: どの時点で層に許可が足されても、permissions 以外が変わっても、また、その後のどの書込の直後に異常終了しても、次の run は agy を起動せずに止まる。"""
        for layer, members, reason in (("project", RULE, "settings_project_layer_changed"), ("shared", RULE, "settings_shared_layer_changed"),
                                       ("global", CREDITS, "settings_global_other_members_changed"),
                                       ("global", MODEL, "settings_global_other_members_changed")):
            for moment, _report, states in self.disturbed_applies(layer, members):
                for number, state in enumerate(states):
                    with self.subTest(layer=layer, members=[*members], moment=moment, state=number):
                        self.restore(state)
                        self.counts.update(dict.fromkeys(self.counts, 0))
                        self.assert_stopped(self.run_request(prompt=self.new_conversation_prompt()), {reason})

    def test_reported_sha256_is_that_of_the_verified_settings(self):
        """UT-TC-607-setup-07f: 前の SHA-256 は、いつでも保全物のもの。成功なら、後の SHA-256 は、適用が書いて確かめた中身のもの。"""
        for members in ({"permissions": RULE}, CREDITS):
            for moment, report, _states in self.disturbed_applies("global", members):
                with self.subTest(members=[*members], moment=moment):
                    self.assertIn(report["settings_sha256_before"], (None, self.backup["sha256"]))
                    if report["applied_utc"]:
                        self.assertEqual(report["settings_sha256_after"], self.applied["settings_sha256_after"])


if __name__ == "__main__":
    unittest.main()
