"""ラッパー境界の入力と正規化結果。"""

from dataclasses import dataclass, field
from pathlib import Path
from .usage_types import TokenUsage


@dataclass(frozen=True)
class Request:
    workspace: Path
    executable: Path
    prompt: str
    print_timeout: int = 120
    conversation: str | None = None
    images: bool = False
    brain: Path | None = None
    caller_state: str | None = None


@dataclass
class Result:
    """時刻は UTC の ISO 8601、*_sha256 は fingerprint（path そのものは持たない）。得られなかった観測は None。

    *_at_accept は lock の前、*_at_launch と *_at_exit は依頼を渡す agy の起動の直前と終了の直後の値。
    """

    run_id: str
    classification: str = "preflight_failed"
    reasons: list[str] = field(default_factory=list)
    guidance: list[str] = field(default_factory=list)
    agy_exit_code: int | None = None
    status: str | None = None
    conversation_id: str | None = None
    response: str | None = None
    error: str | None = None
    denied_actions: list = field(default_factory=list)
    truncated: bool = False
    artifacts: list[str] = field(default_factory=list)
    agy_version: str | None = None
    stderr_length: int = 0
    workspace_changes: list[dict[str, str]] = field(default_factory=list)
    workspace_change_limitations: list[str] = field(default_factory=list)
    usage: TokenUsage | None = None
    accepted_utc: str | None = None
    lock_acquired_utc: str | None = None
    agy_started_utc: str | None = None
    agy_finished_utc: str | None = None
    finished_utc: str | None = None
    agy_launches: int = 0
    agy_prompt_launches: int = 0
    lock_attempts: list[dict[str, str | bool]] = field(default_factory=list)
    settings_sha256_at_accept: str | None = None
    settings_sha256_at_launch: str | None = None
    settings_sha256_at_exit: str | None = None
    write_root_sha256_at_accept: str | None = None
    write_root_sha256_at_launch: str | None = None
    write_root_sha256_at_exit: str | None = None
    wrapper_root_sha256: str | None = None

    @property
    def exit_code(self) -> int:
        return 0 if self.classification == "success_candidate" else 1
