"""UT-TC-607-flow-10（Windows helper の script と Python の応答の検査が、同じ欄を持つ）。

script は Windows でしか動かないので、成功の応答を作る式の欄の名前を読んで、Python が受け入れる応答と比べる。
"""

import re
import unittest
from pathlib import Path

import agy_delegate
from agy_delegate.windows_binding_values import validated_windows_reply
from tests.agy_delegate.child_boundary import ChildBoundary
from tests.agy_delegate.private_home import PrivateHomeCase
from tests.agy_delegate.synthetic_machine import SyntheticMachine

SCRIPT = Path(agy_delegate.__file__).with_name("windows_binding.ps1")
SUCCESS_REPLY = re.compile(r"@\{(ok=\$true;.*)\} \| ConvertTo-Json")


class WindowsHelperScriptTest(PrivateHomeCase):
    def test_script_and_validator_agree_on_the_reply_fields(self):
        """UT-TC-607-flow-10a: 残存の欄 agy_process_running を含む応答を Python が受け入れ、script も同じ欄だけを返す。"""
        machine = SyntheticMachine(self, "#!/bin/sh\n")
        boundary = ChildBoundary(machine.executable)
        success = SUCCESS_REPLY.search(SCRIPT.read_text(encoding="utf-8")).group(1)
        self.assertEqual(set(re.findall(r"(?:^|;)([a-z0-9_]+)=", success)), set(boundary.windows_reply("nonce")))
        for running in (False, True):
            boundary.reply_changes = {"agy_process_running": running}
            reply = boundary.windows_reply("nonce")
            self.assertEqual(validated_windows_reply(reply, "nonce"), reply)


if __name__ == "__main__":
    unittest.main()
