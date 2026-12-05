# content_policy_lint

Read-only content placement checks using the Python standard library.

```bash
python3 -m content_policy_lint check
python3 -m content_policy_lint check --format json
python3 -m content_policy_lint check --paths CLAUDE.md
```

The default scope is all stage-zero regular files in the Git index, read from
the worktree. Explicit paths can include new files. Paths are repository-relative;
`--root` must point at a Git worktree root. No files are modified.

`policy.json` defines case-sensitive repository-relative path globs, regex rules
applied to each line, named remediation messages and a complete matrix
(`true` prohibits, `false` permits). A glob matches the entire path: `*`, `?`
and character classes match within a path segment; a standalone `**` matches
zero or more segments. Unclassified paths use `default`; ambiguous types or
missing matrix cells are errors. Rules reference a remediation by name; missing
or empty messages are configuration errors. Each violation includes the resolved
message in both output formats. The scanner does not choose a record destination.
Each match is reported separately, including matches from different rules at the
same locus. Only UTF-8 regular files are supported; invalid encoding, NUL,
symlinks, submodules and unmerged index entries are errors, not silent exclusions.

The proposed placement policy allows structured per-tool ADR records at
`<tool>/adr/ADR-*.toml`, shared rationale and the existing `adr/rationale.md`,
troubleshooting and designated records. The remediation distinguishes these
record types and equivalent test-data rewrites. See [ADR](../adr/README.md) and
[rationale](../.ai/rationale/README.md) for the recording contracts.

Exit codes: 0 clean, 1 violations, 2 configuration or scan error. JSON output
includes counts and each occurrence. The policy remains proposed; no baseline,
per-file suppression, CI or Stop hook integration is provided.
