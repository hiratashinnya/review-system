---
name: gh-create-issue
description: GitHub Issue の draft または作成を依頼された時に、重複確認、本文作成、ラベル分類、Project fields・親子関係・依存関係の設定、作成後検証を安全に行う。作成の明示依頼がある場合だけ実作成し、draft 依頼では提示に限定する。
---

## 共通本文

この資産の共通本文は [gh-create-issue の共通本文](../../../.ai/skills/gh-create-issue/SKILL.md) にあります。手順の実体です。**Claude Code の主文脈は共通本文を読んで自分で実行しない**（コンテキストを圧迫するため）。実行主体は [`gh-create-issue` エージェント](../../agents/gh-create-issue.md)で、主文脈は下記の委譲と取り次ぎだけを行う。

## Claude Code 固有：サブエージェント専用

repository の `CLAUDE.md` と、そこから参照される規約を先に読む。Issue 本文の冒頭 attribution は `Claude Code (AI) が起票しました。` で、エージェント側が付ける。

### 1. dispatch する

dispatch 前に `git remote get-url origin` を読み取り、remote が GitHub の `OWNER/REPO` として一意に検証できる場合だけそれを `target_repository` として確定する。依頼対象が origin と異なる、または origin が確認できない場合は dispatch しない。

`Agent`（`Task`）で `subagent_type: gh-create-issue` を起動する。dispatch prompt には次だけを渡す（手順の細部は書かない）。

- `request`: ユーザーの依頼原文と、会話で確定済みの目的・事実・関連 Issue。
- `target_repository`: dispatch 前に active checkout の `git remote get-url origin` から確定した `OWNER/REPO`。この role の書込み先は origin と同一の repository に限る。依頼対象がこれと異なる場合は dispatch せず、対象 checkout を切り替えてから再依頼してもらう。
- `mode`: ユーザーが「起票して」など GitHub への書き込みを明示していれば `create`、そうでなければ `draft`。
- `handoff_path`: `tmp/_handoff/gh-create-issue--<key>.md`。`<key>` は `date -u +%Y%m%dT%H%M%S%NZ` の値。**dispatch のたびに新しく採番し、同じパスを再利用しない**。
- `decisions`（再 dispatch のみ）: この起票の確定済み判断を、Project 選択や Deferred の理由・日付など論点ごとに、オーナー回答の原文と対象（repository、承認した提案・値と前提）が分かる参照とともに渡す。新しい回答を加え、対象が同じ確定済み判断は直前の `QUESTIONS` の有無にかかわらず全て引き継ぐ。対象・値・前提が変わった判断は現行案に適用せず、必要なものだけ再確認する。
- `prior_handoff`（再 dispatch のみ）: 直前の `HANDOFF:` のパス。
- `ac_review`（点検記録を再利用できる場合）: 主文脈が確認した点検記録。対象リポジトリ・点検済み draft の参照・入力版・点検担当・結果・指摘の処置と必要なオーナー判断を含め、`prior_handoff` を併せて渡す。直前の handoff が変わっても、記録中の点検済み draft 参照を差し替えない。

### 2. 戻りを取り次ぐ

成果物（draft 本文・予定値 preview・完了報告）はSubagentStopフックが表示し、同じhandoffの隣に `<handoff-path>.receipt.json`（`status: displayed` または `fallback_required`）を書き残す。**Task完了後、主文脈は必ずreceiptをReadする**。`displayed` なら本文を再掲しない。receiptが無い／読めない／`fallback_required` ならhandoffをReadし、全文をそのまま提示してから次へ進む。SubagentStopの`additionalContext`は通知の補助にだけ使い、receipt確認の代わりにしない。hook出力が9000 serialized charactersを超える場合は一部表示せずfallback receiptを書く。最終応答の `STATUS` で分岐する。

- `NEEDS_OWNER_INPUT`: 最終応答の `QUESTIONS:` だけを `AskUserQuestion` に変換して尋ねる（詳細は表示済みの「オーナー確認事項」にある）。回答の原文を確定済みの `decisions` に加え、`prior_handoff` を付けて**新しい key で再 dispatch** する。既に独立点検済みなら、新しい回答を反映した案を共通契約で照合し、点検対象版と処置が有効な場合は同じ `ac_review` も引き継ぐ。対象版や関連決定が変わった場合は再点検する。
- `NEEDS_AC_REVIEW`: GitHub 未変更。主文脈が `HANDOFF` の内容を読み、下記の独立点検を行う。点検対象版と処置が確認できてから、その同じ draft を `prior_handoff`、確認済みの記録を `ac_review` に指定し、確定済みの `decisions` と `mode: create` を新しい key で渡して再 dispatch する。既に得た起票指示に沿う場合は作成許可を尋ね直さない。
- `DRAFT_READY`: 表示した draft を下記の独立点検に渡し、結果と処置を draft に紐づけて伝える。作成はユーザーが明示依頼したとき `mode: create` で再 dispatch する。確定済みの `decisions` と `prior_handoff` を渡し、点検記録の再利用は共通契約の照合を行う。
- `CREATED`: 主文脈は Issue の本文を読み戻して点検済み draft と照合し、共通契約どおり記録を Issue に紐づける。`ISSUE:` の URL を呼び出し元の次工程へ渡す。部分成功なら `SUMMARY` のとおり扱い、記録を紐づけられない場合も知らせる。
- `STOPPED`: 実行環境の問題。共通本文 §1 の fail-close どおり write せず、`SUMMARY` をオーナーへ報告して判断を仰ぐ。
- receipt が `displayed` でもオーナーが表示を確認できないと述べた場合は、handoff を Read して本文をそのまま提示する（要約で代替しない）。

`HANDOFF:` 行が無い、または形式が契約と異なる応答は、サブエージェントの不具合として `SUMMARY` 相当をオーナーへ報告し、推測で GitHub を変更しない。

### 3. AC の独立点検を依頼する

主文脈は [AC の目的適合性点検](../../../.ai/guidance/issue-ac-review.md) を読み、起票者／AC 変更案の作成者と別の `Agent`（`Task`）を `subagent_type: Explore` で起動する。共通契約へのパス、固定した入力と参照、点検結果の返却を渡す。点検担当は資料を読み、結果・指摘・提案を返す。この起動方法は既存 Issue の AC 文言変更時にも使う。

起票案の修正が必要な場合は、主文脈が指摘を `request` に添え、`prior_handoff` と確定済みの `decisions` を渡して `mode: draft` で新しい handoff の作成を依頼する。修正版を表示し、独立点検と処置を行ってから、その新しい draft と記録、対象が一致する `decisions` を `mode: create` に渡す。既存 Issue の変更案も、案の作成者に指摘を返し、修正版を改めて点検する。オーナー判断が未決、入力不一致、判定不能の場合は GitHub への書込前に共通契約の停止・処置に従う。

### 4. その他

- owner の確認・承認が必要な場面は上記の `QUESTIONS` → `AskUserQuestion` の往復で行う。確認できない場合は共通本文どおり write 前に fail-close する。
- Claude Code on the web で GitHub Projects 系の MCP tool と `gh` CLI を利用できない場合は、エージェントが `STOPPED` を返し、共通本文 §5 の「Project へ書き込めない実行環境での代替」はオーナーが改めて明示指示した場合だけ適用する。
