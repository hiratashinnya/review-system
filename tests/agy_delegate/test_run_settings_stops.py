"""UT-TC-607-flow-03（設定・層・baseline で、子プロセスを起動せずに止まる run）。UT-TD-607-flow の 2.。"""

import unittest

from tests.agy_delegate.run_flow_case import RunFlowCase
from tests.agy_delegate.settings_fixtures import CORPUS, native_root


class SettingsStopTest(RunFlowCase):
    def layer_bytes(self) -> dict:
        return {name: path.read_bytes() if path.exists() else None for name, path in self.files.items()}

    def assert_stopped_before_children(self, expected) -> None:
        """子プロセスを起動せず、設定を書かず、実行記録を残し、lock を解放する。"""
        before = self.layer_bytes()
        result = self.run_request()
        self.assert_stopped(result, expected)
        self.assert_recorded(result)
        self.assert_locks_released()
        self.assertEqual(self.layer_bytes(), before)

    def unmanaged_forms(self):
        """葉 CP の failure_behavior の理由ごとに、W の管理形を1か所だけ変えた permissions。"""
        native, form = native_root(self.workspace), self.form(self.workspace)

        def without(path):
            return form | {"deny": [rule for rule in form["deny"] if rule != f"write_file({native}/{path})"]}
        yield "ask_present", form | {"ask": [f"write_file({native})"]}
        yield "allow_too_broad", self.form(self.machine.main)
        yield "command_not_read_only", form | {"allow": [*form["allow"], "command(regex:.*)"]}
        yield "corpus_deny_missing", without(CORPUS)
        yield "execution_deny_missing", without("agy_delegate")
        yield "instruction_deny_missing", without("CLAUDE.local.md")
        yield "unrecognized", form | {"allow": [*form["allow"], "read_url(https://example.invalid)"]}

    def test_unmanaged_permissions_stop_before_any_child(self):
        """UT-TC-607-flow-03a: 管理形でない global は、その理由だけで止まる（ST-TC-607-10 の s1〜s4 と、E・G の deny の欠落）。"""
        for reason, permissions in self.unmanaged_forms():
            with self.subTest(reason=reason):
                self.machine.write_global(permissions)
                self.assert_stopped_before_children({f"settings_global_{reason}"})

    def test_layers_and_other_members_must_match_the_baseline(self):
        """UT-TC-607-flow-03b: project・shared の有無と内容、permissions 以外が baseline と違えば止まる（s5・s6）。"""
        for name in ("project", "shared"):
            original = self.files[name].read_bytes()
            for change in (b'{"permissions": {}}', None):
                with self.subTest(layer=name, change=change):
                    self.files[name].write_bytes(change) if change else self.files[name].unlink()
                    self.assert_stopped_before_children({f"settings_{name}_layer_changed"})
            self.files[name].write_bytes(original)
        self.machine.write_global(self.form(self.workspace), model="別のモデル")
        self.assert_stopped_before_children({"settings_global_other_members_changed"})

    def test_every_settings_reason_is_reported_together(self):
        """UT-TC-607-flow-03c: 分類と baseline の理由は、当たるものを全部返す。baseline が無ければ missing も返す。"""
        self.machine.write_global(self.form(self.workspace) | {"ask": ["read_file(x)"]}, model="別のモデル")
        self.files["shared"].unlink()
        self.assert_stopped_before_children({"settings_global_ask_present", "settings_global_other_members_changed",
                                             "settings_shared_layer_changed"})
        (self.store / "baseline.json").unlink()
        self.assert_stopped_before_children({"settings_global_ask_present", "settings_baseline_missing"})


if __name__ == "__main__":
    unittest.main()
