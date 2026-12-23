"""nonce付きOS読取adapterのclosed schemaと、秘密を外へ出さない失敗の射影。"""

import copy
import json
import subprocess
import unittest
from unittest.mock import patch

from agy_delegate.cohort_schema import validated_files
from agy_delegate.windows_binding_values import validated_windows_reply
from agy_delegate.windows_probe import read_windows_binding
from tests.unit.agy_runtime_cohort_fixture import RuntimeCohortFixture

PRESENT = {"exists": True, "sha256": "c" * 64, "acl_sha256": "d" * 64, "owner_sha256": "e" * 64}
ABSENT = {"exists": False, "sha256": None, "acl_sha256": None, "owner_sha256": None}


class WindowsBoundaryTests(RuntimeCohortFixture):
    def test_real_adapter_sends_path_as_data_and_uses_child_environment(self):
        request, calls = self.request, []

        def reply(argv, **options):
            calls.append((argv, options))
            wire = options["input"]
            self.assertIs(type(wire), bytes)
            self.assertFalse(wire.startswith(b"\xef\xbb\xbf"))
            frame = json.loads(wire.decode("utf-8"))
            output = json.dumps(self.windows_reply(frame["nonce"])).encode("utf-8-sig")
            return subprocess.CompletedProcess(argv, 0, output, b"")
        with patch("subprocess.run", side_effect=reply):
            observed = read_windows_binding(request)
        argv, options = calls[0]
        self.assertIn("-File", argv)
        self.assertNotIn("-Command", argv)
        self.assertNotIn(request.prompt, repr(argv))
        self.assertEqual(options["env"]["AGY_CLI_DISABLE_AUTO_UPDATE"], "true")
        self.assertFalse(observed["os_cwd_observed"])
        self.assertEqual(observed["agy_launches"], 0)

    def test_nonce_unknown_members_and_bool_numeric_coercion_are_rejected(self):
        original = self.windows_reply("nonce")
        self.assertEqual(validated_windows_reply(copy.deepcopy(original), "nonce"), original)
        variants = [{"nonce": "other"}, {"extra": "private-marker"}, {"settings_writes": False},
                    {"agy_launches": "0"}, {"update_disabled_for_child": "true"},
                    {"gateway_environment_present": True}, {"admin_gateway_candidate_absent": False},
                    {"os_cwd_observed": True}, {"agy_process_running": 0}, {"agy_process_running": None}]
        for change in variants:
            with self.subTest(change=change), self.assertRaises(ValueError):
                validated_windows_reply(copy.deepcopy(original) | change, "nonce")

    def test_stderr_failure_and_invalid_json_never_publish_original_message(self):
        request = self.request
        for output, errors, status in (("{", "", 0), ("{}", "private-marker /private/path", 0),
                                       ("{}", "", 2)):
            with self.subTest(output=output, status=status):
                completed = subprocess.CompletedProcess([], status, output.encode("utf-8"), errors.encode("utf-8"))
                with patch("subprocess.run", return_value=completed), self.assertRaises(ValueError) as error:
                    read_windows_binding(request)
                self.assertEqual(str(error.exception), "windows_binding_unverified")


class ValidatedFilesTests(unittest.TestCase):
    """helper の応答の files。global は必ず在り、在る層だけが指紋を持つ。"""

    def files(self, **changes):
        return {"global": PRESENT, "project": PRESENT, "shared": ABSENT} | changes

    def test_present_and_absent_layers_are_returned_unchanged(self):
        for files in (self.files(), self.files(project=ABSENT), self.files(shared=PRESENT)):
            self.assertEqual(validated_files(copy.deepcopy(files)), files)

    def test_missing_global_and_contradictory_metadata_are_rejected(self):
        cases = [{"global": ABSENT}, {"project": ABSENT | {"sha256": "a" * 64}},
                 {"global": PRESENT | {"acl_sha256": None}}, {"shared": PRESENT | {"exists": 0}},
                 {"shared": ABSENT | {"exists": 0}}, {"project": PRESENT | {"exists": 1}}]
        for change in cases:
            with self.subTest(change=change), self.assertRaises(ValueError):
                validated_files(self.files(**change))

    def test_unknown_missing_and_wrongly_typed_members_are_rejected(self):
        for value in (False, None, [], {}, self.files(admin=ABSENT)):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validated_files(value)
        for group in ("global", "project", "shared"):
            without = {key: value for key, value in self.files().items() if key != group}
            for value in (without, self.files(**{group: []}), self.files(**{group: PRESENT | {"unknown": "secret"}})):
                with self.subTest(group=group, value=value), self.assertRaises(ValueError):
                    validated_files(value)
            for field in PRESENT:
                for broken in ({key: value for key, value in PRESENT.items() if key != field},
                               PRESENT | {field: "secret"}):
                    with self.subTest(group=group, field=field, broken=broken), self.assertRaises(ValueError):
                        validated_files(self.files(**{group: broken}))
