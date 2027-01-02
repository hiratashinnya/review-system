"""実測型に沿う合成データと fake agy。実測 JSON 自体は fixtures に置く。"""

import json
from unittest.mock import patch

from tests.agy_delegate.child_boundary import ChildBoundary
from tests.agy_delegate.private_home import PrivateHomeCase
from tests.agy_delegate.synthetic_machine import SyntheticMachine, new_request

FAKE = '''#!/usr/bin/env python3
import json, pathlib, sys
args = sys.argv[1:]
if args == ['--project', 'default-cli-project', '--version']:
    print('1.4.8')
    sys.exit(0)
data = json.loads(args[args.index('-p') + 1])
pathlib.Path('launched.json').write_text(json.dumps(args))
with pathlib.Path('launch-count.txt').open('a') as log:
    log.write('launch\\n')
if 'image' in data:
    image = pathlib.Path(data['image'])
    image.parent.mkdir(parents=True, exist_ok=True)
    image.write_bytes(data.get('image_bytes', 'new').encode())
print(data.get('stdout', json.dumps(data.get('output', {}))))
print(data.get('stderr', ''), file=sys.stderr)
sys.exit(data.get('exit', 0))
'''


def synthetic_success(identity="conversation-1", response="result"):
    return dict(status="SUCCESS", denied_actions=[], conversation_id=identity, response=response,
                duration_seconds=1.0, num_turns=1, usage={name: 0 for name in
                ("input_tokens", "output_tokens", "thinking_tokens", "cache_read_tokens", "total_tokens")})


class FakeWorkspace:
    """TestCase を継承しない試験から使う合成のマシン。workspace は run が止まらない依頼元で、close が差替えを戻す。"""

    def __init__(self):
        self._home = PrivateHomeCase()
        try:
            self._home.setUp()
            self.machine = SyntheticMachine(self._home, FAKE)
        except BaseException:
            self.close()
            raise
        self.workspace, self.executable = self.machine.workspace, self.machine.executable
        self.state_directory = self._home.state_dir
        self.brain = self.workspace / "brain"
        self.brain.mkdir()

    def request(self, output=None, **kwargs):
        payload = {"output": output or synthetic_success()}
        kwargs.setdefault("caller_state", "ready")
        return new_request(workspace=self.workspace, executable=self.executable, prompt=json.dumps(payload),
                           print_timeout=1, **kwargs)

    def close(self):
        self._home.doCleanups()


def run_synthetic(request, boundary=None):
    """検査を差し替えずに run し、子プロセスの起動だけを差し替える。boundary で起動の前後に割り込める。"""
    from agy_delegate.runner import run
    with patch("subprocess.run", side_effect=boundary or ChildBoundary(request.executable)):
        return run(request)
