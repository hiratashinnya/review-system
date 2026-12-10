# karte のレビュー取込 DFD

- 着手基準 main：`92a0f50d82bc8e6a3920a2af2b1c752605549902`、#889 吸収後：`1ea7758bd84851c380b750d08fe42d56ec6f8eb1`。静的調査のみ。変更対象の根拠は [概要](README.md#根拠台帳)、旧行範囲は着手基準。
- [上位 D0](../level-0.md) の S3（原本・カルテ・scope・pointer）と S7 の通知既読の詳細。表示自体を台帳の原本としない。

## L0 — 取込境界

```mermaid
flowchart LR
  M["主文脈"] -->|L01| D0_D1("D0-D1 レビュー取込")
  R["レビュー担当"] -->|L02| D0_D1
  R -->|1a/1b 原本パス| M
  M -->|render 照会| D0_D1
  R -->|L04| D0_D1
  S[("S3 原本・カルテ・進行状態")] -->|既存状態| D0_D1
  ACOriginD1["checkout origin"] -->|L03| D0_D1
  D0_D1 -->|L05| S
  D0_D1 -->|診断・結果| M
  D0_D1 -->|診断・結果| R
  M -->|Issue・round・repository・snapshot source・dry-run| D0_AC("D0-AC AC checkbox 更新")
  S -->|L07| D0_AC
  ACOrigin["checkout origin"] -->|host・repository| D0_AC
  D0_AC -->|Issue 読取・条件付き PATCH| ACGH["GitHub Issue"]
  ACGH -->|本文・結果| D0_AC
  D0_AC -->|対象番号・診断| M
  M -->|repair 要求| D0_R("D0-R scope 原本の修復")
  S -->|scope 原本| D0_R
  D0_R -->|修復済み原本・backup| S
  D0_R -->|除外行・結果・診断| M
  M -->|L06| D0_O("D0-O owner 判断の保存")
  S -->|対象 finding| D0_O
  FBDecide["S4 feedback ledger 参照"] -->|指定された override 根拠| D0_O
  D0_O -->|owner 印・判断| S
  D0_O -->|結果・診断| M
  PF["PF PostToolUse"] -->|対象 tool 呼出| D0_N("D0-N 通知")
  S -->|status| D0_N
  N[("S7 通知既読")] -->|既読| D0_N
  D0_N -->|次の既読| N
  D0_N -->|通知がある場合 systemMessage を直送| Owner["オーナー"]
  M -->|preview / confirm 付き post / recheck 要求| D0_H("D0-H 申し送り")
  F["是正担当"] -->|診断・diff 指定・結果| D0_F("D0-F 是正記録・検査")
  Git["呼出元 worktree Git"] -->|diff または失敗| D0_F
  D0_F -->|diff 取得要求| Git
  Diff["repo 内 diff-file"] -->|明示差分本文| D0_F
  FB0["override 参照証拠"] -->|確認根拠| D0_F
  ST["Stop hook"] -->|Issue・round・check 要求| D0_F
  D0_F -->|check 結果| ST
  D0_F -->|Attempt / Result| S
  S -->|finding・pointer・Attempt / Result| D0_F
  D0_F -->|結果・診断| F
  M -->|status 要求| D0_F
  D0_F -->|verdict・escalate 等| M
  S -->|申し送り・finding| D0_H
  Origin["呼出元 repository origin"] -->|L08| D0_H
  GH["GitHub"] -->|Issue・コメント・認証情報| D0_H
  D0_H -->|観測要求・条件付き投稿本文| GH
  D0_H -->|検証状態| S
  D0_H -->|結果・診断| M
```

| 記号 | データ（送り手 → 受け手） |
| --- | --- |
| L01 | 期待値・AC snapshot・取込要求（主文脈 → D0-D1） |
| L02 | 自己申告原本・2a/2b取込要求（レビュー担当 → D0-D1） |
| L03 | AC 原本の束縛・照合に使用（checkout origin → D0-D1） |
| L04 | render 照会（レビュー担当 → D0-D1） |
| L05 | 保存状態（D0-D1 → S3） |
| L06 | owner 判断・decide 要求（主文脈 → D0-O） |
| L07 | 受理 round・原本・pointer（S3 → D0-AC） |
| L08 | repository（呼出元 repository origin → D0-H） |


## L1 — データの受理・保存・導出

```mermaid
flowchart TD
  M["主文脈"]
  R["レビュー担当"]
  X[("X review 原本<br/>_handoff")]
  A[("A active.json<br/>期待値・最後の round")]
  C[("C カルテ<br/>issue-N.md")]
  AC[("AC 凍結 AC 原本")]
  G[("G scope 申告・owner 印")]
  H[("H scope 来歴")]
  RR[("RR review round 原本")]
  P1("D1-D1-01 期待値設定")
  P2("D1-D1-02 束縛・report 検証")
  P3("D1-D1-03 反映・保存")
  PO("D1-O-01 decide による判断保存")
  ACOriginL1["checkout origin"] -->|AC 指定時の束縛| P1
  ACOriginL1 -->|AC 束縛の照合| P2
  M -->|期待値・AC 入力| P1
  C -->|最新 round| P1
  P1 -->|期待値・round| A
  P1 -->|凍結 AC| AC
  R -->|phase 別の専用原本| X
  R -->|2a/2b 取込要求・パス| P2
  R -->|1a/1b 原本パス| M
  M -->|1a/1b 取込要求・パス| P2
  M -->|従来 report・取込要求| P2
  X -->|自己申告原本| P2
  A -->|期待値・round| P2
  AC -->|凍結 AC| P2
  A -->|Summary 付き reviewer 取込時に再読取| P3
  AC -->|同条件で原本を再照合| P3
  ACOriginL1 -->|同条件で束縛を再照合| P3
  C -->|既存 findings・round| P2
  G -->|owner 印・申告履歴| P2
  G -->|owner 印・申告履歴| P3
  P2 -->|検証済み受理候補・原文| P3
  P3 -->|reviewer の scope 申告| G
  M -->|owner 判断・decide 要求| PO
  C -->|対象 finding| PO
  FBO["S4 feedback ledger 参照"] -->|指定された override 根拠| PO
  PO -->|scope 指定時の owner 印| G
  PO -->|owner 判断・scope| C
  PO -->|結果・診断| M
  P3 -->|pending・committed| H
  P3 -->|Summary または PlanReview 原本| RR
  P3 -->|findings・receipt| C
  P3 -->|最後の round| A
  P2 -->|拒否診断| M
  P2 -->|拒否診断| R
  P3 -->|結果・警告・終了コード| M
  P3 -->|結果・警告・終了コード| R
  M -->|render 照会| P4("D1-D1-04 履歴表示の導出")
  R -->|render 照会| P4
  C -->|finding・receipt| P4
  RR -->|原文| P4
  P4 -->|履歴・evidence・診断| M
  P4 -->|履歴・evidence・診断| R
```

`P3` は Summary 付きで reviewer 宣言を記録する取込時、review 原本を保存する前に active pointer・AC 原本・origin 束縛を再読取・照合する。Summary なしの PlanReview や主文脈の非宣言経路には、この AC 再照合を一般化しない（`karte/ingest_review.py::ingest_locked`、`karte/ingest_ac_receipt.py::accepted`、`karte/ingest_receipt.py::record`）。矢印は論理的な読み書きを表し、物理的な保存順は [PFD L2](pfd.md#l2--p1-d1-0304-の分岐と保存到達点) のとおり。`decide --scope` は主文脈による owner 判断を受けて `G` の owner 印を先に保存し、その後 `C` を保存する。印の保存失敗なら `C` を書かず、`C` の保存失敗なら印が残る。`P3` は reviewer 申告を書き、既存 owner 印を読み scope を保持するが owner 印を作らない。保護経路では reviewer の disposition 等の owner 専権欄を無視する（`karte/owner_cli.py:65-89`、`karte/reviewer_policy.py:12-28,38-67`、`tests/unit/test_karte_owner_failure_order.py:16-35`、`tests/unit/test_karte_reviewer_ingest.py:1644-1653`）。原本の内容は信頼済みとせず、ヘッダ、snapshot と finding の機械的整合だけを検証する。

| データ ID | 実体・保存／更新主体・信頼 | PFD／証拠 |
| --- | --- | --- |
| X | `tmp/_handoff/<producer>--<key>.md`。1a/1b plan-reviewer が自身の原本を新規作成、主文脈が取込。2a/2b pr-reviewer は本人が取込（既存 wrapper 経路も残存）。パスと header は期待 producer に束縛。 | P1-D1-02、E18/E19、T14/T15。 |
| A | `tmp/_karte/active.json`。activate が Issue、直近 round と単回期待値、該当時 snapshot 情報を設定。成功後に取込が pointer を更新し期待値を消費。 | P1-D1-01/02/04：`karte/owner_cli.py:17-60`、`karte/pointer_completion.py:67-80`、`karte/review_expectation.py:57-96`。 |
| AC | 凍結 AC の本文・digest／件数・対象の束縛。2b 通常経路で activate が stage、取込が検証し、Summary receipt が再照合する。1a/1b/2a は AC snapshot を拒否（E18）。 | P1-D1-01/02/04：`karte/ac_snapshot_binding.py`、`karte/ingest_ac_receipt.py:5-11`、`karte/ingest_receipt.py:25-45`。対象詳細は別テスト群との網羅照合が未完了。 |
| C | `tmp/_karte/issue-<N>.md`。findings、status、scope、disposition、round／Summary または PlanReview receipt。取込／owner 操作が更新し status を導出。 | P1-D1-03/04：`karte/ingest_apply.py:10-50`、`karte/status_verdict.py:6-19`。`tests/unit/test_karte_review_round_receipts.py:12-21,80-98` は空 findings の receipt 往復、round 順と重複拒否を確認。 |
| G | `tmp/_karte/issue-<N>.declared-scope.jsonl` の reviewer 申告および `by: owner` 印。scope 原本の存在が保護モードの条件。直近 owner 印を保持し、reviewer の異なる申告は原本に残す。 | P1-D1-03/04：`karte/scope_ledger.py:14-63`、`karte/reviewer_policy.py:12-73`。`tests/unit/test_karte_reviewer_ingest.py:172-186,1438-1458` は owner 保持と空本文の拒否を検査。 |
| H | `scope_origin_store.origin_path` の JSONL。取込が pending と committed を対に追記。未完了・旧履歴は出所 unknown、未確定 reviewer 宣言を証拠にしない。 | P1-D1-04：`karte/scope_origin.py:10-53`、`karte/scope_origin_store.py:13-64`。`tests/unit/test_karte_scope_origin.py:42-84` は失敗時 unknown と未証明を assertion。 |
| RR | `tmp/_karte/issue-<N>-review-round-<R>.md`。Summary 付き report または PlanReview の**原文のみ**を先に保存・照合（E20）。SHA-256 と参照を含む receipt はメモリで作成され、後の `C` 書込で永続化。既存 round の異なる原本・receipt は拒否。tmp 削除や別環境への転送後までの永続性は保証しない。 | P1-D1-04：`karte/ingest_receipt.py:23-59`、`karte/ingest_review.py:84-90`、`tests/unit/test_karte_review_summary.py:63-77`。 |

`D1-D1-04` は receipt の source と digest で原本を照合し、plan-reviewer の header を確認して round 別 evidence を導出する（E21、T09/T13）。AC source 付きは対象外。new の対応が候補数不一致なら ID未確定、原本読取・digest 不一致なら診断。出力は表示のみで S3 を更新せず、PlanReview receipt は AC 充足の証明ではない。

## L2 — D1-D1-03 の保存・出所

```mermaid
flowchart LR
  I["L1 からの受理候補・原文・既存状態"]
  P("D2-D1-01 受理候補の反映")
  T("D2-D1-02 原本・来歴・カルテの保存")
  U("D2-D1-03 pointer の更新と結果の導出")
  G[("scope 原本")]
  H[("scope 来歴")]
  RR[("review 原本")]
  C[("カルテ")]
  A[("pointer")]
  AC2[("凍結 AC 原本")]
  OR2["checkout origin"]
  I -->|受理候補・原文・既存状態| P
  G -->|owner 印・reviewer 申告履歴| P
  P -->|受理候補・原文・反映済み状態| T
  A -->|Summary 付き reviewer 取込時に再読取| T
  AC2 -->|同条件で原本を再照合| T
  OR2 -->|同条件で束縛を再照合| T
  T -->|Summary または PlanReview 原本| RR
  T -->|pending・committed| H
  T -->|reviewer 申告| G
  T -->|findings・receipt と digest| C
  T -->|保存結果| U
  U -->|最後の round| A
  U -->|0・5・4／診断| O["呼出元"]
  T -->|再照合・保存失敗 4| O
```

| 上位／下位 | 入力と出力の対応 | 状態・異常時の差 |
| --- | --- | --- |
| D0-D1 → D1-D1-01〜04 | 期待値・原本・既存 S3・AC 指定時の origin・照会要求 → 検証結果・更新 S3・表示・診断。AC は S3 の取込に付随する凍結入力として詳細化。 | 既存上位の S3 に review round 原本・scope 来歴を内包。 |
| D1-D1-03 → D2-D1-01〜03 | 受理候補・元 report・既存状態・G の owner 印／申告履歴・該当時の A／AC／origin → G/H/RR/C/A、診断。 | P は G を読んで owner 確定 scope を保持する。T は Summary 付きで reviewer 宣言を記録する取込時に A・AC 原本・origin 束縛を再照合する。reviewer 宣言の原本作成・記録は policy の宣言記録条件によって行い、Summary のない PlanReview も含む。各段階は個別に保存されるため失敗時の部分状態は異なる。PFD の到達点表を参照。 |
| D1-D1-02 → L2 | 未分解 | 主な責務は束縛・report の照合で、受理候補と拒否診断は L1 に示し、後段の部分保存は D1-D1-03 の L2 で扱う。拒否時も lock file 等や activate 時に stage 済みの AC 原本は残り得る。[PFD L2 の到達点](pfd.md#l2--p1-d1-0304-の分岐と保存到達点)と `karte/review_summary.py`、`karte/ingest_accept.py`、`karte/handoff_header.py` を参照。 |

`RR` 保存後、`C` 保存前の失敗では review 原本が残り、到達点によって来歴 pending や scope 申告原本も残り得る。receipt／digest はカルテに永続化されない。原本保存後の読み戻し照合が失敗した場合も同様に原本が残り得る。`C` 保存後は receipt があるが、来歴確定・pointer 更新はなお失敗し得る。`tests/unit/test_karte_reviewer_ingest.py:1460-1482` が検証する「原本」は scope 申告原本であり、review round 原本のこの失敗窓の assertion ではない。

`G` の読取は L1 の `G → P3` に対応する。保護 policy は申告履歴と owner 印を読み、owner 印があれば reviewer の異なる申告を記録しつつカルテの scope は owner 決定を保持する（`karte/reviewer_policy.py:32-59`）。

## L1 — D0-R scope 原本の修復

```mermaid
flowchart LR
  M["主文脈"] -->|Issue・repair 要求| P("D1-R-01 検査・修復")
  S[("S3 scope 原本")] -->|元内容| P
  P -->|不正行がある場合に backup・修復原本| S
  P -->|除外行・結果・診断| M
```

| 上位／下位 | 対応 |
| --- | --- |
| D0-R → D1-R-01 | 修復要求・scope 原本 → 条件付き backup と修復原本、除外行・結果／診断。進行 pointer は更新しない。 |

不存在・不正行なしでは scope 原本と backup を変更せず、lock 等の作成は別。backup 後の失敗や原本置換後の検査失敗では部分状態が残り得る。条件と静的なテスト根拠は [PFD](pfd.md#l1--scope-原本の修復) を参照。

## L1 — D0-AC AC checkbox 更新

```mermaid
flowchart LR
  M["主文脈"] -->|対象・source・dry-run| P("D1-AC-01 受理 round と origin 照合")
  S[("S3 カルテ・pointer・review/AC 原本")] -->|receipt・Summary・snapshot| P
  O["checkout origin"] -->|host・repository| P
  P -->|検証済み判定・snapshot| Q("D1-AC-02 live 照合・条件付き更新")
  Q -->|本文取得・直前再取得・条件付き PATCH・read-back| GH["GitHub Issue"]
  GH -->|本文・応答| Q
  P -->|拒否診断| M
  Q -->|対象番号・拒否診断| M
```

| 上位／下位 | 対応 |
| --- | --- |
| D0-AC → D1-AC-01／02 | 要求・受理原本・origin・Issue 本文 → 条件付き Issue 更新・対象番号／診断。dry-run は PATCH しない。 |

writer lock は受理 round 検証から read-back まで保持するが、GitHub の別 writer を排他せず、直前再取得と PATCH は原子的 CAS ではない。PATCH 応答不明または read-back 失敗時は書込済みの可能性があり、結果を再取得して確認する。[PFD](pfd.md#l1--ac-checkbox-更新独立-cli) に実装とテストの静的根拠を示す。

## L1 — D0-N 通知と D0-H 申し送り

```mermaid
flowchart LR
  PF["PF PostToolUse"] -->|tool 名・コマンド| N1("D1-N-01 契機検出・status 取得")
  S3[("S3 カルテ・pointer")] -->|status の元データ| N1
  N1 -->|status JSON| N2("D1-N-02 既読と通知の判定・更新")
  S7[("S7 通知既読")] -->|前回状態| N2
  N2 -->|次の既読| S7
  N2 -->|通知あり: systemMessage を直送| Owner["オーナー"]
  N2 -->|通知なし| NIL["標準出力なし"]
  N1 -->|対象外・skip| NIL
  N1 -->|skip 診断 stderr| LOG["診断ログ"]
  N2 -->|書込失敗・silent 等 stderr| LOG
  M["主文脈"]
  M -->|handoff-recheck 要求・任意の finding 指定| H1("D1-H-01 対象読取・GitHub 観測")
  S3 -->|finding・申し送り| H1
  OriginRecheck["呼出元 repository origin"] -->|repository| H1
  H1 -->|Issue・コメント・認証の取得要求| GH["GitHub"]
  GH -->|Issue・コメント・認証| H1
  H1 -->|観測結果・元 snapshot| H2("D1-H-02 競合確認・書戻し")
  S3 -->|最新 finding| H2
  H2 -->|verified・時刻 または invalid| S3
  H1 -->|対象なし等の診断| M
  H2 -->|各件結果・終了コード・診断| M
```

`D1-N-01` は対象 tool 呼出の入力を検出し `karte status --json` を別途実行する。tool の結果を status とみなさない。通常 hook では既読パスの symlink を `D1-N-01` のパス解決時に拒否し、`SNAPSHOT_PATH_ERROR` を診断して通知なし・0 で終了する。パス解決後、`D1-N-02` は既読の欠落・通常ファイル以外、読取エラー、JSON 構文不正または非 object を初回扱いで判定し、通知不要でも既読を出力前に更新する。`read_snapshot` 単体は symlink にも `None` を返すが、解決時に検出した symlink とは区別する。`systemMessage` はモデル出力を経ずオーナーのチャットへ直送され、取込や再照合の結果を主文脈が受領する経路とは別（`karte_notify/hook.py:3-9`、`.ai/rationale/issue-pipeline.md`「karte 判定通知の配送と表示の実装」）。status／Issue／既読パス取得失敗は skip、既読書込失敗は stderr に残し通知判定を継続する。有効な JSON object は schema 全体を検証せず既読として渡すため、不正なフィールドを含んでも必ず初回にはならない（`karte_notify/notify.py::read_snapshot,decide`、`tests/unit/test_karte_notify_fail_open.py::TestReadSnapshotFailsOpen` および `test_a_symlinked_snapshot_is_skipped_without_following_it` の静的照合）。S7 は `tmp/_karte/notified/issue-<N>.json` であり、上位 S7 の MCP cooldown はこの図の対象外。通知条件、根拠、assertion の範囲は [PFD の P0-07](pfd.md#l1--p0-07-通知-hook)。

`D1-H-01` は lock 外で現在の宛先、open Issue、記録コメントの URL・投稿者・転記内容と hash を照合する。観測成功は verified／時刻、観測失敗・不一致は invalid の候補となる。`D1-H-02` は lock 内で S3 を再読込し元 snapshot と一致した場合だけ保存する。競合・保存失敗は 4 で古い状態が残り得るため、観測失敗時も invalid の永続化は保証されない。件ごとの結果、終了コードとテスト根拠は [PFD の P0-10](pfd.md#l1--p0-10-申し送り再照合)。

| 上位／下位 | 対応 |
| --- | --- |
| D0-N → D1-N-01／02 | tool 呼出・S3・S7 → S7 更新とオーナーへの通知または無出力・診断。 |
| D0-H（recheck）→ D1-H-01／02 | 要求・S3・origin・GitHub → S3 の検証状態または競合／保存失敗、結果・診断。 |
| D0-O → D1-O-01 | owner 判断・S3・指定された S4 override 参照 → owner 印とカルテまたは保存段階に応じた診断。参照不正は保存前に拒否。 |

## L1 — D0-H 申し送り preview/post（D1-H-03〜05）

```mermaid
flowchart LR
  M["主文脈・呼出者"]
  S3[("S3 カルテ・finding")]
  O["呼出元 repository origin"]
  GH["GitHub"]
  P("D1-H-03 preview 生成")
  Q("D1-H-04 confirm・観測・投稿")
  W("D1-H-05 snapshot 再照合と保存")
  M -->|finding ID・宛先・agent| P
  S3 -->|finding・disposition・宛先| P
  O -->|repository| P
  P -->|Issue 状態照会| GH
  GH -->|open・locked| P
  P -->|本文・token・警告・診断| M
  M -->|finding ID・宛先・agent・confirm| Q
  O -->|repository| Q
  S3 -->|finding・snapshot| Q
  Q -->|Issue・認証・一覧・読み戻し要求| GH
  Q -->|既存なし / unlocked 時の投稿本文| GH
  GH -->|Issue・login・コメント・URL / エラー| Q
  Q -->|照合済み record・観測時 snapshot| W
  S3 -->|最新 snapshot| W
  W -->|verified record| S3
  Q -->|拒否・部分成功診断・既知 URL| M
  W -->|結果・既知 URL・競合 / 保存失敗| M
```

| データ | 原本・責務・信頼 |
| --- | --- |
| 投稿予定本文・token | finding の ID/harm/summary/locus/expected に基づく hash と body/target/agent に束縛された導出値。preview は保存しない。post が再計算し照合。 |
| 外部コメント | GitHub に保存される外部データ。post が条件付き作成する。既存候補は login・finding ID/hash で検索後、URL/内容/投稿者を再検証する。 |
| 観測時 snapshot | メモリ上の digest/deferred_to/status/disposition/handoff。store が lock 内で現在値と比較。 |
| HandoffRecord | カルテ finding 内に宛先・URL・content hash・検証日時・verified/invalid を保存。post 成功又は recheck により更新。コメントが存在しても record が保存済みとは限らない。 |

投稿応答不明・読み戻し失敗・保存失敗で外部コメントが残ることがあり、再実行は既存検索から行う。URL取得済みの場合の診断と無条件再投稿しない境界は [PFD P1-D1-06](pfd.md) を参照（E23〜E25、T16〜T20）。外部観測は lock 外、S3 の書戻しのみ lock 内。

## L1 — D0-F 是正記録・診断・status

```mermaid
flowchart LR
  F["是正担当"]
  ST["Stop hook"]
  M["主文脈・照会者"]
  S3[("S3 カルテ")]
  A[("active pointer")]
  G["呼出元 worktree Git"]
  DF["repo 内 diff-file"]
  FB["override 参照証拠"]
  P("D1-F-01 診断・類似検証")
  Q("D1-F-02 実測・Result 記録")
  C("D1-F-03 診断網羅・クローズ検査")
  V("D1-F-04 verdict・無進捗・飽和導出")
  F -->|ID・root cause・kind・targets・diagnosis| P
  A -->|Issue / round 補完| P
  S3 -->|finding・過去 Attempt / Result| P
  P -->|非飽和時 Attempt| S3
  P -->|結果・転換指令・診断| F
  F -->|Attempt・outcome・base 又は diff-file・note| Q
  A -->|Issue 補完| Q
  S3 -->|Attempt・既存 Result・finding| Q
  Q -->|base・diff 取得要求| G
  G -->|diff 又は失敗| Q
  DF -->|明示差分本文| Q
  Q -->|Result・touched| S3
  Q -->|結果・警告・診断| F
  ST -->|Issue / round| C
  F -->|check 要求| C
  A -->|指定省略時の補完| C
  S3 -->|finding・Attempt・Result・handoff| C
  FB -->|override 確認根拠| C
  C -->|網羅・未クローズ診断・終了コード| ST
  C -->|検査結果| F
  M -->|status 要求| V
  A -->|Issue 補完| V
  S3 -->|finding・Attempt・Result・handoff| V
  FB -->|override 確認根拠| V
  V -->|verdict・blocking 集合・stalled・saturated・escalate| M
```

| データ | 実体・更新主体 |
| --- | --- |
| Attempt | S3 の連番・round・finding_ids・root_cause・change_kind・targets・diagnosis。append のみが診断ブロックを追記。飽和拒否では非追記。 |
| Result | S3 の Attempt 参照・finding_ids・touched・outcome・note。close-attempt が既存 Result のない Attempt に追記、元 Attempt は変更しない。outcome はレビューの解消宣言とは別。 |
| diff/touched | repo 内 diff-file の入力又は呼出元 worktree の git diff。touched はファイル＋抽出したシンボルの導出集合で、Result へ保存され次回類似判定で使われる。台帳 root と diff 測定 root を混同しない。 |
| check / status | reader の導出結果のみ。check は当該 round 網羅と全 round クローズ、status は blocking/verdict と無進捗・飽和。override pending と handoff の参照条件を区別し、診断免除を clean と同一視しない。 |

| 上位／下位 | 対応 |
| --- | --- |
| D0-H → D1-H-03〜05（および既存01/02） | 要求・S3・GitHub・origin → token・外部投稿・検証状態・結果/診断。preview は非書込、post/recheck の保存責務は karte。 |
| D0-F → D1-F-01〜04 | 診断・差分・S3・pointer・override 根拠・検査要求 → diff 取得要求・Attempt/Result・表示/検査結果。D2 の Stop 後段は境界外。 |

根拠 E26〜E30・T21〜T26。各条件・例外は [PFD 是正記録](pfd.md) を参照。#750/#751 は将来の分割であり、この図の現行フローへ未合流コードを混ぜない。

## 判断・根拠・未確認

- **一次資料に基づく判断**：`distinct_from` の実在検査、未解消の不在を解消扱いしない K-05/K-06、保護モードの scope と disposition の扱いは `.ai/rationale/karte-module-split.md`「karte/ingest_review.py」を参照。原典にない判断日・代替案は推定しない。
- **実装事実**：reviewer の明示 `--round` は台帳最新と同値に限り、通常省略時は pointer + 1。非保護の従来経路は同 round を拒否、保護された従来経路は同 round を許すが既存 finding 更新を拒否する。`karte/ingest_review.py:24-69`、`karte/pointer_completion.py:67-80`。期待値・原本の一致検証は上記の例外に優先する。
- **実装事実**：`flock` は協調 CLI の writer を直列化するが、reader は無ロック。`karte/verb_boundary.py:24-68`、`karte/path_storage.py:20-34`、`tests/unit/test_karte_cli_lock_scope.py:35-63,85-116`。
- **未確認**：#838 全体の完了直前受入キュー・関連 merge の再照合（#889 は吸収済み）、是正後の独立再レビュー、通知・申し送りの全異常分岐と他 verb 全域、AC 境界の全テスト assertion。既読書込失敗・申し送り保存失敗・review round 原本保存後失敗の該当 assertion は未確認。静的照合のみで、テストは実行していない。
