# gh-create-issue — 回復手順

## Project を扱う手段がない

Project の読み書き手段が無い場合は、Issue／Project への write 前に fail-close で停止する。ユーザーが Issue の作成または更新を改めて明示した場合だけ、Issue 本体を作成し、Project item と fields は変更せず、次の手動設定表を本文末尾へ追記する。

```markdown
## Project fields（実行環境の制約により自動設定できず・要手動設定）

<利用できない手段>
**live metadata（field ID / option 名）を取得できていないため下記は推奨値**

| フィールド | 推奨値 | 根拠 |
|---|---|---|
| Project item | 未追加 | <理由> |
| Status | `Inbox` | 新規起票 |
| Workstream | <値 or **要判断**> | <根拠 or live option 未取得> |
| Priority | <値> | <オーナー指定または AI 推奨の根拠> |
| Horizon | <値> | <オーナー指定または AI 推奨の根拠。Deferred は明示承認済みの場合のみ> |
| Review date | <明示指定値 or 不要> | Deferred のときは確認済みの日付が必須。その他は明示指定時のみ |
```

live metadata を取得できていない事実を明記し、記憶から option 名を埋めない。`Priority` / `Horizon` は共通 Skill §5 に従って指定値または根拠付き推奨値を本文に記載し、通常値の確認を求めない。推奨値は着手認可ではない。`Deferred` と `Review date` の既存承認境界は維持する。必要な metadata の欠落・不一致は共通 Skill §2 の停止条件であり、推奨値の承認省略とは区別する。この代替手順を metadata 不一致一般の継続許可として使わない。live option を確認できない推奨値は Project への設定済みと記載しない。`area:harness` の Issue は `## 対象 harness` を本文へ記載する。Project の `Harness` field は設定・照合せず、その field を設定できないことを理由に停止または未完了扱いにしない。完了報告では Project item 未追加を部分成功として明示する。

## Issue は作成できたが Project 反映に失敗した

Issue URL、成功した項目、Project 未追加、未設定 fields、relations の状態を記録して fail-close で停止する。別 Project を推測して追加しない。安全に修正できる範囲だけを修正し、read-back で確認する。修正手段が無ければ未設定項目とオーナーが行う操作を報告する。Project の `Harness` field は更新対象外なので、更新できない場合も停止理由・未完了項目にしない。Harness 情報は Issue 本文の `## 対象 harness` を正とする。

## Claude Code でサブエージェントの draft が表示されない／表示を確認できない（Issue #632）

本文は `tmp/_handoff/gh-create-issue--<key>.md` に書かれる。SubagentStop hook は、JSON化後9,000文字以内なら `systemMessage` で全文を表示し、成功／fallbackを `<handoff-path>.receipt.json` に記録する。`additionalContext` による主文脈通知は前提にしない。

1. Task完了後、主文脈は必ずreceiptをReadする。`status: displayed` なら再掲しない。receiptが無い、読めない、または `fallback_required` なら handoff をReadして全文をそのまま提示する。
2. receiptが `displayed` でもチャット表示を確認できない場合は、同じくhandoffを全文提示する。
3. stderr の `draft-display-stop` evidence に `NO_HANDOFF_LINE` があれば最終応答にパスが無い。サブエージェントの `SUMMARY` 相当を報告し、推測でGitHubを変更しない。`HANDOFF_UNREADABLE` はファイルが安全に読めない状態、`HOOK_OUTPUT_LIMIT` はhook出力上限超過である。hook起動失敗・receipt欠落も主文脈のfallback条件として扱う。

draftをオーナーが確認するまで `mode: create` の起票へ進まない。
