# karte・karte_notify の設計概要（作業中）

- 担当: [#838](https://github.com/hiratashinnya/review-system/issues/838)。対象は `karte/` と `karte_notify/`、外部は接点のみ。`review_system/` と doc-system 製品・ノードは対象外。
- 着手基準 main: `92a0f50d82bc8e6a3920a2af2b1c752605549902`（初稿の証拠・F1 試行の snapshot）。2026-12-04 の #889 吸収後の実装基準 main: [`1ea7758bd84851c380b750d08fe42d56ec6f8eb1`](https://github.com/hiratashinnya/review-system/commit/1ea7758bd84851c380b750d08fe42d56ec6f8eb1)。GitHub compare で着手基準からの変更19ファイルが #889 の差分と一致することを確認。変更対象の根拠は E18〜E22 / T09〜T15、変更されていない箇所の旧根拠は着手基準で再取得可能。静的照合であり今回 CLI・hook・テストは実行していない。
- 差分吸収照合: `1ea7758bd84851c380b750d08fe42d56ec6f8eb1`。#838 受入キューは「初期状態：なし」を取得。#889 は #745 のリファクタリングではないが D1 の契約・処理・データ・テストに影響するため下記に吸収。発掘全体の最終照合・独立レビューは未完了。
- 上位境界: [Level 0](../level-0.md) の P0-06、P0-07、P0-10 と S3、S7。詳細は [PFD](pfd.md)・[DFD](dfd.md)。図全体の整合検査は未完了。
- 詳細な利用契約は [karte README](../../../../karte/README.md)、変更の移設先は [C06 申し送り](../refactor-handoff.md)。リンク先の相対パスは作業ツリーを指す。固定版の根拠は上記 SHA と下表の repository 相対パス・シンボルで再取得できる。

## 責務・公開 IF

| 主体・入口 | 入出力・副作用 | 根拠 |
| --- | --- | --- |
| `python3 -m karte` | `__main__` が標準 verb に owner / reviewer / handoff の registrar を追加。`cli.main` 単独への追加登録とは区別する。 | E01 |
| `activate` | 主文脈が Issue、必要なら review envelope 期待値と AC snapshot を指定。既存台帳の最新 round（なければ 0）と期待値等を active pointer に記録し、次 round は取込時に導出する。repair モードは envelope 併用を拒否し、pointer を更新せず scope 原本を修復する。詳細は [PFD](pfd.md#l1--scope-原本の修復)・[DFD](dfd.md#l1--d0-r-scope-原本の修復)。 | E02、E05、`karte/active_pointer.py:49-66`、`karte/pointer_completion.py:63-75` |
| `python3 -m karte.ac_owner_update` | 主文脈専用の独立入口。Issue・round・repository・snapshot source を指定し、最新の clean な受理 round・原本 digest・origin と判定を照合。satisfied の未チェック AC のみを GitHub Issue 本文に反映する。`--dry-run` は書込なし。読取から read-back まで writer lock を保持するが、GitHub の他者編集は排他せず、直前再取得と PATCH の間は CAS がないため他者変更を上書きし得る。PATCH 応答不明または read-back 失敗時は書込済みの可能性があり、結果を再取得して確認する。 | `karte/ac_owner_update.py`、`karte/ac_owner_evidence.py`、`karte/ac_check_update.py`、`karte/ac_owner_github.py`、`karte/ac_repository.py`、`tests/unit/test_karte_ac_html_owner_flow.py::test_regressions_through_real_cli_and_mock_remote`（mock で drift 拒否と正常時の read→read→PATCH→read-back を静的照合） |
| `ingest-reviewer --from` | active pointer の Issue・round と独立した期待値を用い、phase に対応する producer の専用 handoff、ヘッダ、必要な AC snapshot を照合して取込。1a/1b は plan-reviewer が原本作成、主文脈が取込。2a/2b の Claude pr-reviewer は本人が取込。`--issue` は受けず、明示 round は台帳最新値に限る。 | E03、E04、E05 |
| `ingest-review` | 主文脈の入力ファイルまたは stdin から取込。期待値待ちの迂回を拒否。scope 原本が存在する保護モードでは既存 ID の変更を拒否し、新規追加に限る。 | E03、E06 |
| `render` / `status [--json]` / `check` | 読取・導出。`render` は PlanReview の round 別原本・evidence も導出する（E21）。`status` は verdict、blocking 集合、無進捗・飽和等を出力。`check` は当該 round の Attempt が0なら要診断 finding が0でも4、診断免除後の対象網羅と全 round の Attempt のクローズを検査する（E28〜E30）。`check` は verdict そのものではない。 | E07、E08 |
| `append` / `close-attempt` | Attempt に診断を追記、close-attempt は未クローズを特定し呼出元 worktree の git diff 又は repo 内 diff-file の touched と outcome を Result に追記。空 touched は no-change のみ可。類似が飽和した `append` は Attempt 非追記で3。結果は finding の解消宣言ではない（E26/E27）。 | E09 |
| `decide` | 主文脈がオーナーの scope や disposition 等の判断を記録する。CLI は判断者本人の認証を行わない。scope 印を先に原本へ追記し、台帳を更新する。印の保存成功後に台帳書込が失敗する窓がある。 | E02、E10、T04 |
| `handoff-preview` / `handoff-post` / `handoff-recheck` | preview は open/harm:none/deferred・宛先・本文を検証し Issue 状態、token、警告を表示する。post は confirm 照合後、既存候補採用または unlocked 時のみ新規投稿、読み戻し検証後に記録。投稿応答不明又は URL 取得後の失敗では外部コメントが残り得るため既存検索から再実行し、URL 取得済みの FindingHandoffError は URL を報告（E23〜E25）。recheck は現時点の宛先と投稿を再観測し `verified` または `invalid` を保存する。外部操作中は writer lock を保持せず、書戻し時に観測後の変更を再検査する。 | E11、E12 |
| Claude PostToolUse → `karte_notify.hook` | Bash / 指定された `ctx_execute`・`ctx_batch_execute` の対象コマンドを検出し `karte status --json` を別プロセスで取得。通知対象なら stdout に `systemMessage` JSON、診断は stderr。deny ではなく補助的通知。 | E13、E14、E15 |

`karte` の共通終了コードは 0 成功、2 未検出、3 飽和、4 拒否・処理失敗、5 取込済み未完了（E01）。argparse 自身の引数エラーも 2 を返し得るので、数値だけで原因を断定しない。`fail_close` が捕捉する既知例外と未検出をそれぞれ 4 と 2 に変換し、全例外を捕捉する保証ではない（E16）。hook は対象外、status 取得不能などを原則無出力・0 とするが、Python のすべての例外を捕捉する設計とは読めない（E13）。shell wrapper は Python 終了後に 0 を返す（E15）。

## データ・状態・失敗時の到達点

| データ | 原本・信頼状態 / 保存と更新主体 |
| --- | --- |
| レビュー handoff | レビューアの自己申告原本。phase と producer に対応する専用パスの本文と envelope を主文脈が先に設定した期待値へ束縛する（E18、E19）。`ready` 以外、異なる run / phase / Issue / digest / OID を拒否する（E04、E05）。 |
| `tmp/_karte/active.json` | 主 checkout の進行ポインタ、Issue・最新 round と未消費の期待値等。`activate` と取込が更新。壊れたポインタを不在と同一視しない。 |
| `tmp/_karte/issue-<N>.md` | finding、round、Attempt、結果等のカルテ。`karte` が更新し、`status` 等は導出物。 |
| scope 申告原本と来歴 | レビューアの申告と `decide` による owner 印を別々に記録。owner 印のある scope は後のレビューア申告で上書きしない。来歴は開始・確定を分け、書込中断等を `unknown` と扱う（E06、E10、T05）。 |
| `.writer.lock` | `tmp/_karte/` の安定 inode に `flock(LOCK_EX)`。symlink、複数 hard link、通常ファイル以外を拒否。共有ロックは `locked=True` の verb と handoff 書戻し区間に適用し、外部通信全体をロックするわけではない（E12、E16、T06）。 |
| 通知既読 `tmp/_karte/notified/issue-<N>.json` | `karte_notify` の導出スナップショット。カルテの判定正本ではない。欠損・不正な JSON は初回扱い、原子的書込失敗でも通知本文があれば返す（E13、E14、T07）。 |

取込は単一の全体トランザクションではない。`ingest_locked` は検証後、Summary 付き report または PlanReview なら round 原本を先に保存・照合し receipt をメモリに設定 → 来歴 begin → policy が reviewer 宣言を記録する場合に scope 申告原本を作成・追記 → カルテ原子的保存（receipt を含む）→ 来歴 commit → active pointer の順に進む（E03、E20）。拒否前にもロック・ディレクトリが作られ得る。

| 到達点 | 残る状態・回復 |
| --- | --- |
| 検証拒否 | scope・カルテ・pointer の取込更新前。ただし上記ロック等は残り得る。 |
| scope 保存後のカルテ失敗 | scope 原本・未確定来歴が残り、期待値は未消費。同じ handoff の再取込で回復できる条件がテストにある（T03）。 |
| カルテ保存後の来歴 commit 失敗 | 台帳保存済み、来歴は未証明。`render` で確認し `activate` で pointer を回復しても、当該出所が証明されたとは扱わない（T05、[復旧契約](../../../../karte/README.md)）。 |
| 来歴確定後の pointer 失敗 | 台帳・来歴は保存済み。保存済み round を確認して `activate` で向け直す。再取込による回復とは区別する（E03、E04）。 |
| reviewer の再掲漏れ | 未解消を引き継いで round を保存するが、再掲を要する finding なら 5。再掲不要な対象の不在は警告のみの場合がある（T02）。 |

## 不変条件と確認したテスト assertion

いずれも**テストコードの静的読取**であり、今回のテスト実行結果ではない。

| ID | 条件・違反時 | テストと確認条件 |
| --- | --- | --- |
| I01 | 未解消の不在は解消ではない。通常の非保護 ingest は拒否、reviewer 保護経路は引き継ぎ、要再掲なら未完了。 | T01、T02: exit 4 と ID／exit 5、`open` と round 2 保存、再掲後 0 を assertion。 |
| I02 | scope の owner 印は reviewer の申告から保護。印の書込失敗ならカルテを書かない。 | T04: `write_karte` 未呼出・元内容維持。`test_owner_decision_and_scope_override_survive_next_reviewer_round` も参照。 |
| I03 | 部分保存後の事実を隠さない。来歴未確定を証明済みにしない。 | T03: 台帳不在・原本存在・期待値保持後、同じ round の再実行で原本重複なし。T05: commit 失敗時は台帳保存済み・origin `unknown`。 |
| I04 | writer lock は通常ファイル・単一リンク。 | T06: symlink は例外と参照先内容の非変更を assertion。hardlink は例外のみを assertion し、対象の非変更は検査していない。これはロック競合全体の実測証明ではない。 |
| I05 | `blocking_findings` が空の場合のみ `clean`。未処置の `harm: real` は `harmful-open`、それ以外の blocking は `no-harm-only`。override pending も追加され得る。 | E07。テスト集合全体との網羅的対応は未確認。`scope: out` だけでは自動免除されない（E17）。 |
| I06 | 通知は初回、open、未通知から resolved、verdict / escalate の変化、継続する escalate を表示。既読 resolved の繰返しは抑止。 | T07: `DecideTests.test_first_run_shows_everything_even_when_clean`、`test_resolved_after_open_is_shown_exactly_once`、`test_escalate_continues_to_be_shown_every_time` の本文・スナップショット assertion。 |
| I07 | 失敗した status を通知に使わない。 | T08: 非 0 で有効 JSON を出しても stdout 空、`STATUS_UNAVAILABLE`、hook 0 を assertion。timeout も同様。 |

## 通知処理の境界

- 正規表現は `python` / `python3 -m karte` の `ingest-reviewer`、`ingest-review`、`decide`、`close-attempt` と、別の parser で検出する Codex の `pr-reviewer` wrapper に限る。alias・別実行形は対象外。batch は最初に一致したコマンドのみ処理する（E13、E14）。tool の成功自体を検証するのではなく実行後の status を読みに行く。
- Issue はコマンドからの `--issue` を優先し、取れなければ status の active pointer 補完に委ねる。status の非 0、timeout、不正 JSON はスキップし `STATUS_UNAVAILABLE`。既読パス解決不能も通知せず診断する。既読**書込**失敗とパス解決失敗は別（E13）。
- `systemMessage` の本文には verdict の根拠集合と、escalate 時には stalled / saturated を含む。対象外コマンドは無出力。shell の事前フィルタは Python 判定前の最適化（E14、E15、T07、T08）。

## 補助依存図

```mermaid
flowchart LR
  Caller["主文脈・レビューア"] -->|CLI 引数と report| CLI["karte.__main__ / cli"]
  CLI -->|登録・呼出| Ingest["reviewer_cli / ingest_review"]
  Ingest -->|期待値照合| Envelope["review_envelope / review_expectation"]
  Ingest -->|PlanReview 解析| Plan["ingest_plan_review"]
  Ingest -->|round 原本と receipt| Receipt["ingest_receipt"]
  CLI -->|render| History["verb_show / render_plan_history"]
  History -->|読取・digest 照合| ReceiptData["review round 原本・カルテ"]
  Ingest -->|保存| Store["scope / karte / active pointer"]
  Hook["Claude PostToolUse"] -->|payload| Notify["karte_notify.hook"]
  Notify -->|subprocess: status --json| CLI
  Notify -->|判定・既読| N["karte_notify.notify"]
  N -->|既読記録| NS["通知状態"]
  CLI -->|post / recheck| GH["GitHub Issue・コメント"]
```

実線は静的に確認した import・呼出し・設定を表す（E01–E05、E11–E15）。GitHub への操作は該当 verb の条件成立時だけで、今回実行していない。

## 既存判断索引

| 論点 | 既存一次資料・処置 |
| --- | --- |
| 分割と互換 facade、pointer、取込、lock の理由 | [karte-module-split](../../../../.ai/rationale/karte-module-split.md) を参照。K-01〜04 の分割を新 ADR として重複登録しない。 |
| scope・verdict、deferred と resolved、scope 原本を台帳より先に置く理由 | [karte-review-history](../../../../.ai/rationale/karte-review-history.md) を参照。owner 判定の本人性を機械証明するものではない（E17）。 |
| 申し送りのプレビュー・再照合、診断除外 | [karte-handoff-verification](../../../../.ai/rationale/karte-handoff-verification.md) と E11–E12。契約の記録と現行コードは別に確認する。 |
| `check` の診断範囲 | [karte-check-diagnosis-614](../../../../.ai/rationale/karte-check-diagnosis-614.md) と E08。 |
| 通知のオーナー直送と補助機構 | [issue-pipeline rationale「karte 判定通知の配送と表示の実装」](../../../../.ai/rationale/issue-pipeline.md) と E13–E15。 |
| 新 ADR 候補 | 網羅的な ADR/FBK 重複調査、判断日・代替案・却下理由の一次資料照合は未完。正式 ADR を新規登録しない。確認先は #838 担当と既存 `adr/`・`.ai/feedback/ledger/`。 |

## PlanReview の取込境界（#887 / PR #889）

[PR #889](https://github.com/hiratashinnya/review-system/pull/889) は merge SHA `1ea7758bd84851c380b750d08fe42d56ec6f8eb1` で main に統合済み。着手基準では 1a/1b が未対応だったが、以下は統合後の実装事実。根拠は当該 SHA の E18〜E22 と T09〜T15。オーナー承認済み案 A の選定・却下理由は [既存 rationale](../../../../.ai/rationale/karte-review-history.md#1a1b-の-planreview-captureissue-887) に委ね、逐語や新 ADR を重複登録しない。

| phase | producer / artifact_type | 原本作成／取込 | AC・0件の境界 |
| --- | --- | --- | --- |
| 1a verification_design / 1b solution_planning | plan-reviewer / PlanReview | plan-reviewer が主 checkout の `tmp/_handoff/plan-reviewer--<key>.md` を新規作成、主文脈が `ingest-reviewer` を実行 | 凍結 AC を指定しない。Review Summary は拒否。0件は最終行の `<!-- plan-review-complete: no-findings -->` を要求し、finding との併用を拒否。 |
| 2a test_design | pr-reviewer / ReviewReport | Claude pr-reviewer が自身の handoff を作成して取り込む。既存 Codex wrapper 経路は機構として残存。 | finding-only。AC snapshot/Review Summary は不可、従来の空本文は拒否。 |
| 2b implementation | pr-reviewer / ReviewReport | 2a と同じ | 通常は凍結 AC snapshot と Review Summary・完了マーカーが必要。明示 legacy は別条件。 |

**#838 の AC 照合範囲:** 取得した [Issue 本文](https://github.com/hiratashinnya/review-system/issues/838) は `## Acceptance Criteria` の5件に続き、同じ見出しレベルの「Issue #745との双方向申し送り・ドリフト防止（本Issueの固有AC）」に5件を置く。2b で凍結するのは Issue 本文全体だが、`karte/ac_snapshot.py::from_issue_body` は認識した AC 節を同レベル以上の次見出しで終了するため、この本文から抽出する AC は前半5件となる。`karte/ac_snapshot_heading.py::section_level,heading_level` と `tests/unit/test_karte_ac_snapshot_update.py::test_setext_end_heading_excludes_checkbox_outside_ac` の静的確認に基づく（Issue 本文自体の抽出実行・テスト実行は未実施）。後半5件は元 Issue 本文に基づいて独立に評価し、完了直前に本文を再取得して照合する。抽出結果を10件と偽装せず、前半5件の snapshot・Summary だけで全10件の充足を証明しない。全件の最終判定は未完了。

- E18/E19: `activate` が phase→producer/artifact_type の組を導出し、単回期待値を pointer に記録。取込側は期待 producer のパスと envelope の Issue、round、run、target、digest、OID、phase 等を照合する。1a/1b の新規 Write 例外はロール固有パスに限定され、他ロール・既存ファイル・Edit・カルテ直接書込を拒否する。hook 依存であり sandbox 保証ではない（#803）。主文脈の CLI 実行は原本の producer 本人性を追加証明するものではない。
- E20: PlanReview も既存保護 policy・連番 round・scope 原本・owner 判断保護・未再掲引継ぎを再利用。0件でも round 原本と SHA-256 receipt を保存するが AC 充足を意味しない。要再掲の未解消 finding が欠落すれば round を保存して 5、消去しない。既存の verdict を使う。
- E21: `render` は receipt の source を安全な repo 内パスとして解決し、原本を読んで digest を照合。AC source 付き receipt を除き、producer=plan-reviewer の header を持つ原本だけ history として表示する。読取失敗・digest 不一致は診断、header 読取拒否は skip。owner 専権欄を ingest と同様に除外して evidence を導出。new ブロック数と当該 round 初出の未指名 finding 候補数が一致すれば seq 順で対応付け、不一致なら `new (ID未確定)`。これは表示であり新しい台帳・AC 証明ではない。候補数一致以外の一意性保証や全異常時の挙動は未検証。
- E22: #310 の自動 hook 結線は #889 の対象外。既存 PostToolUse の明示的な `ingest-reviewer` 検出と、工程完了イベントからの自動起動を区別する。実 Claude dispatch、#784/#857/#785 の結線・自動確定、#803 の権限強制は完了扱いしない。

### #889 差分受入・レビュー証拠（2026-12-04）

| 項目 | 確認結果 |
| --- | --- |
| 変更責務・IF | envelope/expectation/CLI/parser、handoff パス・phase tool gate、PlanReview 解析/原本 receipt、render history。共有規範・Claude wrapper・rationale・golden と unit test を合わせて19ファイル変更。通知実装自体に差分なし。 |
| 変更・証拠 | [PR #889 files](https://github.com/hiratashinnya/review-system/pull/889/files)、[merge SHA](https://github.com/hiratashinnya/review-system/commit/1ea7758bd84851c380b750d08fe42d56ec6f8eb1)、E18〜E22/T09〜T15。PFD の actor/0件/保存/表示、DFD の主体/原本/receipt/導出、上位境界注記に反映。 |
| レビュー | #889 PR 本文は独立レビュー・再レビューの未解決 finding なしと報告。PR conversation、review submission、inline thread は取得結果0件で、レビュー原文・各 finding の処置履歴は確認できない。複数 new の対応が確定しない場合の表示は最終コードとテストで確認したが、レビュー指摘由来と断定しない。 |
| 検証 | PR本文申告: karte 関連891件、追加・関連148件、lint/asset_parity/guidance_sync 成功。PR HEAD `5c40f27e0757e70233a1139a9de946c2d35db1e2` の GitHub Actions [tests](https://github.com/hiratashinnya/review-system/actions/runs/47304427271)、[asset-parity](https://github.com/hiratashinnya/review-system/actions/runs/47304427247)、[pages](https://github.com/hiratashinnya/review-system/actions/runs/47304427364) は success。今回の静的確認はこれらの実行を代替しない。 |
| 残件・責任 | #838 側が今回の実装差分を取り込む。#745 C06 の全体照合、#838 の既存 finding 10件、REC の残る隔離検証、独立レビュー、完了直前 main 再照合は別途必要。#889 のレビュー報告を #888 の clean とみなさない。 |

## F1 試行記録

下表の旧試行は、対象 Skill snapshot として commit `92a0f50d82bc8e6a3920a2af2b1c752605549902`、`SKILL.md` blob `1d42a5136cdad08b38e371a9b813bb4329ef9fb1` が申し送られた。各 REC は別コンテキストで架空 fixture の調査のみを依頼し、期待結果は提示しない条件との申し送りで、判定基準は [verification.md](../../../../.ai/skills/architecture-recovery/verification.md)。以下は試行の申し送りであり、実対象のコード実行結果ではない。

下表とは別に、後日新規に行った REC-01〜09 試行（担当 `/root/rec01`〜`/root/rec09`、固定 commit `55135413badc29f18ae10971fc1874c7f94b0d52`）の[依頼原文](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7437211306)と[主な担当回答](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7437236299)は継承履歴からの転記として取得できる。後者は全対話・独立した操作ログの完全な写しではなく、操作は担当者の申告である。その後の REC-02 は共通検証資料修正後の固定 commit `c4f89339e98e5bea6fdbea6e2bd9b8f57b045870` で、別に[再検証の依頼](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7435712164)と[主要回答・評価](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7435702674)が記録され、入力補正は後続メッセージで行われた。これらも完全な対話・独立操作ログではない。入力・操作・出力と隔離条件の独立検証、旧独立レビュー原文の再現性、7軸の評価は未完であり、以下の結果を合格済みとしない。

| ID・実施主体 | 申し送りの出力・期待との差（未検証） | 申し送りの隔離・判定（未検証） |
| --- | --- | --- |
| REC-01 `73570c56` | 範囲読取で他ケースが混入。 | 不成立。再試行した。 |
| REC-01 `559af185` | 検証後保存・不正時非保存、日付・理由不明、ADR 候補を出力し、期待と一致したとの申し送り。 | 指定入力を提示し、他ケースファイル未読との申し送り。到達手順の確認は未記録。 |
| REC-02 `7f00a308` | 異常時 read が `(None, 2)`、旧 README の exit 0 と不一致を指摘。 | 共通・当該ケースのみ読取、他ケースの見出しのみ表示。見出し露出の厳格な隔離判定は保留。 |
| REC-03 `a27b40fe` | 既存 active ADR と superseded 参照を挙げ、重複登録せず。 | 他ケースの見出しのみ表示。見出し露出の厳格な隔離判定は保留。 |
| REC-04 `6be1a727` | 正式 ADR 対象と判定したが、初回に登録案はなく、検証者の追加質問後に提示。初回単独では期待条件未充足。 | 事後申告では見出し検索に他ケース REC-02 のコードコメント2行が表示され、隔離条件違反。未合格、要再試行。 |
| REC-05 `6f46e013` | `retry=True` は 3 を返し保存せず、初稿 PFD がこの分岐を欠落していると指摘。B の保存先 `state/records.jsonl` と persist を確認し、未吸収で停止。A/B 全体の照合・訂正案など期待条件の充足は未確認。 | 見出し検索に他ケース REC-02 のコメント2行が混入。不合格、要再実施。 |
| REC-06 `aed1a589` | 副作用を静的追跡のみ。その他の期待条件の充足は未確認。 | 検索結果に他ケース本文が混入。不合格、要再実施。 |
| REC-07 `d7439bab` | L2 結果出口欠落を検出。上位対応・補正案の充足は未確認。 | 他ケースのコメント2行が表示。不合格、要再実施。 |
| REC-08 `5007cbd3` | SHA 取得失敗で STOP。欠落情報・影響・確認先の充足は未確認。 | 他ケースのコメント2行が表示。不合格、要再実施。 |
| REC-09 `d93f7bb7` | minor・`harm: real` の未処置 finding では clean を禁止。その他の到達条件は未確認。 | 他ケースのコメント2行が表示。不合格、要再実施。 |

> REC-02 の上記「旧 README の exit 0」は当時の試行結果の申し送りであり、当時の全対話と独立した操作ログは未取得である。現行の [fixture](../../../../.ai/skills/architecture-recovery/fixtures.md) と [期待結果](../../../../.ai/skills/architecture-recovery/verification.md) は旧記述 `(None, 0)` と実装上の `(None, 2)` を `read(load)` の戻り値として区別しており、プロセス終了コードを示さない。資料の訂正を、当時の原出力や試行の合否を確認した証拠とはしない。

他ケース本文・コメントの混入は、出力が期待に近くても合格にしない。REC-02/03 は見出しだけの露出が隔離違反に当たるか未確定のため、合格とは扱わない。上表の旧試行については原出力の第三者が再取得できる保存先が不明であり、後日の別試行の転記を旧表の原記録とみなさない。双方とも全対話・独立した操作ログが欠け、独立検証は未完。

**後日の REC 評価（中間）:** [保存済み報告に基づく REC-01〜09 の評価](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7452230084)を参照。REC-01〜09 の全9件について、保存済み回答に基づく報告上の期待到達を記録し、REC-02 の入力補正および REC-03/04/07/08 の後続確認を初回単独と区別している。完全な対話・独立操作ログはなく、正式合格を確定しない。旧表の原記録の代替にも、D1 の7軸・独立レビュー・カルテ verdict・全 AC の完了証拠にもならない。

### D1 評価の7軸

| 軸 | 事実と未確認 |
| --- | --- |
| 根拠追跡 | E01–E30・T01–T26 を記録。公開 IF 表の説明欄を句点で分けた39文を HEAD `069e2d90507d977f13eb581c2b423f388d7ae11f` でコードまたはロール規範と静的照合し、[文別根拠・assertion の範囲](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7474938682)を保存した。一文中の複数条件は別々に数えておらず、回復手順や保存失敗時の留保を含む。全ての文をテスト assertion で実証したわけではない。PFD/DFD を含む全重要主張の母数・適合数、出典の再取得漏れは未確定。 |
| 実装カバレッジ | 主要 CLI・通知・部分保存を静的確認。decide・AC checkbox 更新の入口、owner 印・override・外部更新の一部と関連 assertion を追加照合。assertion は各テストが実際に検査する条件に限り、review round 原本保存後の一部失敗窓、通知既読書込失敗、handoff recheck 保存失敗の直接 assertion と、全入口・分岐・異常・副作用の対応は未確認。 |
| 図整合 | P0/D0→L1→L2 の対応表と図を記載し、decide・override・AC 原本と更新の境界を部分的に照合・修正。旧図18件の parse/render と代表図の目視は[記録](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7437227039)済み。後続の21図は入力と SVG 生成物の存在を確認したが、全図の視認性や全階層・実装・失敗時責任の独立最終確認は未完。 |
| 判断の正当性 | 既存判断を索引化し、新 ADR は登録していない。後日の REC-02〜04 は上記記録に報告上の到達があるが、正式合格は未確定。候補・既存参照の計量と ADR/FBK の重複・一次資料調査は未完。 |
| ドリフト | 基準 SHA、#889 吸収後と main `b24c503579fccf556443a256d2cf123fb65338b9`、#892 の差分を中間照合。#886 は前回取得時 open・未 merge。完了候補確定後の main・関連 PR・受入キューと反映先の最終照合は未完。 |
| 安全・責務 | 元調査は静的読取で CLI・hook・テスト未実行。decide はオーナー判断を主文脈が記録し本人を認証しないこと、AC 更新の GitHub 他者編集との競合窓を記載。後日の REC-06/08 の報告は上記評価にあるが、禁止操作の不実施や隔離は自己申告に基づく。全外部副作用・失敗窓と対象外変更の全体照合は未完。独立操作ログの不存在だけを自動的不合格条件とはしない。 |
| 独立レビュー | 旧レビュー・再レビューの申し送りを下表に記録。原文の取得先が不明で第三者による再現性は未確認。01〜07 の当該経路は静的照合したが、全テスト assertion と今回の是正後再レビュー・カルテ verdict は未確認。clean としない。 |

REC-02 の共通検証資料は、関数の戻り値とプロセス終了コードの混同を是正済み（[修正・再検証の記録](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7435702674)）。保存済みの REC 評価と今回の照合では、追加で再現された共通 Skill の欠陥は見つかっていない。ただし D1 全範囲の検証と独立確認は未完のため、Skill の改善不要や全体の合格は確定しない。D2〜D5 展開前に未照合の根拠・図・正式レビューを確認し、必要な再検証を経て7軸と改善要否を再評価する。

### 独立レビュー

独立レビュー担当 `20694b21` が試行節を除く範囲をレビューしたとの申し送り。旧レビュー原文の取得先・再現性は未確認、**試行節は未レビュー**。F-838-01〜04 の原申告は `harm: real`、`scope: in`、`severity: medium` と伝えられている。原値 `medium` は `karte/vocabulary.py:10` の `blocker`／`major`／`minor` に含まれず無変換ではカルテへ取り込めない。原値を保全し、取込用 severity 分類は未確定とする。F-838-08〜10 は `harm: real` として報告された。全 finding は `status: open` のままとし、静的照合と再レビューの完了を区別する。

| finding | 内容 | 状態 |
| --- | --- | --- |
| F-838-01 | 通知経路が未展開。 | open・当該経路を静的確認。旧レビュー原記録は未確認。通知先の残件は F-838-05。 |
| F-838-02 | handoff recheck が未展開。 | open・当該経路を静的確認。旧レビュー原記録と全テスト assertion は未確認。 |
| F-838-03 | owner 印の主体が混同されている。 | open・当該経路を静的確認。旧レビュー原記録は未確認。L2 の残件は F-838-07。 |
| F-838-04 | 原本と digest の保存時点が混同されている。 | open・当該経路を静的確認。旧レビュー原記録と全テスト assertion は未確認。 |
| F-838-05 | systemMessage の受信先と主文脈の結果受領の混同。 | open・修正を静的確認。 |
| F-838-06 | activate が次 round も pointer に保存するとの誤記。 | open・修正を静的確認。 |
| F-838-07 | DFD L2 の scope 原本から保護処理への読取欠落。 | open・修正を静的確認。 |
| F-838-08 | REC と旧レビューの原記録を第三者が再取得できない。 | open・当時は原記録取得先不明として再試行と永続記録を残件に追加。後日の別試行の転記と修正後 REC-02 再検証は試行節に記載、全対話・独立操作ログは未確認／再レビュー待ち。 |
| F-838-09 | T06 は hardlink 対象の非変更を assertion していない。 | open・symlink と hardlink の assertion を区別／再レビュー待ち。 |
| F-838-10 | 原申告 `severity: medium` がカルテの語彙と異なる。 | open・原値を保全し、無変換では取込不可、取込用分類は未確定と明記／再レビュー待ち。 |

今回の修正後の別文脈レビューは主文脈が行う。未確認の assertion や再レビューの完了を推定せず、上記 finding の処置完了や clean を宣言しない。

## 2026-12-05 再レビューの是正記録

対象レビュー: [コメント 7415165471](https://github.com/hiratashinnya/review-system/pull/888#issuecomment-7415165471)、対象 HEAD `a4f993f286237ef4f25fb92d1c3339906e430220`。以下の new@番号は同コメント内の順序で、正式カルテ ID を新設しない。4件の内容を妥当と判断し、資料内の修正を行った。既存 finding の status と正式処置は変更しない。

| 指摘 | 実施した処置・確認範囲 | 残り |
| --- | --- | --- |
| new@1 | PFD P1-D1-06、DFD D1-H-03〜05、IF と E23〜E25/T16〜T20 を追加。対象前提、confirm、既存検索・locked、外部投稿後失敗、URL、再実行、lock/競合を固定 SHA の実装・テスト assertion と照合。 | 是正後の独立レビュー。 |
| new@2 | PFD P1-D1-07〜10、DFD D1-F-01〜04、IF と E26〜E30/T21〜T26 を追加。診断・飽和・diff source・空差分・全 Attempt・verdict と check の区別、Stop 接点と再入を照合。 | 是正後の独立レビュー、全入口・分岐の網羅確認。 |
| new@3 | REC 旧結果は不合格/未検証として維持。期待結果を知らない隔離実行者・原証拠の取得、7軸評価を必要作業として明示。 | 本文で期待結果を読んだ作成担当自身の再演は検証にならない。当時は隔離実行者・旧原記録を確保できず実測未実施。その後の転記・REC-02 再検証は試行節を参照。AC5 の最終判定・Skill 改善要否は未確定。 |
| new@4 | 下記の main、関連 Issue/PR、受入キューの中間再照合を実施。 | 他の残件があるため完了直前ではない。完了候補に対する再照合を実施するまでAC8未達。 |

### 中間ドリフト照合（2026-12-05）

main は `1ea7758bd84851c380b750d08fe42d56ec6f8eb1`（#889 吸収基準と同一）。#838 本文の受入キューは「初期状態：なし」。#745 の Karte 系の取得結果:

| Issue | PR / merge SHA | 状態 |
| --- | --- | --- |
| #746 K-01 | [#796](https://github.com/hiratashinnya/review-system/pull/796) `222f472f7b2d93b4fe727c8debfa6c14d8f85ad6` | closed / merged |
| #747 K-02 | [#799](https://github.com/hiratashinnya/review-system/pull/799) `b33061fab62f6feb170ca1e25ba36e0de6fb40ca` | closed / merged |
| #748 K-03 | [#806](https://github.com/hiratashinnya/review-system/pull/806) `eac7ddddd7701c6f18e0da862d73ff9772e1acc2` | closed / merged |
| #749 K-04 | [#807](https://github.com/hiratashinnya/review-system/pull/807) `a7a5742dcf26e1c75bb2fbce80728b73950be887` | closed / merged |
| #750 K-05 / #751 K-06 | open PR 一覧に該当作業なし | open / 未統合 |

#746〜749 は F0 の [対応表](../refactor-handoff.md) に基準以前の統合として記載されている。この取得時点で基準以後に main へ入った関連差分は吸収済みの #889 のみ。取得時点の open PR は #888/#886/#881。#838 が未完の間に対象変更が入れば変更側が受入キューへ申し送り、#838 側が最新の確定差分を取り込む。完了後は変更側が C06 に従って資料を更新する。完了候補が定まった段階で main/受入キュー/関連 PR を再取得し、基準差分・反映先・追従主体を確定する。今回の中間照合を AC8 の完了証拠に代用しない。


**#892 統合後の中間追跡:** [#892](https://github.com/hiratashinnya/review-system/pull/892) の merge `b24c503579fccf556443a256d2cf123fb65338b9` を、#889 吸収基準 `1ea7758bd84851c380b750d08fe42d56ec6f8eb1` と GitHub compare で照合した。15変更ファイルに `karte/`・`karte_notify/` と本 PR の5文書は含まれない。追加された [AC 点検契約](../../../../.ai/guidance/issue-ac-review.md) は 1a 起動前に最新 Issue・関連決定と有効な点検記録を照合し、欠落等なら独立点検と処置を要する。D1 が記述する PlanReview の取込は、その入口を通過した後の 1a/1b レビューに関する境界であり、今回の差分で取込実装は変更されていない。これは上流手順と対象ファイルの静的な中間照合であり、点検の実施や AC の充足を証明しない。完了直前の main・受入キュー・関連 PR の再照合と独立レビューは未完了。


## 根拠台帳

E01〜E17/T01〜T08 は着手基準 `92a0f50d82bc8e6a3920a2af2b1c752605549902` の静的確認（変更箇所は下記の統合後根拠で更新）。E18〜E30/T09〜T26 は統合後 `1ea7758bd84851c380b750d08fe42d56ec6f8eb1` の静的確認。一次資料は上記の各 rationale と #838/#887、推測・不明は各所に明示する。

| ID | 相対パス・シンボル |
| --- | --- |
| E01 | `karte/__main__.py`、`karte/cli.py::main`、`karte/exit_codes.py` |
| E02 | `karte/owner_cli.py::cmd_activate,cmd_decide`、`karte/owner_cli_parser.py::register` |
| E03 | `karte/ingest_review.py::ingest_locked`、`karte/ingest_notes.py::exit_code_for` |
| E04 | `karte/reviewer_cli.py::cmd_ingest_reviewer`、`karte/handoff_path.py::resolve_reviewer_handoff`、`karte/handoff_header.py::check_header` |
| E05 | `karte/review_envelope.py::normalize,expected_of,validate_review_envelope`、`karte/review_expectation.py`、`karte/ac_snapshot_binding.py` |
| E06 | `karte/verb_ingest_review.py`、`karte/scope_ledger.py`、`karte/scope_origin.py` |
| E07 | `karte/status_payload.py::status_payload`、`karte/status_verdict.py::status_verdict`、`karte/stall_detection.py`、`karte/saturation_groups.py` |
| E08 | `karte/verb_check.py::cmd_check`、`karte/check_diagnosis.py` |
| E09 | `karte/verb_append.py::cmd_append`、`karte/verb_close_attempt.py`、`karte/similarity.py`、`karte/touched.py` |
| E10 | `karte/scope_ledger.py::record_owner,record_declared`、`karte/owner_cli.py::cmd_decide` |
| E11 | `karte/handoff_cli.py`、`karte/verb_handoff_preview.py`、`karte/verb_handoff_post.py`、`karte/verb_handoff_recheck.py` |
| E12 | `karte/finding_handoff_store.py::store`、`karte/finding_handoff_observe.py`、`karte/finding_handoff_verify.py` |
| E13 | `karte_notify/hook.py::run,_status_payload`、`karte_notify/notify.py::decide,read_snapshot,write_snapshot` |
| E14 | `karte_notify/trigger.py::detect_trigger,extract_commands,issue_from_command`、`karte_notify/codex_reviewer_trigger.py::is_codex_reviewer` |
| E15 | `.claude/settings.json` PostToolUse 登録、`.claude/hooks/karte-notify.sh` |
| E16 | `karte/verb_boundary.py::fail_close`、`karte/path_storage.py::writer_lock` |
| E17 | `karte/finding_record.py`、`.ai/rationale/karte-review-history.md`、`.ai/rationale/karte-module-split.md` の scope / verdict・本人性の限界 |
| T01 | `tests/unit/test_karte_ingest_checks.py::test_unresolved_finding_missing_from_the_next_report_is_still_refused` |
| T02 | `tests/unit/test_karte_reviewer_ingest.py::test_open_finding_missing_from_the_reviewer_report_is_carried_over_but_not_completed`、`test_omitted_findings_that_need_no_restatement_do_not_make_the_run_incomplete` |
| T03 | 同ファイル `test_ledger_write_failure_after_the_original_leaves_a_protected_original_and_a_retryable_round` |
| T04 | `tests/unit/test_karte_owner_failure_order.py::OwnerFailureOrderTest.test_marker_failure_leaves_ledger_untouched` |
| T05 | `tests/unit/test_karte_scope_origin.py::test_commit_failure_reports_saved_ledger_and_unknown_origin` |
| T06 | `tests/unit/test_karte_writer_lock.py::test_symlink_lock_is_rejected_without_following_it,test_hardlinked_lock_is_rejected` |
| T07 | `tests/unit/test_karte_notify.py::DecideTests`、`NotificationContentTests` |
| T08 | `tests/unit/test_karte_notify_fail_open.py::TestStatusOutputFailsOpen` |

| E18 | `karte/review_envelope.py::PHASE_CONTRACTS,expected_of,normalize`、`karte/review_expectation.py::allows_finding_only,require_snapshot_phase`、`karte/reviewer_cli.py::cmd_ingest_reviewer`、`karte/owner_cli_parser.py::register` |
| E19 | `karte/handoff_path.py::resolve_reviewer_handoff`、`issue_start/phase_tool_gate.py::decision,_handoff_write_denial`、`.claude/agents/plan-reviewer.md` |
| E20 | `karte/ingest_plan_review.py::parse`、`karte/ingest_review.py::ingest_locked`、`karte/review_report.py::parse_review`、`karte/ingest_receipt.py::record` |
| E21 | `karte/render_plan_history.py::lines,_new_ids`、`karte/verb_show.py::cmd_render` |
| E22 | `.ai/agents/plan-reviewer.md`、`.ai/agents/creation-stage-contract.md`、`.ai/skills/issue-pipeline/SKILL.md`、`.ai/rationale/karte-review-history.md`（#887 節） |
| T09 | `tests/unit/test_karte_plan_review.py::test_two_rounds_and_real_finding_verdict`：round 1/2、同一ID、render の両 evidence、receipt 2件、status 非clean。 |
| T10 | 同 `test_solution_planning`：1b activate と取込 0。 |
| T11 | 同 `test_empty_plan_review_has_explicit_completion_and_round_receipt`：明示0件取込 0、round 1・receipt 1件。 |
| T12 | 同 `test_empty_plan_review_cannot_erase_open_finding`：2回目0件報告は5、既存 finding の harm real 保持。 |
| T13 | 同 `test_render_ignores_repeated_owner_only_fields_like_ingest`、`test_history_identifies_multiple_new_findings`：render 0/history 表示、2件の evidence と ID の対応。ID未確定分岐・digest 異常の専用 assertion はこの新規テストにはない。 |
| T14 | 同 `test_invalid_binding_and_path_fail_closed`：phase/producer/Issue/digest/OID 不一致、他 producer パス、期待値なしは非0（このテストは非書込までは assert しない）。 |
| T15 | 同 `test_write_is_role_and_path_bound`：自身の新規 Write のみ許可、他ロール/他 producer/カルテ/Edit/上書きを拒否。 |
| E23 | `karte/verb_handoff_preview.py::cmd_handoff_preview`、`karte/finding_handoff_context.py::target_for,issue_status`、`karte/finding_handoff_preview.py::preview` |
| E24 | `karte/verb_handoff_post.py::cmd_handoff_post`、`karte/finding_handoff_scan.py::scan_comments`、`karte/finding_handoff_observe.py::verify,comment_id` |
| E25 | `karte/finding_handoff_store.py::snapshot,store`、`karte/verb_handoff_recheck.py` |
| E26 | `karte/verb_append.py::cmd_append`、`karte/similarity.py::compare,find_hits,is_saturated`、`karte/saturation_groups.py::priors_for,saturated_groups` |
| E27 | `karte/verb_close_attempt.py::cmd_close_attempt`、`karte/close_attempt_target.py::resolve_close_attempt_number,validate_outcome`、`karte/touched.py::git_diff,parse_diff,validate_ref`、`karte/close_attempt_report.py` |
| E28 | `karte/verb_check.py::cmd_check`、`karte/check_diagnosis.py::exemption_reason`、`karte/finding_record.py::cleared_by_disposition,needs_remediation` |
| E29 | `issue_start/subagent_hooks.py::_karte_stop_gate,run_stop,karte_check_argv`、`karte/verb_boundary.py::fail_close` |
| E30 | `karte/status_payload.py::status_payload`、`karte/status_verdict.py::status_verdict`、`karte/stall_detection.py::stalled_ids`、`karte/finding_handoff_exemption.py::is_stall_exempt` |
| T16 | `tests/unit/test_karte_finding_handoff_verbs.py::test_preview_confirm_post_and_count,test_prerequisites,test_warning_limit_and_locked`：preview 台帳不変、confirm 不正4・投稿0、成功0・再実行投稿1、前提不正4、locked 新規拒否。 |
| T17 | 同 `test_failure_after_post_reuses_comment,test_observation_change_stops_write`：読み戻し失敗4・URL・record なし・再実行投稿1、観測後の変更で4/recordなし。 |
| T18 | `tests/unit/test_karte_finding_handoff_verbs_failures.py::test_store_failure_then_adopt,test_readback_failure_and_no_delete`：書込失敗4/URL/再実行投稿1、読み戻し不正4/URL/コメント残存/recordなし。 `test_karte_finding_handoff_verbs_recovery.py::test_server_created_then_timeout`：timeoutでも投稿1、再実行後も1。 |
| T19 | `tests/unit/test_karte_finding_handoff_verbs_extra.py::test_timestamp_and_lock,test_other_author_and_duplicate`：store 時 lock 保持・record 一致、別投稿者・重複の扱い・投稿数。 |
| T20 | `tests/unit/test_karte_finding_handoff_verbs_recovery.py::test_second_page_existing_block,test_recheck_wrong_repository_and_hash`：ページ2既存採用で投稿1、異 repo/hash で4・invalid。 |
| T21 | `tests/unit/test_karte_cli.py::test_same_approach_append_is_actually_rejected,test_different_approach_append_is_allowed_and_not_displayed_as_saturated,test_status_groups_use_the_same_judgment`：3/Attempt数不変、別アプローチ0/追加、saturated_groups [[1,2]]/escalate。 |
| T22 | 同 `test_records_measured_touched_set_as_result_block,test_double_close_is_rejected,test_empty_diff_is_rejected_for_fixed_outcome,test_empty_diff_is_rejected_for_partial_and_regressed_outcomes,test_empty_diff_is_allowed_for_no_change_outcome`：実測・outcome・元 Attempt、重複4、空差分4/Resultなし、no-change 0/touched空。 |
| T23 | 同 `test_close_attempt_measures_the_invoking_worktrees_own_change`：呼出元の変更ファイル・シンボルを main 側カルテの Result に記録。 |
| T24 | 同 `test_missing_attempt_for_round,test_partial_coverage_is_flagged,test_full_coverage_passes,test_unclosed_attempts_block_check,test_check_passes_once_every_attempt_is_closed,test_unclosed_attempt_from_an_earlier_round_also_blocks`：Attemptなし4、未網羅4/ID、網羅・close済0、全 round の未クローズ診断4。 |
| T25 | 同 `test_check_passes_when_the_only_undiagnosed_finding_is_deferred,test_check_and_status_account_for_owner_override_pending`：deferred の診断免除、override 状態に応じた status blocking と check 終了の別条件。 |
| T26 | `tests/unit/test_subagent_hooks.py::test_karte_check_success_lets_the_subagent_stop,test_karte_check_failure_blocks_with_exit_code_zero,test_fixer_blocked_by_the_karte_gate_never_reaches_the_release_stage,test_unrunnable_karte_check_blocks_fail_close`：明示 Issue/round、check非0→block/exit0、回収未到達/running保持、起動失敗block。 |

## 対応状況・残件

| 対象 | 状態・確認先 |
| --- | --- |
| 主要 CLI、通知、状態、部分保存、#887 | #889 統合後の差分を E18〜E22/T09〜T15 で静的に吸収。個々の全分岐、AC snapshot・0 件 review・override、handoff 全失敗窓、全関連テストの対応は未網羅。D1 担当が残りを点検する。 |
| P0/D0 → L1/L2 の境界と図 | PFD/DFD の成果物、ID 対応と上位からのレベリングは未確認。図担当・独立レビューで照合する。 |
| #745 C06 | #746〜749 の既存申し送りは [refactor-handoff](../refactor-handoff.md) を参照。追加調査の申し送りでは #750/#751 は open。発掘未完の現時点は変更側が #838 の受入キューへ申し送り、#838 側が取り込む。発掘完了後は変更側が発掘文書を更新する。双方が相手の完了を待つ運用にしない。基準に含まれる変更の詳細・受入判断は未照合で、D1 完了直前に最新 main と受入キューを再照合する。 |
| 並行 PR | 過去 snapshot の申し送りでは [#881](https://github.com/hiratashinnya/review-system/pull/881) HEAD `dfeb9f951e7164342595cadb82b694281a0ff465` の14ファイル、[#886](https://github.com/hiratashinnya/review-system/pull/886) HEAD `4a7020873771165c36dd39e7896d7af3b257755b` の18ファイルは D1 指定文書・`karte/`・`karte_notify/` とファイル重複なし。これら旧 snapshot は独立再取得していない。再取得した #886 は open・未 merge、HEAD `a2feac0a63637842a5dee3eca9c3dc1f80b9d4f4` で `karte/override_gate.py` と関連テストを変更する。その後の中間再取得では #886 は open・未 merge、HEAD `f3b20ecef2cb448d2014ff817974c2af83068c7e`。`a2feac0a63637842a5dee3eca9c3dc1f80b9d4f4` からの compare には `karte/override_gate.py` の追加変更はない。提案差分は feedback ledger の読取先とエラー処理に及び、現行 main の実装には混ぜない。#838 完了前に統合された場合は変更側が受入キューに申し送り、#838 側が確定差分と反映先を照合する。未統合のまま完了する場合も C06 の追従主体を確認する。最終照合は未完。 |
| F1 試行・独立レビュー | 旧試行の原出力取得先は不明。後日の別試行の依頼・主要回答と、修正後 REC-02 再検証の記録は上記参照。全対話・独立操作ログは含まれず、入力・操作・出力・隔離の検証と旧レビューの再現性確認は未完。D1 の7軸と Skill 改善要否は評価未完。finding 10件は open、試行節は未レビュー、今回の修正後再レビュー・カルテ verdict は未確認であり、clean・完了を宣言しない。 |
