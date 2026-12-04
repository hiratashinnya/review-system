# karte のレビュー取込 PFD

- 対象：#838 のうちレビュー取込・activate・decide・保存・復旧、通知 hook、申し送り再照合。他 verb の詳細は範囲外。
- 着手基準 main：`92a0f50d82bc8e6a3920a2af2b1c752605549902`。#889 吸収後の実装基準：`1ea7758bd84851c380b750d08fe42d56ec6f8eb1`。変更対象の証拠は [概要 E18〜E22/T09〜T15](README.md#根拠台帳)、変更されていない旧行範囲は着手基準。静的調査のみ、テストは実行していない。
- 上位は [Level 0](../level-0.md) の P0-06・P0-07・P0-10 と S3・S7（通知側）。既存の [取込契約](../../../../karte/README.md)、[分割・判断の経緯](../../../../.ai/rationale/karte-module-split.md) を再定義せず参照する。データは [DFD](dfd.md)。変更箇所は統合後 SHA、その他の旧根拠は着手基準 SHA を参照。
- #889 差分吸収照合：`1ea7758bd84851c380b750d08fe42d56ec6f8eb1`。全体の完了直前再照合・独立レビューは未完了。

## L0 — 上位境界の切出し

```mermaid
flowchart TD
  subgraph Main["主文脈"]
    A["期待値・必要な AC snapshot を設定する"]
    R["取込・再照合結果を受領する"]
    HC["申し送り再照合を要求する"]
    PI["1a/1b の原本を取り込む"]
    RH["render で履歴を照会する"]
  end
  subgraph Reviewer["独立レビュー担当"]
    B["phase 別の専用原本を新規保存する"]
    PR["2a/2b: pr-reviewer が取り込む"]
  end
  subgraph Karte["karte：P0-06"]
    P0["P0-06 期待値と原本を照合し取込・保存する"]
    NH["P0-07 対象 tool 実行後に通知を判断する"]
    HR["P0-10 申し送りを再照合する"]
  end
  GH["GitHub"]
  Owner["オーナー"]
  A --> B
  B -->|1a/1b| PI --> P0
  B -->|2a/2b| PR --> P0
  P0 --> R
  RH --> H0["P0-06: render で履歴を導出する"] --> R
  A --> P0
  P0 -.->|対象 tool 実行後の一例| NH
  NH -->|systemMessage がある場合に直送| Owner
  HC --> HR
  HR <--> GH
  HR --> R
```

通知は取込成功に限定されず、下記の対象 tool 呼出後に独立して起動し、モデルの出力を経ずオーナーのチャットへ届く。取込・再照合の結果を主文脈が受領する経路とは別である。申し送り再照合は別要求であり、取込の後続として自動実行されない（`karte_notify/hook.py:3-9`、`.ai/rationale/issue-pipeline.md`「karte 判定通知の配送と表示の実装」）。

## L1 — 入力・検証・反映・結果

```mermaid
flowchart TD
  subgraph M["主文脈"]
    P1_D1_01["P1-D1-01 期待値と最新 round を設定する"]
    ML["従来経路の入力を指定する"]
    MC["結果を確認し再依頼・回復する"]
    MP["1a/1b: 原本パスを受領し ingest-reviewer を実行する"]
  end
  subgraph U["レビュー担当"]
    U1["自身の専用 handoff を新規保存する"]
    U2["2a/2b: pr-reviewer が ingest-reviewer を実行する"]
  end
  subgraph Gate["Claude PreToolUse / phase_tool_gate"]
    GATE{"Write がロール固有の新規パスか"}
    DENY(["Write 拒否"])
  end
  subgraph K["karte CLI・共通取込"]
    P1_D1_02["P1-D1-02 入力と束縛を照合する"]
    P1_D1_03["P1-D1-03 指摘と再掲を検証する"]
    P1_D1_04["P1-D1-04 保存順序に従い取込を確定する"]
    Q{"検証・保存の結果"}
    O0(["0 完了"])
    O5(["5 取込済み・未完了"])
    O4(["4 拒否または保存失敗"])
  end
  P1_D1_01 --> GATE
  GATE -->|許可| U1
  GATE -->|拒否| DENY --> MC
  U1 -->|1a/1b| MP --> P1_D1_02
  U1 -->|2a/2b| U2 --> P1_D1_02
  ML --> P1_D1_02
  P1_D1_02 -->|受理| P1_D1_03
  P1_D1_02 -->|不一致・読取失敗| O4
  P1_D1_03 -->|受理| P1_D1_04
  P1_D1_03 -->|不正・旧非保護経路の再掲漏れ| O4
  P1_D1_04 --> Q
  Q -->|再掲漏れなし等| O0
  Q -->|対象の再掲漏れ| O5
  Q -->|書込等失敗| O4
  O0 --> MC
  O5 --> MC
  O4 --> MC
```

| ID・経路 | 実装事実・入力／出力 | 根拠（静的に確認したコード／テスト assertion） |
| --- | --- | --- |
| P1-D1-01 | `activate` はカルテ最新 round（なければ 0）を取り、期待値は全項目を束縛。implementation の通常経路は AC snapshot を要し、1a/1b/2a は finding-only（AC snapshot を拒否）、明示 legacy は別条件（E18）。期待値なし activate は待機解除／回復にも使う。 | `karte/owner_cli.py:17-60`、`karte/review_expectation.py:22-54`。`tests/unit/test_karte_reviewer_ingest.py:1320-1360` は期待値欠落・単回使用・不足拒否を assertion。 |
| P1-D1-02 | 取込 CLI は共有ロック内で pointer の Issue と次 round、主文脈の期待値、期待 producer 専用 handoff パス・ヘッダ、必要な AC snapshot を照合（E18/E19）。従来経路の report 読取はロック前、pointer はロック後も解決。待機中は別 Issue を含め主文脈経路を拒否。 | `karte/reviewer_cli.py:16-34`、`karte/verb_ingest_review.py:5-16`、`karte/review_expectation.py:57-96`、`karte/handoff_header.py:75-98`、`karte/handoff_path.py:15-29`。テスト `test_stale_or_foreign_envelope_is_rejected_without_writing` は不一致ごとに 4 と台帳不存在、`test_ingest_prepares_outside_lock_and_writes_inside` は読取時非保持・書込時保持を確認。 |
| P1-D1-03 | 構文・Summary・ID・再発番・`distinct_from`・既存未解消の再掲を検査。保護経路は owner 専権欄を除外し未再掲を引き継ぐ。非保護の従来経路は再掲漏れを拒否。 | `karte/ingest_review.py:24-77`、`karte/ingest_accept.py:10-64`、`karte/ingest_checks.py:9-54`、`karte/review_report.py:15-56`。判断の根拠は `.ai/rationale/karte-module-split.md` の K-05/K-06。 |
| 0 件レビュー | 1a/1b は期待 phase と reviewer 保護経路のもと、最終行の `<!-- plan-review-complete: no-findings -->` で0件を受理。finding・Review Summary との併用は拒否。2a は従来空本文拒否、2b 通常経路は凍結AC・Summary・完了マーカーを要求。要再掲 finding の欠落は引継ぎ5。 | E18/E20、T11/T12。旧 Summary 経路は `tests/unit/test_karte_review_summary.py` 参照。 |
| P1-D1-04 | Summary があるか PlanReview なら digest を計算し review 原文を保存・照合（E20）、receipt をメモリ上のカルテに設定。来歴 pending → reviewer scope 申告 → カルテ（receipt 含む） → 来歴 committed → pointer の順に保存。完了後 pointer の期待値は消費。全体トランザクションではない。 | `karte/ingest_review.py:81-92`、`karte/ingest_receipt.py:23-60`、`karte/scope_origin.py:10-24`。`tests/unit/test_karte_review_summary.py:63-77` は保存後の原文と receipt digest を照合する。 |
| 0 / 5 / 4 | 5 は保存成功後、過去に reviewer が申告し現在も是正対象の未解消 finding のみが欠落した場合。owner の deferred 等や主文脈追加の欠落は警告のみ。4 は例外・検証拒否で、保存到達点を区別する。 | `karte/ingest_notes.py:18-38`。`tests/unit/test_karte_reviewer_ingest.py:1543-1568` は 5・open 継続・round 2 保存・次回再掲で 0、deferred 欠落では 0 を assertion。 |

## L2 — P1-D1-03／04 の分岐と保存到達点

```mermaid
flowchart TD
  I(["L1 の照合済み report・既存状態"])
  subgraph K["karte：共有 writer lock 内"]
    V["P2-D1-01 report・ID・再掲を検証する"]
    C{"検証に通るか"}
    T["P2-D1-02 finding と owner 決定を反映する"]
    S{"Summary あり または PlanReview か"}
    W0["digest を計算し review 原本を保存・照合<br/>receipt をメモリに設定"]
    W1["来歴 pending を記録する"]
    W2["reviewer scope 原本を保存する"]
    W3["カルテを置換する<br/>該当する receipt・digest を永続化"]
    W4["来歴 committed を記録する"]
    W5["pointer を更新する"]
    E(["4 拒否・保存失敗"])
    Done(["0 または 5"])
  end
  I --> V
  V --> C
  C -->|拒否| E
  C -->|受理| T --> S
  S -->|あり| W0 --> W1
  S -->|なし| W1
  W1 --> W2 --> W3 --> W4 --> W5 --> Done
  W0 -->|失敗| E
  W1 -->|失敗| E
  W2 -->|失敗| E
  W3 -->|失敗| E
  W4 -->|失敗| E
  W5 -->|失敗| E
```

`W2` は policy に依存し、主文脈の非保護・追記専用では reviewer 宣言は書かない。保存前検証拒否でもロック用ディレクトリ／lock file は残り得る。Summary または PlanReview 原本保存後の後続失敗では原本も残り得る。

| 到達点・失敗 | 残る状態と回復 | 根拠・テスト |
| --- | --- | --- |
| `W0` より前 | カルテ、scope、pointer は未更新。入力を訂正し再要求。AC snapshot は activate 時に既に stage され得る。 | `karte/owner_cli.py:35-50`、`karte/ingest_review.py:51-79`。 |
| `W0` の原本保存後〜`W3` 失敗 | Summary 付きまたは PlanReview 原本は残り得るが digest・receipt はメモリ上のみでカルテに永続化されない。保存後照合自体の失敗でも原本は残り得る。同一 round の異なる原本は拒否される。`W2` 後なら scope 申告と pending も残り得て、カルテと pointer は未更新。 | `karte/ingest_receipt.py:45-59`、`karte/ingest_review.py:84-90`。`tests/unit/test_karte_reviewer_ingest.py:1460-1482` は scope 原本の残存・同入力の再試行を検証し、review round 原本の失敗窓そのものは検証していない。 |
| `W3` 後 `W4` 失敗 | カルテ保存済みだが来歴は未確定で出所 unknown。再取込ではなく `render` で確認し `activate` で pointer 回復。 | `karte/scope_origin.py:17-36`、`tests/unit/test_karte_scope_origin.py:70-84` は保存済み・unknown・同 round 再取込拒否・activate 成功を検証。 |
| `W4` 後 `W5` 失敗 | カルテと来歴は確定、pointer は未更新。保存済み round を確認して activate。 | `karte/ingest_review.py:88-93`、`karte/README.md`「進行ポインタの書込みが台帳より後に失敗した窓」。実測は未実施。 |
| `decide --scope` | owner 印を先に保存、カルテ書込が失敗すると印は残る。再 decide または後続 ingest で再反映。印自体の失敗ならカルテを書かない。 | `karte/owner_cli.py:66-91`、`tests/unit/test_karte_owner_failure_order.py:16-35` は印失敗時に `write_karte` 未呼出を assertion。 |

## L1 — P0-06 履歴表示（P1-D1-05）

```mermaid
flowchart TD
  subgraph M["主文脈・照会者"]
    R["render を要求する"]
    O["通常表示・履歴・診断を受け取る"]
  end
  subgraph K["karte（読取）"]
    C["カルテと round receipt を読む"]
    Has{"未処理 receipt あり"}
    F{"source あり・AC source なし"}
    H["原本を読み digest を照合する"]
    D{"読取・digest は正常か"}
    P{"header が plan-reviewer か"}
    E["owner 専権欄を除外し evidence を導出する"]
    N{"new と初出 ID 候補数が一致するか"}
    Y["seq 順の ID で表示する"]
    X["ID 未確定として表示する"]
    S["次の receipt へ進む"]
    W["読取・digest 診断を追加する"]
  end
  R --> C --> Has
  Has -->|あり| F
  Has -->|なし| O
  F -->|いいえ| S
  F -->|はい| H --> D
  D -->|いいえ| W --> S
  D -->|はい| P
  P -->|いいえ・header 拒否| S
  P -->|はい| E --> N
  N -->|はい| Y --> S
  N -->|いいえ| X --> S
  S --> Has
```

E21・T09/T13。表示は read-only の導出であり、receipt や finding を更新せず AC の充足を証明しない。ID候補数の不一致は誤対応を避けるが候補数一致時の全条件まで証明するものではない。読取・digest の異常表示と ID未確定の専用 assertion は未確認。#310 の工程完了 hook は #889 で未変更。

## L1 — P0-07 通知 hook

```mermaid
flowchart TD
  E["PostToolUse: 対象 tool の呼出入力"]
  T{"対象コマンドを検出"}
  ST["main worktree と既読パスを解決し status を取得"]
  RD["S7 既読を読み通知と次の既読を決定"]
  WR["S7 既読を更新"]
  MSG(["systemMessage をオーナーへ直送"])
  NIL(["標準出力なし"])
  E --> T
  T -->|対象| ST -->|status・Issue 有効| RD --> WR
  T -->|対象外・不正入力| NIL
  ST -->|解決・status 失敗| NIL
  ST -->|既読パス解決失敗| NIL
  WR -->|通知あり、書込成功または失敗| MSG
  WR -->|通知なし、書込成功または失敗| NIL
```

`Bash`・`ctx_execute`・`ctx_batch_execute` の入力から `python[3] -m karte` の `ingest-reviewer` / `ingest-review` / `decide` / `close-attempt` または対象 Codex reviewer wrapper を検出する。tool の成功／失敗は判定しない。複数候補は最初の一致のみ。`--issue` が取れなければ status が pointer を使う。status 非 0・起動失敗・30 秒 timeout・不正 JSON、Issue 不明、root／既読パス解決失敗は通知を出さず stderr に診断し 0 を返す。対象外・不正 payload は無出力で 0。

既読の欠落・破損は初回扱い。初回、open、初めての resolved、verdict／escalate 変化、継続する escalate は通知し、既読 resolved のみで変化がなければ無出力。通知の有無にかかわらず既読を**出力前に**保存する。保存失敗は stderr に記録し通知判定は継続するため、通知ありなら出力し次回重複し得る。保存成功後に出力が失敗する窓は原子的な配信保証ではない。根拠：`karte_notify/hook.py:63-166`、`karte_notify/trigger.py:14-67`、`karte_notify/notify.py:102-117,138-196`。`tests/unit/test_karte_notify.py:450-504,575-606,621-661`、`tests/unit/test_karte_notify_fail_open.py:150-212` の assertion を静的照合。既読書込失敗時の通知はコードで確認、該当 assertion は未確認。

## L1 — P0-10 申し送り再照合

```mermaid
flowchart TD
  REQ["主文脈: handoff-recheck 要求"]
  LOAD["S3 から指定 finding または申し送り全件を取得"]
  OBS["ロック外で GitHub Issue・コメント等を観測・照合"]
  STORE["writer lock 内で S3 を再読込・競合確認し書戻す"]
  OUT(["各 finding の結果・終了コード"])
  REQ --> LOAD
  LOAD -->|記録あり| OBS
  LOAD -->|記録なし| OUT
  OBS -->|整合: verified と時刻| STORE
  OBS -->|観測失敗・不一致: invalid| STORE
  STORE -->|保存成功・競合・保存失敗| OUT
```

origin・宛先の一致、open Issue、記録 URL、現在のログイン、コメントの投稿者・ブロック・hash を確認。観測中は lock を保持せず、書戻し前に finding の digest・宛先・status・disposition・handoff の snapshot を再照合する。競合や保存失敗なら新結果は保存されず、旧状態が残り得る。観測失敗後も `invalid` 保存を試みるが、保存失敗なら invalid は保証されない。複数件は各件処理を継続し、1件でも失敗なら 4、全件成功なら 0。読込等の事前失敗は verb 境界で診断する。`karte/verb_handoff_recheck.py:13-50`、`karte/finding_handoff_store.py:9-27`、`tests/unit/test_karte_finding_handoff_verbs_recheck.py:8-55`、`tests/unit/test_karte_finding_handoff_safety_contract.py:31-35` を静的照合。保存失敗の assertion は未確認。

## レベル対応・境界

| 上位 | 下位 | 入出力・失敗時の責任 |
| --- | --- | --- |
| P0-06 | P1-D1-01〜04 | 主文脈の期待値、reviewer 原本／従来 report、既存状態 → 更新状態・終了コード。取込実行は `karte`、原本作成と回復判断は各呼出元。 |
| P1-D1-03／04 | P2-D1-01／02・W0〜W5 | 検証対象と既存状態 → 更新済みの状態・0/5 または到達点別の 4。全段を rollback する処理はない。 |
| P0-06（履歴表示） | P1-D1-05 | カルテ receipt・round 原本 → 読取結果と履歴・診断。状態更新なし。 |
| P0-07 | L1 通知 hook | tool 呼出・S3 status・S7 既読 → S7 更新と通知または無出力。 |
| P0-10 | L1 申し送り再照合 | 主文脈の要求・S3・GitHub 観測 → S3 の verified／invalid または保存拒否・診断。 |

排他は `karte/path_storage.py:20-34` の単一 `.writer.lock` への `flock(LOCK_EX)`。全 verb は `karte/verb_boundary.py:24-68` で locked を明示、reader は無ロック。これは協調する CLI writer の直列化であり、非協調書込への排他や複数ファイルの atomicity は保証しない。`tests/unit/test_karte_cli_lock_scope.py:35-63,85-116` は writer 内書込、reader 無ロック、二番目の writer が解放まで待つことを assertion。実測は未実施。
