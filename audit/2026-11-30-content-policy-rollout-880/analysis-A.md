# STEP 1 違反分析 A（tests/ 以外）— Issue #880

- 作成日: 2026-11-30（JST）／実施: Claude Code (AI) のサブエージェント（general-purpose）。主文脈が本ファイルへ転記。
- 走査対象: PR #881 HEAD `ee7bd2419a55c4fe85bdeee4e7012338653d22aa`、base `main` `4866a525`
- ポリシー: `content_policy_lint/policy.json`（git blob `1942e221…`、sha256 `a57e068803bdc7fb033a2cec21c5fdcd5e3973f0714b773657b6b68baad519b0`）
- 実行コマンド: `python3 -m content_policy_lint check --format json`（exit 1・stderr 空）。対象 3,689 ファイル（`git ls-files` と一致）
- 限界: 全件の意味判定は未実施。代表ファイルを読んだ範囲。コメントと実行時メッセージの区別は概算。レビュー原本との突合は担当外。
- 注: 元のサブエージェント報告は要点版。件数の分類は位置・形式からの近似。

## 実測サマリ（tests/ 以外）
- マッチ 3,239 件・492 ファイル
- ルール別: issue_reference 2,765 / finding_reference 288 / issue_url 127 / pr_url 48 / history 10 / incident 1 / decision 0
- 許可パス内の違反: 0 件

## 資産群ごとの件数と分類（マッチ件数）
| 群 | 件数 | 主な分類 |
|---|---|---|
| 道具の py/json コード | 455 | (b)。うち 11 が (e)、2 が (d) |
| docs/methods | 396 | 記録 192 と現行契約 204 が同一ディレクトリに混在 |
| `<tool>/verify/**` | 311 | (a) 候補 |
| corpus の FND/DD/Q | 309 | (a) 候補 |
| docs/tools | 241 | (d) が主 |
| 道具の README | 233 | (b) |
| doc-system-v2/00-dashboard.md | 221 | (d) |
| doc-system-v2 のその他 | 151 | (b)(d) |
| doc-system-v1-archive | 146 | (a)。うち 61 は (e)（16進色） |
| hooks コード | 132 | (b) |
| hooks README | 113 | (b) |
| archive/ | 99 | (a) 候補 |
| skills/agents と PF wrapper | 80 | (b) |
| .github・.gitignore | 79 | (b)。1 件は (c) |
| corpus のその他ノード | 78 | (b)。author 経由でしか編集不可 |
| 規範（CLAUDE.md・AGENTS.md・.claude/rules・.ai/guidance） | 73 | (b) |
| .claude/.codex/.ai のその他 | 55 | (b) |
| docs のその他 | 53 | (d)(b) |
| docs/archive | 14 | (a) 候補 |

## (e) 検査器不具合候補
- `#[0-9]+` は語境界も文脈も見ない。16進色（`#6c8ebf`→`#6`、`#000` 等）が 73 件: v1-archive `00-dfd.md` 61、`dsv2/viewer.py` 6、`weekly_report/report_markup.py` 5、`docs/schema/examples/code.team-frontend.md` 1。HTML実体 `&#124;`・`&#187;` が 4 件。
- 判定は文脈ヒューリスティックで見落としの可能性あり。逆方向の誤判定は、引用符内の実際の Issue 参照 3 件を除外して確認したのみ。
- 修正は検査器側の語境界修正が筋。判定の緩和にあたるためオーナー承認が要る（未承認の提案）。

## (c) 等価変更で済む／識別子として必要
- ノード slug に `#N` を含むもの（`pr-#21-…`）25 件（改名で ID が壊れる）
- 外部参照 `pypa/pipenv#598`（`.gitignore:91`）1 件
- CLI 書式例 `owner/repo#123`、`--issue-ref "#530"` 2 件
- 見出しアンカー「コード構築原則（Issue #539）」は `.ai/guidance/common.md`・`AGENTS.md`・`.ai/agents/*` が共有。見出し変更は同期変更が必要（件数未集計）。

## 内部連番と Issue 参照の区別不能（(d)）
- `docs/dashboard.md` 35 件、`review_system/io/cli.py` の `# #12 T4` 等 11 件。文脈でしか判別できない。

## 移設先と同期
- 規範の経緯 → `.ai/rationale/`。同期先は `governance-directives.md` の sha と `test_governance_sync.py`、`AGENTS.md`（`common.md` の写し）。既存 rationale との重複正本に注意。
- hooks コード: `.ai/rationale/agent-command-gate-comments.md`（61KB）が前例。`.claude`/`.codex` の `agent-command-gate.sh` に同一違反行 15 種があり同期必須。エラー文言内の番号を変えるならテスト期待値も変更。
- agent/skill: `.ai` 正本と `.claude`/`.codex`/`.agents`/`.github` の wrapper を `asset_parity` で同期。`issue-pipeline` SKILL は `.claude` に 7 件、`.ai` に 17 件で内容が別。
- 道具の README/コード: ADR 候補。ADR ディレクトリがあるのは `issue_envelope/adr` の 1 部品のみ。違反のある部品は 25 以上（ディレクトリ数の概数）→ 受け皿不足（U4）。
- corpus のその他ノード 78 件: author→validator→reconciliation 経由のみ。

## U3 への所見（すべて未承認の提案）
- 許可候補: `archive/**`（99）、`docs/archive/**`（14）、`doc-system-v1-archive/**`（146、うち 61 は検査器修正で消える）、`doc-system-v2/nodes/04-verification/{fnd,dd,q,pend}/**`（309）。`verify/` ノード 14 件は別扱い。
- 条件付き: `*/verify/{reports,logs}/**`（概算 233 前後）。`verify/designs/` は検証計画で記録責務が弱く除外推奨（42+16+2 件）。
- (d)（オーナー判断）: `00-dashboard.md`（221）、`docs/dashboard.md`（35）、`RECOMMENDED_PROCESSING_ORDER.md`（99）、`docs/tools/architecture-discovery/**`（225）。許可か `audit/` 移設かを判断。
- 許可しない: `docs/methods/**` のディレクトリ単位許可（現行契約 204 件まで通る）。記録 4 ファイル（192 件）だけを `audit/` へ `git mv` する案。規範・skill・agent・hooks・コード・README・workflows は許可しない。
- 規模推定（推定）: 許可候補を全承認すると A 範囲の残りは約 2,380 件前後（重複除去は概算。STEP 2 再走査で確定）。

## 想定外・矛盾
1. 計画 §5 は `verify/reports・logs` を候補とするが `verify/designs/` は性格が違う。
2. FND/DD/Q の許可有無で是正工数が桁違いに変わる。
3. `.claude/rules/03-operational.md` の「違反事例」は PR8 区分1 の保全対象。移設時に情報を落とせない。
4. 規範本文が現行契約の見出しに Issue 番号を使っている。
