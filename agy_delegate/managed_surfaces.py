"""管理形が書込を deny する、依頼元 W の root からの相対の置き場（corpus・実行面 E・指示文 G）。

E と G は実装の1定数を正本とし、文書（README・.ai/agents/agy-delegate.md。G は .ai/skills/agy-delegate/SKILL.md も）はこれと一致させる。
E の Python package は hook・gate の起動口からの import 閉包（tests/agy_delegate の 09a が照合する）。
"""

CORPUS_NODES_PATH = "doc-system-v2/nodes"
EXECUTION_SURFACE_PATHS = (
    ".git", ".claude", ".codex", ".githooks",
    "adr", "agent_command_gate", "agy_delegate", "ai_layout", "blocker_gate", "branch_source",
    "codex_hook_trust", "codex_worktree_exec", "draft_display", "dsv2", "feedback_ledger", "gitgate",
    "guidance_sync", "harness_trace", "issue_envelope", "issue_start", "karte", "karte_notify", "karte_stop_once",
)
AGENT_INSTRUCTION_PATHS = (
    "CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "AGENTS.override.md", ".ai", ".agents", ".github",
)
