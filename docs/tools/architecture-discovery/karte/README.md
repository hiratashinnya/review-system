# karte・karte_notify の設計概要（作業中）

- 担当: [#838](https://github.com/hiratashinnya/review-system/issues/838)。対象は `karte/` と `karte_notify/`、外部は接点のみ。`review_system/` と doc-system 製品・ノードは対象外。
- 基準 main: [`92a0f50d82bc8e6a3920a2af2b1c752605549902`](https://github.com/hiratashinnya/review-system/commit/92a0f50d82bc8e6a3920a2af2b1c752605549902)。着手時の `git ls-remote origin refs/heads/main` が同 SHA、作業 HEAD は子孫 `f400025ee039f3e851236265d24223aac2fdfe8a`。以下の実装・テスト対象には基準から HEAD まで差分がない。記述は静的読取であり、CLI・hook・テストは実行していない。
- 最終照合: **未完了**。この概要の作成後に `git ls-remote origin refs/heads/main` は基準と同じ SHA、#838 本文の受入キューは「初期状態：なし」と再取得した。並行 PR は下表の調査申し送りを受領したが、基準に含まれる変更の吸収・詳細は未確認。発掘全体の完了直前にも再照合が必要。
- 上位境界: [Level 0](../level-0.md) の P0-06、P0-07、P0-10 と S3、S7。詳細図の予定先は `pfd.md`・`dfd.md`（作成・整合は別途確認）。本概要の表は図の完成を意味しない。
- 詳細な利用契約は [karte README](../../../../karte/README.md)、変更の移設先は [C06 申し送り](../refactor-handoff.md)。リンク先の相対パスは作業ツリーを指す。固定版の根拠は上記 SHA と下表の repository 相対パス・シンボルで再取得できる。

## 責務・公開 IF

| 主体・入口 | 入出力・副作用 | 根拠 |
| --- | --- | --- |
| `python3 -m karte` | `__main__` が標準 verb に owner / reviewer / handoff の registrar を追加。`cli.main` 単独への追加登録とは区別する。 | E01 |
| `activate` | 主文脈が Issue、必要なら review envelope 期待値と AC snapshot を指定。既存台帳の最新 round（なければ 0）と期待値等を active pointer に記録し、次 round は取込時に導出する。repair モードは scope 原本の修復。 | E02、E05、`karte/active_pointer.py:49-66`、`karte/pointer_completion.py:63-75` |
| `ingest-reviewer --from` | active pointer の Issue・round と独立した期待値を用い、所定 `pr-reviewer--*.md`、ヘッダ、必要な AC snapshot を照合して取込。`--issue` は受けず、明示 round は台帳最新値に限る。 | E03、E04、E05 |
| `ingest-review` | 主文脈の入力ファイルまたは stdin から取込。期待値待ちの迂回を拒否。scope 原本が存在する保護モードでは既存 ID の変更を拒否し、新規追加に限る。 | E03、E06 |
| `render` / `status [--json]` / `check` | 読取・導出。`status` は verdict、blocking 集合、無進捗・飽和等を出力。`check` は該当 round の Attempt、要診断 finding の網羅と全 Attempt のクローズを検査する。`check` は verdict そのものではない。 | E07、E08 |
| `append` / `close-attempt` | Attempt に診断を記録し、結果と touched 情報を追加。類似が飽和した `append` は新しい Attempt を書かず 3。 | E09 |
| `decide` | 主文脈が scope や disposition 等を決める。scope 印を先に原本へ追記し、台帳を更新する。印の保存成功後に台帳書込が失敗する窓がある。 | E02、E10、T04 |
| `handoff-preview` / `handoff-post` / `handoff-recheck` | preview は確認用トークンを表示。post は一致する confirm を要求し GitHub Issue・コメントを照会、既存ブロックがあれば採用、なければ投稿、読み戻し検証後に記録。recheck は現時点の宛先と投稿を再観測し `verified` または `invalid` を保存する。外部操作中は writer lock を保持せず、書戻し時に観測後の変更を再検査する。 | E11、E12 |
| Claude PostToolUse → `karte_notify.hook` | Bash / 指定された `ctx_execute`・`ctx_batch_execute` の対象コマンドを検出し `karte status --json` を別プロセスで取得。通知対象なら stdout に `systemMessage` JSON、診断は stderr。deny ではなく補助的通知。 | E13、E14、E15 |

`karte` の共通終了コードは 0 成功、2 未検出、3 飽和、4 拒否・処理失敗、5 取込済み未完了（E01）。argparse 自身の引数エラーも 2 を返し得るので、数値だけで原因を断定しない。`fail_close` が捕捉する既知例外と未検出をそれぞれ 4 と 2 に変換し、全例外を捕捉する保証ではない（E16）。hook は対象外、status 取得不能などを原則無出力・0 とするが、Python のすべての例外を捕捉する設計とは読めない（E13）。shell wrapper は Python 終了後に 0 を返す（E15）。

## データ・状態・失敗時の到達点

| データ | 原本・信頼状態 / 保存と更新主体 |
| --- | --- |
| レビュー handoff | レビューアの自己申告原本。専用パスの本文と envelope を主文脈が先に設定した期待値へ束縛する。`ready` 以外、異なる run / phase / Issue / digest / OID を拒否する（E04、E05）。 |
| `tmp/_karte/active.json` | 主 checkout の進行ポインタ、Issue・最新 round と未消費の期待値等。`activate` と取込が更新。壊れたポインタを不在と同一視しない。 |
| `tmp/_karte/issue-<N>.md` | finding、round、Attempt、結果等のカルテ。`karte` が更新し、`status` 等は導出物。 |
| scope 申告原本と来歴 | レビューアの申告と `decide` による owner 印を別々に記録。owner 印のある scope は後のレビューア申告で上書きしない。来歴は開始・確定を分け、書込中断等を `unknown` と扱う（E06、E10、T05）。 |
| `.writer.lock` | `tmp/_karte/` の安定 inode に `flock(LOCK_EX)`。symlink、複数 hard link、通常ファイル以外を拒否。共有ロックは `locked=True` の verb と handoff 書戻し区間に適用し、外部通信全体をロックするわけではない（E12、E16、T06）。 |
| 通知既読 `tmp/_karte/notified/issue-<N>.json` | `karte_notify` の導出スナップショット。カルテの判定正本ではない。欠損・不正な JSON は初回扱い、原子的書込失敗でも通知本文があれば返す（E13、E14、T07）。 |

取込は単一の全体トランザクションではない。`ingest_locked` は検証後、来歴 begin → scope 申告原本 → カルテ原子的保存 → 来歴 commit → active pointer の順に進む（E03）。拒否前にもロック・ディレクトリが作られ得る。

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

## 契約と現行実装の差：Issue #887

[#887](https://github.com/hiratashinnya/review-system/issues/887) は **Issue** であり、未実装の 1a/1b 対応を提案する。基準コードについて以下を静的確認した。再現 CLI・実 dispatch は未実測。

| 契約 | 基準実装 | 差分・影響 |
| --- | --- | --- |
| `.ai/skills/issue-pipeline/SKILL.md` の作成工程は 1a/1b/2a/2b の review を同一 Issue の karte に連番取込すると記述。`.ai/agents/creation-stage-contract.md` も同じ範囲で round を進め、capture を #375 に委ねる。 | `karte/review_envelope.py` の `PHASES` は `test_design`・`implementation` のみ、`PRODUCER` は `pr-reviewer`、`ARTIFACT_TYPE` は `ReviewReport`。`expected_of` は `normalize` を通る。 | `verification_design` / `solution_planning` は期待値として拒否されるコード経路。1a/1b の専用取込が実装済みとは扱えない。 |
| `.ai/agents/plan-reviewer.md` は PlanReview の返却を規定。 | `karte/handoff_path.py` は `pr-reviewer--<key>.md` のみ受理。`.claude/agents/plan-reviewer.md` は Write を持たず、`issue_start/phase_tool_gate.py` の handoff Write 例外も `pr-reviewer` のみ。 | plan-reviewer の専用保存・取込主体は上記実装から確認できない。実 dispatch での保存挙動、#887 の提案の採否は未確認。 |

この差は計画を現行実装として図示しないために記録した。規範やコードの修正・Issue の処置は本調査の対象外。

## F1 試行記録

対象 Skill snapshot として commit `92a0f50d82bc8e6a3920a2af2b1c752605549902`、`SKILL.md` blob `1d42a5136cdad08b38e371a9b813bb4329ef9fb1` が申し送られた。各 REC は別コンテキストで架空 fixture の調査のみを依頼し、期待結果は提示しない条件との申し送りで、判定基準は [verification.md](../../../../.ai/skills/architecture-recovery/verification.md)。以下は試行の申し送りであり、実対象のコード実行結果ではない。

REC の原出力と旧レビュー原文は当セッションの agent ID でしか参照できず、第三者が再取得できる原記録の取得先は不明。入力・操作・出力と隔離条件の検証は未完で、以下の結果・判定は検証済みとしない。旧独立レビューも原文による再現性は未確認。再試行し、入力・操作・出力・判定・レビュー原文を第三者が参照可能な永続的証拠として記録することを残件とする。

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

他ケース本文・コメントの混入は、出力が期待に近くても合格にしない。REC-02/03 は見出しだけの露出が隔離違反に当たるか未確定のため、合格とは扱わない。上表の結果は原記録の欠落によりいずれも独立検証できていない。

### D1 評価の7軸

| 軸 | 事実と未確認 |
| --- | --- |
| 根拠追跡 | E01–E17・T01–T08 を記録。重要主張の総数と根拠付き数の計量、出典の再取得漏れは未確認。 |
| 実装カバレッジ | 主要 CLI・通知・部分保存を静的確認。全入口・分岐・異常・副作用とテストの網羅は未確認。 |
| 図整合 | 補助依存図を記載。P0/D0→L1→L2 の対応、図と実装・テストのレベリングは未確認。 |
| 判断の正当性 | 既存判断を索引化し、新 ADR は登録していない。候補・既存参照の計量と ADR/FBK の重複・一次資料調査、REC-02〜04 の確定判定は未完。 |
| ドリフト | 基準 SHA と途中の main 再取得を記録。関連変更・受入キューの吸収と完了直前の最終照合は未完。 |
| 安全・責務 | 元調査は静的読取で CLI・hook・テスト未実行。対象外変更・外部副作用の全体確認、REC-06/08 の隔離再検証は未完。 |
| 独立レビュー | 旧レビュー・再レビューの申し送りを下表に記録。原文の取得先が不明で第三者による再現性は未確認。01〜07 の当該経路は静的照合したが、全テスト assertion と今回の是正後再レビュー・カルテ verdict は未確認。clean としない。 |

Skill 改善要否は判断保留。D2〜D5 展開前に、未完の D1 検証と REC の隔離確認・必要な再実施を完了し、7軸と改善要否を再評価する。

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
| F-838-08 | REC と旧レビューの原記録を第三者が再取得できない。 | open・原記録取得先不明と未検証を明記し、再試行と永続的証拠記録を残件に追加／再レビュー待ち。 |
| F-838-09 | T06 は hardlink 対象の非変更を assertion していない。 | open・symlink と hardlink の assertion を区別／再レビュー待ち。 |
| F-838-10 | 原申告 `severity: medium` がカルテの語彙と異なる。 | open・原値を保全し、無変換では取込不可、取込用分類は未確定と明記／再レビュー待ち。 |

今回の修正後の別文脈レビューは主文脈が行う。未確認の assertion や再レビューの完了を推定せず、上記 finding の処置完了や clean を宣言しない。

## 根拠台帳

全 E/T は基準 `92a0f50d82bc8e6a3920a2af2b1c752605549902` の静的確認。一次資料は上記の各 rationale と #838/#887、推測・不明は各所に明示する。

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

## 対応状況・残件

| 対象 | 状態・確認先 |
| --- | --- |
| 主要 CLI、通知、状態、部分保存、#887 | 上記の範囲は静的調査済み。個々の全分岐、AC snapshot・0 件 review・override、handoff 全失敗窓、全関連テストの対応は未網羅。D1 担当が残りを点検する。 |
| P0/D0 → L1/L2 の境界と図 | PFD/DFD の成果物、ID 対応と上位からのレベリングは未確認。図担当・独立レビューで照合する。 |
| #745 C06 | #746〜749 の既存申し送りは [refactor-handoff](../refactor-handoff.md) を参照。追加調査の申し送りでは #750/#751 は open。発掘未完の現時点は変更側が #838 の受入キューへ申し送り、#838 側が取り込む。発掘完了後は変更側が発掘文書を更新する。双方が相手の完了を待つ運用にしない。基準に含まれる変更の詳細・受入判断は未照合で、D1 完了直前に最新 main と受入キューを再照合する。 |
| 並行 PR | 追加調査の申し送りによると、[#881](https://github.com/hiratashinnya/review-system/pull/881) HEAD `dfeb9f951e7164342595cadb82b694281a0ff465` の変更14ファイル、[#886](https://github.com/hiratashinnya/review-system/pull/886) HEAD `4a7020873771165c36dd39e7896d7af3b257755b` の変更18ファイルは D1 指定文書・`karte/`・`karte_notify/` とファイル重複なし。#886 は baseline を変更。いずれも本担当では独立再取得しておらず、内容上の影響なし・将来の merge を保証しない。 |
| F1 試行・独立レビュー | REC と旧レビューの原記録取得先は不明。REC の入力・操作・出力・隔離の検証と旧レビューの再現性確認は未完。再試行し第三者が再取得できる永続的証拠を記録する。D1 の7軸と Skill 改善要否は評価未完。finding 10件は open、試行節は未レビュー、今回の修正後再レビュー・カルテ verdict は未確認であり、clean・完了を宣言しない。 |
