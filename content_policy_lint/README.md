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

`policy.json` defines file types using case-sensitive whole-path `fnmatchcase`
globs (`*` and `**` can match slashes), regex rules applied to each line and a
complete matrix (`true` prohibits, `false` permits). Unclassified paths use
`default`; ambiguous types or missing matrix cells are errors. Each match is
reported separately, including matches from different rules at the same locus.
Only UTF-8 regular files are supported; invalid encoding, NUL, symlinks,
submodules and unmerged index entries are errors, not silent exclusions.

Exit codes: 0 clean, 1 violations, 2 configuration or scan error. JSON output
includes counts and each occurrence. The initial policy is a proposed rule set;
no baseline, per-file suppression, CI or Stop hook integration is provided.
