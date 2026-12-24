"""prompt を shell 文字列へ連結せず、有限時間の子プロセスを実行する。"""

import subprocess

from .results import normalize
from .launch_profile import child_environment, native_arguments
from .types import Request, Result


def execute_prompt(request: Request, run_id: str) -> Result:
    """依頼を渡す agy を起動し、応答から決まる欄だけを持つ Result を返す。照合と観測は呼出元が行う。"""
    argv = native_arguments(request.executable, "--output-format", "json",
                            "--print-timeout", f"{request.print_timeout}s")
    if request.conversation is not None:
        argv.extend(["--conversation", request.conversation])
    argv.extend(["-p", request.prompt])
    try:
        child = subprocess.run(argv, cwd=request.workspace.resolve(), capture_output=True,
                               encoding="utf-8", errors="replace", check=False,
                               timeout=request.print_timeout + 10, env=child_environment())
        return normalize(run_id, child.stdout, child.stderr, child.returncode)
    except subprocess.TimeoutExpired as exc:
        stdout = _captured_text(exc.stdout)
        stderr = _captured_text(exc.stderr)
        result = normalize(run_id, stdout, stderr + "\nprint timeout", -1)
        result.reasons.append("process_timeout")
        return result


def _captured_text(value: str | bytes | None) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value or ""
