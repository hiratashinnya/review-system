"""閉包の計算の支援を自己検査するための、合成の W（hook の設定・script・package）を作る（試験の支援）。"""

import json
from pathlib import Path

BASE_SCRIPTS = {
    ".claude/hooks/a.sh": (
        '#!/usr/bin/env bash\n'
        '# python3 -m epsilon は注釈なので起動に数えない\n'
        'PROJECT_ROOT="${CLAUDE_PROJECT_DIR:-$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)}"\n'
        'export PYTHONPATH="$PROJECT_ROOT${PYTHONPATH:+:$PYTHONPATH}"\n'
        'command -v python3 >/dev/null 2>&1 || exit 0\n'
        'echo "python3 -m epsilon は文言なので起動に数えない" >&2\n'
        'exec python3 -P -m alpha "${1:-}" || echo "python3 exited with $?" >&2\n'),
    ".claude/hooks/b.sh": (
        '#!/usr/bin/env bash\n'
        'HOOK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
        'if ! source "${HOOK_DIR}/lib.sh" 2>/dev/null; then exit 0; fi\n'
        'setsid bash "${HOOK_DIR}/c.sh" "x" \\\n  >> "$LOG" 2>&1 < /dev/null &\n'
        'R="$CLAUDE_PROJECT_DIR" python3 -I - "$1" > "$out" <<\'PY\'\n'
        'import os\nimport sys\nsys.path.insert(0, os.environ["R"])\nfrom eta import value\n'
        'NAMES = {"python", "python3"}\nPY\n'
        'if ! payload="$(python3 - "$x" <<\'PYEOF\'\nimport json\nprint(json.dumps({"a": "("}))\nPYEOF\n)"; then\n'
        '  exit 0\nfi\n'),
    ".claude/hooks/c.sh": (
        '#!/usr/bin/env bash\n'
        'HOOK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
        'REPO_ROOT="$(cd "${HOOK_DIR}/../.." 2>/dev/null && pwd)"\n'
        'limiter="timeout -k 5 30"\n'
        'case "$1" in\n  *python3*) ;;\n  *) exit 0 ;;\nesac\n'
        'out="$(cd "$REPO_ROOT" && $limiter python3 -m gamma run \\\n  --flag 2>&1)"\n'
        "printf '%s' \"$out\" | python3 -m beta.core\n"),
    ".claude/hooks/lib.sh": 'warn() { printf "python3 が無い: %s\\n" "$1" >&2; }\n',
    ".claude/hooks/lonely.sh": '#!/bin/sh\npython3 -m iota\n',
    ".claude/hooks/notes.md": 'python3 -m kappa（script ではないので読まない）\n',
    ".codex/hooks/ref.py": ('#!/usr/bin/env python3\nimport sys\nfrom pathlib import Path\n'
                            'sys.path.insert(0, str(Path(__file__).resolve().parents[2]))\n'
                            'from theta.reference import context\n'),
    ".githooks/pre-commit": ('#!/bin/sh\nrepo_root=$(git rev-parse --show-toplevel)\n'
                             'cd "$repo_root"\npython3 -m json.tool /dev/null\n'),
}
BASE_PACKAGES = {
    "alpha/__init__.py": "def load():\n    import beta.core\n    return beta.core\n",
    "beta/__init__.py": "", "beta/core.py": "from . import helper\n",
    "beta/helper.py": ("import subprocess\nimport sys\n\n\ndef run():\n"
                       "    subprocess.run([sys.executable, '-I', '-m', 'zeta'], check=False)\n"),
    "gamma/__init__.py": "", "gamma/__main__.py": "import delta\n",
    "delta/__init__.py": "", "epsilon/__init__.py": "", "zeta/__init__.py": "",
    "eta/__init__.py": "value = 1\n", "theta/__init__.py": "", "theta/reference.py": "context = 1\n",
    "iota/__init__.py": "", "kappa/__init__.py": "",
}
BASE_CLOSURE = {"alpha", "beta", "gamma", "delta", "zeta", "eta", "theta", "iota"}
CLAUDE_COMMANDS = ['bash "$CLAUDE_PROJECT_DIR"/.claude/hooks/a.sh pre',
                   '"${CLAUDE_PROJECT_DIR}/.claude/hooks/b.sh"']
CODEX_COMMANDS = ['python3 "$(git rev-parse --show-toplevel)/.codex/hooks/ref.py"']


def build_repo(root: Path, scripts: dict | None = None, packages: dict | None = None,
               claude_commands: list | None = None) -> Path:
    """BASE_* に scripts・packages を上書きした合成の W を root に作る。"""
    files = {**BASE_SCRIPTS, **(scripts or {}), **BASE_PACKAGES, **(packages or {})}
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    hooks = [{"hooks": [{"type": "command", "command": command}]}
             for command in (claude_commands if claude_commands is not None else CLAUDE_COMMANDS)]
    (root / ".claude/settings.json").write_text(json.dumps({"hooks": {"PreToolUse": hooks}}), encoding="utf-8")
    codex = [{"hooks": [{"type": "command", "command": command}]} for command in CODEX_COMMANDS]
    (root / ".codex/hooks.json").write_text(json.dumps({"hooks": {"SessionStart": codex}}), encoding="utf-8")
    return root
