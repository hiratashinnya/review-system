"""baseline の試験の共通の前提（一時 home・設定 file・記録と照合の呼出し）。試験の支援。

対象は agy_delegate.managed_baseline の baseline_path()・record_baseline(global, project, shared)・
baseline_reasons(global, project, shared)。記録は書き先を確かめてから行う（private_home.py）。
"""

from tests.agy_delegate.managed_support import no_child_processes, reason_set, require_attr, require_module
from tests.agy_delegate.private_home import PrivateHomeCase
from tests.agy_delegate.settings_fixtures import global_document, write_settings

MODULE = "agy_delegate.managed_baseline"
MISSING = "settings_baseline_missing"
OTHER_CHANGED = "settings_global_other_members_changed"
PROJECT_CHANGED = "settings_project_layer_changed"
SHARED_CHANGED = "settings_shared_layer_changed"
KEYS = {"protocol", "recorded_utc", "global_other_sha256", "project", "shared"}
REMOVE = object()


class BaselineCase(PrivateHomeCase):
    def setUp(self):
        super().setUp()
        self.global_path = self.settings_dir / "global.json"
        self.project_path = self.settings_dir / "project.json"
        self.shared_path = self.settings_dir / "shared.json"
        self.global_document = global_document({"allow": ["read_file(x)"], "ask": [], "deny": []})
        write_settings(self.global_path, self.global_document)
        write_settings(self.shared_path, b'{"shared": true}\n')

    def paths(self):
        return self.global_path, self.project_path, self.shared_path

    def guarded_record_baseline(self):
        """record_baseline を、書き先が一時 home の下と確かめてから返す（外れたら書かずに失敗）。"""
        record_baseline = require_attr(MODULE, "record_baseline")
        self.assert_private_destination(require_module(MODULE))
        return record_baseline

    def record(self) -> dict:
        record_baseline = self.guarded_record_baseline()
        with no_child_processes():
            return record_baseline(*self.paths())

    def reasons(self) -> set[str]:
        baseline_reasons = require_attr(MODULE, "baseline_reasons")
        with no_child_processes():
            return reason_set(self, baseline_reasons(*self.paths()))

    def baseline_file(self):
        return self.state_dir / "baseline.json"

    def rewrite_global(self, **changes) -> None:
        document = dict(self.global_document)
        for key, value in changes.items():
            if value is REMOVE:
                document.pop(key, None)
            else:
                document[key] = value
        write_settings(self.global_path, document)
