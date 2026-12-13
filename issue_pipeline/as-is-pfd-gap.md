# Issue #895 補強調査：issue-pipeline の as-is PFD と to-be 工程遷移の GAP 分析

作成：Claude Code (AI)（general-purpose、read-only 調査）。日付 2026-12-08。
是正：Claude Code (AI)（是正担当・別文脈）が独立レビュー `tmp/issue-895/pfd-gap-review-r1.md` の finding 12件を一括処置（診断と変更要約は `tmp/issue-895/pfd-gap-fix-r1.md`）。
是正 round 2：Claude Code (AI)（是正担当・作成者／各レビュー担当／前回是正担当と別文脈）が再レビュー `tmp/issue-895/pfd-gap-review-r2.md` の finding 7件（F-13〜F-19）を一括処置（診断・副作用事前検証・参照整合の自己照合は `tmp/issue-895/pfd-gap-fix-r2.md`）。
是正 round 3：Claude Code (AI)（是正担当・作成者／各レビュー担当／前回までの是正担当と別文脈）が再レビュー `tmp/issue-895/pfd-gap-review-r3.md` の finding 4件（F-20〜F-23）と、同型の全文探索で見つけた7件（拒否辺の行き先・回収と解放の語の取り違え）を一括処置（`tmp/issue-895/pfd-gap-fix-r3.md`）。
基準：作業ツリー HEAD = origin/main `b24c5035`（ローカル `main` ref は使っていない）。Issue は `gh` で当日取得。
**凍結版（2026-12-09 凍結。r4 残件は末尾節「10. 既知の残件（r4）」を参照し、本文と食い違う箇所は末尾節を優先する）**。
本書は #895 の調査工程の補強であり、**再設計の解決策（台帳構造・関数・データ形式・方式選定）は書かない**。
編集・commit・Issue 変更はしていない（本ファイルの作成・是正を除く）。

## 0. 方法・証拠区分・既存成果との関係

- 方法：`.ai/skills/architecture-recovery/SKILL.md` に従う。各主張に次の区分を付ける。
  - **[実装]** 固定 SHA のコード・設定を静的に読んで確認した挙動（実行はしていない）。
  - **[文書]** 契約文書（SKILL・agents・troubleshooting）の規定。
  - **[一次]** オーナー決定・FBK・Issue コメントの決定記録など一次資料に基づく判断。
  - **[実測(他)]** 他 Issue に記録された実測（#859・#868・#607・#655・#519 等。本書では再現していない）。
  - **[推定]** 根拠はあるが到達性・発火条件を確定できない。**[不明]** 未取得・未確認。
- 既存成果の再利用と重複：
  - `docs/tools/architecture-discovery/level-0.md` に P0（開発作業全体）の Level 0 PFD がある。本書はその P0-02（起動前照合）〜P0-05（Stop・回収・解放）と是正ループを Level 1 相当に細分したもので、**Level 0 と矛盾する点は見つけていない**。重複は粗粒度の前進経路のみ。
  - `docs/tools/architecture-discovery/README.md:40-41` は D2（#839：issue_start・issue_envelope）と D3（#840：gitgate・branch_source）の PFD/DFD を「**未整備**」としている。#839・#840 は open で、成果ファイルは HEAD に無い。したがって本書の Level 1 は重複しない。ただし本書は #895 用の遷移 GAP 分析であって F0 規約の `pfd.md`/`dfd.md` ではない（DFD・補助依存図・ADR 判定・独立レビュー・ドリフト再照合は行っていない）。#839/#840 着手時の入力として使える。
  - 既存の調査 `tmp/issue-895/investigation-report.md`（以下「調査」）の N1〜N8・クラスタ A〜E を前提に、遷移単位へ展開した。
- 用語：「書込 role」＝ac-designer／change-planner／test-writer／issue-implementer／issue-fixer（`issue_start/gated_roles.py:28-30`）。「read-only role」＝issue-investigator／plan-reviewer／pr-reviewer／adviser（`issue_start/managed-entrypoints-v2.json` の `readonly` 区分）。`gated_roles.py:31` の READ_ONLY_ROLES は finding-triager も含む（phase_tool_gate の編集拒否と Task 発行拒否の対象）が、finding-triager は未実装（`.ai/skills/issue-pipeline/SKILL.md:289`、#691）で manifest の `readonly` 区分に無いため、issue_start の区分判定では unmanaged になる [実装]。

## 1. 責任主体と gate の区分（as-is の構造）

| 責任主体 | 担う処理 | 主な根拠 |
|---|---|---|
| オーナー | 処置順・plan/split・disposition・STOP 判断・手動 merge | `.ai/skills/issue-pipeline/SKILL.md:7-10,321-331` [文書] |
| 主文脈 | dispatch の組立（marker・binding・approval・承認済み `source_changes`）、前作者の回収確認、検査作業面の detach、karte activate／ingest、残留の回収・解消（collect／forget／release --force-uncollected：troubleshooting `:19-21`）、Project Status、pr_merge_gate report | 同 SKILL `:81,85-96,255-260,290-316,327-328`、`.claude/skills/issue-pipeline/SKILL.md:41-117,133` [文書] |
| 書込 role | isolated worktree で new-branch／adopt-branch、成果物 commit/push、handoff（完了 receipt）Write | `.ai/agents/creation-stage-contract.md:31-34`、`.claude/skills/issue-pipeline/SKILL.md:77-82` [文書] |
| read-only role | 共有作業面で審査。plan-reviewer・pr-reviewer は専用 handoff への新規 Write（他の直接編集は拒否）、pr-reviewer は `ingest-reviewer` | `creation-stage-contract.md:64`、`.ai/skills/issue-pipeline/SKILL.md:81`、`issue_start/phase_tool_gate.py:11,64-66` [文書]＋[実装]。`.claude/skills/issue-pipeline/SKILL.md:64-66` は「直接Write も拒否し、呼び出し元の capture 経路を使う」と逆を書く（D-9） |
| issue_start（PreToolUse `Task\|Agent`） | ①payload の parse と区分判定・束縛検証（呼び出し元が gated role なら拒否、readonly→isolation_only→managed の順に marker・binding・phase target・継続検査）→②**残留検査（全 dispatch）**→③readonly・unmanaged は証跡だけ書いて許可、isolation_only は**ここで台帳起票**して許可→④managed だけ blocker 判定→⑤managed の ALLOW 時に台帳起票 | `.claude/settings.json:32-40`、`issue_start/hook_execution.py:36-77`、`hook_early.py:27-69`、`hook.py:57-58`、`gate_dispatch.py:41-97` [実装] |
| issue_start（SubagentStart/Stop） | Start で台帳 bind（open→running）。Stop で fixer の karte check block、自分の handoff があれば running→stopped→collect-worktree、無ければ `running` 保留。束縛前停止・`worktree_path` 未束縛・handoff の一意決定不能・collect 失敗は `stale` へ落とす | `.claude/settings.json:58-90`、`issue_start/subagent_hooks.py:357-425,780-864` [実装] |
| phase_tool_gate（PreToolUse `Write\|Edit\|NotebookEdit`） | READ_ONLY_ROLES の直接編集を拒否。plan-reviewer・pr-reviewer の `tmp/_handoff/<role>--<key>.md` への新規 Write だけ許す（root は main worktree root 基準） | `.claude/settings.json:42-55`、`issue_start/phase_tool_gate.py:11,29-66` [実装] |
| agent-command-gate（PreToolUse `Bash`・ctx 実行系） | role 別の shell 許可、merge 系の拒否 | `.claude/settings.json:14-31` [実装] |
| karte_stop_once（PreToolUse `*`／PostToolUse `Bash`・ctx） | karte の取り込み・status 等の成功結果から STOP 理由を判定すると、強い STOP 指示を注入し、同じセッションの次のツール呼び出しを1回 deny する。fail-open・セッション単位・捕捉範囲外あり。持続的な fail-close はしない（#513 の先行試行、#867 closed、PR #862 で実機検証） | `.claude/settings.json:4-12,103-111`、`karte_stop_once/README.md` [実装]＋[実測(他)] |
| karte inject／notify | SubagentStart（issue-fixer）で karte render を注入。PostToolUse で karte の escalate 等を通知 | `.claude/settings.json:59-68,123-131` [実装] |
| gitgate | new-branch／adopt-branch／collect-worktree／worktree-release／worktree-forget／sweep | `gitgate/cli.py:26-60`、`gitgate/adopt_local.py`、`gitgate/adopt_remote.py`、`gitgate/adopt_checkout.py:14-16`、`gitgate/worktree_collect_target.py:42` [実装] |
| rate-limit watcher | StopFailure（`rate_limit`）で起動し、復帰後に sweep（released／stale／kept） | `.claude/settings.json:144-155`（`on-rate-limit.sh`）、`.ai/troubleshooting/issue-pipeline.md` [実装]＋[文書] |
| SessionStart の解放 | `release_pending` の掃除だけ | `.claude/settings.json:207-215`、`issue_start/session_start.py:1-25` [実装] |
| karte | activate（期待値）、ingest-reviewer／ingest-review、decide、status／check | SKILL `:81,290-316` [文書]、`karte/handoff_path.py:12-29` [実装] |
| GitHub | remote branch exact OID、PR、Issue（blocker 判定の入力） | `issue_start/author_continuation.py:49-54`、`issue_start/gate_evaluate.py:29-33` [実装] |
| Claude Code ハーネス | isolated worktree の作成・**無変更停止時の自動削除**、SendMessage 再開、background 完了による**自動再開** | #868・#875 本文の #859 実測 [実測(他)] |

gate の区分（`issue_start/managed-entrypoints-v2.json`）[実装]。**残留検査（`gate_residue.py`：RESIDUE＝`stale`／`stopped`／`collected` の entry、UNCLAIMED＝どの `running`／`stopped`／`release_pending` の entry にも紐づかない `agent-*` worktree）は、区分を問わず parse の後に全 dispatch へ掛かる**（`hook_execution.py:41-44`、`gate_residue.py:22-28`）。同じ検査は、台帳が読めない・壊れている（掃引・再試行・集計の例外を含む）ときも `ISSUE_START_WORKTREE_LEDGER_ERROR` で全 dispatch を止める（fail-close、`gate_residue.py:49,60-74`）。
UNCLAIMED の判定に使う claimed 集合は `worktree_ledger.residue_report` の `running｜stopped｜release_pending`（`worktree_ledger.py:784,788`。release_pending は削除待ちの正当な占有：`:742-747`、Issue #464）で、`sweep_orphans` の対象 `CLAIMED_STATUSES`＝running／stopped（`:748`）とは別の集合である [実装]。コード内の注記はこれと食い違う：`gate_residue.py:46-48` の docstring 表は「running / stopped のどれにも紐づかない」、`residue_report` の docstring（`worktree_ledger.py:765-766`）は「`CLAIMED_STATUSES` のどのエントリにも紐づかない」と書き、どちらも release_pending を落としている（`gate_residue.py` の docstring は open も unclaimed 扱いしないと書くが、claimed 集合に open は無い）。コード内の注記の食い違いで、契約文書の食い違い（§4.1 D 表・RC14）には含めない。

| 区分 | role | 束縛 marker | 主な検査 |
|---|---|---|---|
| managed | ac-designer | `ISSUE_START_BINDING_V1`＋`ISSUE_PHASE_INPUT_V1` | phase 入力（初回 input binding の検査と未追跡 source の拒否：`artifact_binding.py:44,52-54`）、**初回 base 束縛のみ**（`gate_dispatch.py:95-96` が `validate_phase_target(..., initial=True)` 固定）、残留検査、その後に blocker 判定（GitHub API） |
| isolation_only | change-planner／test-writer／issue-implementer | `ISSUE_PHASE_BINDING_V1`＋`ISSUE_PHASE_INPUT_V1`＋`ISSUE_PHASE_PREDECESSOR_V1` | phase 入力・review receipt（`gate_isolation_dispatch.py:38-39`→`phase_dispatch.py:23-74`）。その中で**成果物 binding の source snapshot 検査**（snapshot_oid から HEAD への差分が承認済み `source_changes` か canonical TOML 成果物に限られ、未追跡 source が無いこと：`phase_dispatch.py:34`→`artifact_binding.py:44,65-66`→`source_snapshot.py:37-60`）と、test-writer・issue-implementer の approval と TestDesign receipt の `work_unit` 束縛（`phase_dispatch.py:38-47`、`phase_review_receipts.py:47-50`）。非初回の detach／branch 非保持、**継続検査**（`gate_isolation_dispatch.py:51-53`）、残留検査。台帳起票は `hook_early.py:62-66` |
| isolation_only | issue-fixer | `ISSUE_FIX_BINDING_V1` | 形状・isolation・marker と残留検査。phase binding を持たないので snapshot 検査は通らない。**継続検査は対象外**（`author_continuation.py:21-22` の早期 return） |
| readonly | issue-investigator／plan-reviewer／pr-reviewer／adviser | `ISSUE_PHASE_INPUT_V1`（pr-reviewer は旧 policy 用 `ISSUE_PR_REREVIEW_V1` も） | phase 入力・review receipt（plan-reviewer・pr-reviewer の成果物 binding は source snapshot 検査を含む。adviser は相談 binding：`artifact_binding.py:45-51`）、pr-reviewer の必須 receipt は 1a/1b、2b の PR レビューでは 2a も（`phase_dispatch.py:55-58`）。**工程の継続検査には台帳を使わず、起票もしない**（`readonly_phase_dispatch.py:13-37`、`hook_early.py:27-33`）。**ただし残留検査（全 dispatch）と旧 policy 再レビュー入力（`pr_rereview.py:31-41` が台帳の最新 fixer entry を検査）では台帳を読む** |
| unmanaged | 上記以外（general-purpose 等、未実装の finding-triager を含む） | なし | **残留検査だけは掛かる**（`hook_execution.py:41-44` のコメント「managed / unmanaged を問わず全 dispatch を fail-close」） |

## 2. as-is PFD

凡例：実線＝通る、点線 `-.->`＝拒否または迂回、`✕`＝gate／契約が拒否、`△`＝gate は通るが契約外／後段を壊す、`？`＝契約未定義。ラベルの `F#`／`R#`／`S#` は §3 の遷移 ID。各判定ノードの出辺には遷移 ID を付け、§3 の結論と1対1にする。

### 2.1 前進経路（正常系）と dispatch gate

```mermaid
flowchart TB
  subgraph OWN["オーナー"]
    O1["処置順・着手を承認"]
    O2["plan/split を承認"]
    O3["PR を手動 merge"]
  end
  subgraph MAIN["主文脈"]
    M0["AC 点検記録を照合"]
    MI["必要時: investigation / adviser を dispatch（F0/Fa）"]
    M1["1a dispatch を組み立てる"]
    M2["前作者の handoff・push・released を確認"]
    M3["検査作業面を expected_oid へ detach し後続 dispatch を組み立てる"]
    M4["karte activate で期待値を記録しレビューを dispatch"]
    M5["plan-review を ingest-reviewer で取り込む"]
    M6["pr_merge_gate report を提示して STOP"]
    MR["残留の解消（S17 RESIDUE: collect / forget、孤児の UNCLAIMED: release --force-uncollected。S12 の live な台帳外 agent は解放対象外）"]
    MS["STOP してオーナーへ報告（回復手順が文書に無い拒否）"]
  end
  subgraph GATE["issue_start PreToolUse Task/Agent（全 dispatch がこの順で通る）"]
    G1p{"① parse: 区分判定と束縛検証（binding・source snapshot・receipt・phase target・継続検査）"}
    G0{"② 残留検査: RESIDUE / UNCLAIMED が無く台帳が読めるか（全 dispatch）"}
    G4i["③ isolation_only: 台帳起票（hook_early）"]
    G3a["③ readonly / unmanaged: 起票せず許可"]
    G1b{"④ managed のみ: blocker 判定"}
    G4m["⑤ managed: ALLOW 後に台帳起票"]
  end
  subgraph ROLE["書込 role（isolated worktree）"]
    A1["ac-designer: new-branch・VD を commit/push"]
    A2["change-planner: adopt-branch・CP/ADR を commit/push"]
    A3["test-writer: adopt-branch・UT-TD/TC Red を commit/push"]
    A4["issue-implementer: adopt-branch・Green 化・draft PR"]
  end
  subgraph REV["read-only role（共有作業面）"]
    V0["issue-investigator / adviser"]
    V1["plan-reviewer: 1a/1b 審査・専用 handoff Write"]
    V2["pr-reviewer: 2a/2b 審査・handoff Write・ingest-reviewer"]
  end
  subgraph HK["SubagentStart/Stop と gitgate"]
    H1["SubagentStart: 台帳 bind open→running"]
    H2{"SubagentStop: 自分の handoff があるか"}
    H3["collect-worktree: handoff 退避→released→worktree 削除"]
    H4["running のまま保留"]
  end
  subgraph KAR["karte"]
    K1["round 連番で取り込み・verdict"]
  end
  subgraph GH["GitHub"]
    GH1["remote branch exact OID"]
    GH2["draft PR"]
  end

  O1 --> M0
  M0 -->|"F0/Fa（必要時）"| MI --> G1p
  M0 -->|"F1"| M1 --> G1p
  M2 -->|"F2/F4/F6/F8"| M4 --> G1p
  K1 -->|"clean F3/F7"| M3 --> G1p
  K1 -->|"1b clean"| O2 -->|"F5"| M3
  G1p -.->|"✕ 後続作者の PHASE_TARGET（作業面が branch を掴む等）: 作業面を直して出し直す"| M3
  G1p -.->|"✕ CONTINUATION / PHASE_BINDING: 前作者の回収・入力を確かめ直す"| M2
  G1p -->|"束縛 OK"| G0
  G0 -.->|"✕ RESIDUE（S17）/ UNCLAIMED（S12）"| MR
  G0 -.->|"✕ LEDGER_ERROR（S17）"| MS
  G0 -->|"isolation_only F3/F5/F7"| G4i
  G0 -->|"readonly / unmanaged F0/Fa/F2/F4/F6/F8"| G3a
  G0 -->|"managed F1"| G1b -->|"ALLOW"| G4m --> A1
  G4i --> A2
  G4i --> A3
  G4i --> A4
  G3a --> V0
  G3a --> V1
  G3a --> V2
  A1 --> H1
  A1 --> GH1
  A1 --> H2
  H2 -->|"あり"| H3 --> M2
  H2 -->|"なし"| H4
  V1 --> M5 --> K1
  V2 --> K1
  A4 --> GH2
  K1 -->|"2b clean F9"| M6 --> O3
```

根拠の要点：

- 全 dispatch は ①parse（`hook_execution.py:40`、`gate_dispatch.py:35-97`）→②残留検査（`:41-44`）→③early return（`:45-57`、`hook_early.py:27-69`）→④managed だけ blocker 判定（`:59`）→⑤managed の起票（`:65-75`）の順に通る [実装]。
- F1（1a）は managed：初回束縛 `gate_dispatch.py:95-96`→`phase_target_binding.py:19-35`（target の expected_oid＝`base_oid`（`:19-22`）、承認の inspected OID（＝dispatch 作業面の HEAD、`phase_dispatch.py:29,74`）と base_oid の照合（`:23-24`）、origin のリポジトリと HEAD の照合（`:29-31`）、snapshot_oid と `base_ref` の解決値の照合（`:32-35`））、blocker 判定 `gate_evaluate.py:29-65` [実装]。
- F3/F5/F7 は isolation_only：`gate_isolation_dispatch.py:38-53`。必須 review `phase_dispatch.py:11-15`（change-planner←1a、test-writer←1a/1b、implementer←1a/1b/2a）。成果物 binding の source snapshot 検査 `phase_dispatch.py:34`→`artifact_binding.py:65-66`。継続検査 `author_continuation.py:12-13,29-54`。非初回は detach と branch 非保持 `phase_target_binding.py:36-38,43-71` [実装]。
- read-only は台帳に起票しない（`hook_early.py:27-33` が READ_ONLY_PHASE を返して終わる）ので、レビューを挟んでも**最新 owner は前の書込 role のまま**。これが F3/F5/F7 が通る理由 [実装]。ただし read-only も残留検査は受ける。
- 起票は2経路：managed は `hook_execution.py:65-75`→`record_open_entry`、isolation_only は `hook_early.py:62-66`→`record_isolation_only_entry`（結線は `hook.py:57-58`）。どちらも fail-open で、ALLOW 時に無条件に起票する [実装]。
- SubagentStop の自動回収と worktree 削除：`subagent_hooks.py:828-864`、`.ai/troubleshooting/issue-pipeline.md:81` [実装・文書]。
- 拒否辺の行き先（前進経路）：後続作者の `PHASE_TARGET_INVALID` は主文脈が作業面を detach し直して同じ dispatch を出し直す（`.ai/troubleshooting/issue-pipeline.md:43-51`）ので M3 へ向けた。F1（managed）の PHASE_TARGET の処置は文書に無い。CONTINUATION・PHASE_BINDING の前進経路での処置は前作者の回収確認（troubleshooting `:5-15`）として M2 へ向けた [推定]。手戻り・再開の遷移に固有の拒否は §2.2・§2.3 に描く。
- 残留検査の拒否の行き先：RESIDUE は `collect-worktree`（回収不能なら `worktree-forget`）、孤児の UNCLAIMED は `worktree-release --force-uncollected` で主文脈が解消する（troubleshooting `:19-21,90`、deny 文言 `gate_residue.py:76-90`）。手動解放は live の dispatch が所有する worktree を対象にしない（troubleshooting `:23`）ので、S12（台帳外の agent が実行中）は解放で解消できない。LEDGER_ERROR は「台帳を直すまで通さない」（`.claude/hooks/README.md:766`）が台帳の直接編集は禁止（troubleshooting `:21,77`）で、回復手順はどの文書にも無い。規定上は STOP してオーナーへ報告する（MS）[文書：規定なし]。

### 2.2 手戻り（レビュー→是正→再レビュー、上流への差し戻し）

```mermaid
flowchart TB
  subgraph MAIN["主文脈"]
    D1{"1a レビュー要是正"}
    D2{"1b レビュー要是正"}
    D3{"2a レビュー要是正"}
    D4{"2b レビュー要是正"}
    D5{"implementer が計画外で STOP"}
    W["運用上の迂回: 新 branch -rN 作り直し（#655）または general-purpose 代行（#607・FBK-20261208）"]
  end
  subgraph GATE["issue_start（各判定の前に残留検査を通る）"]
    X1R1{"R1 managed 初回束縛: 作業面 HEAD（inspected OID）=base_oid（phase_target_binding :23-24）"}
    X1R5{"R5 managed 初回束縛: 作業面 HEAD（inspected OID）=base_oid（phase_target_binding :23-24）"}
    XFR2{"R2 fixer: 形状のみ"}
    XFR7{"R7 fixer: 形状のみ"}
    XFR8{"R8 fixer: 形状のみ"}
    XC2b{"R2 の後の 1b 継続検査: 最新 owner=fixer"}
    XC4{"R4 継続検査: 最新 owner=自分・非上限 receipt"}
    XC6{"R6 継続検査: 最新 owner=自分・非上限 receipt"}
    XC7{"R7 の後の 2b 継続検査: 最新 owner=fixer"}
    XC5p{"R5' 継続検査: 1a 再著作が代行だと最新 owner 不一致"}
    XC10{"R10 継続検査: change-planner の直前 role は ac-designer"}
    XC11{"R11 継続検査: test-writer の直前 role は change-planner"}
    X4{"R9/R12 readonly: 継続検査なし（残留検査・snapshot 検査は受ける）"}
  end
  subgraph ROLE["書込 role"]
    FX["issue-fixer 是正"]
  end
  subgraph REV["read-only role"]
    PR["pr-reviewer 再レビュー"]
  end

  D1 -->|"R1"| X1R1 -.->|"✕ R1 PHASE_TARGET_INVALID"| W
  D1 -->|"R2"| XFR2 -->|"△ R2 通るが契約外（fixer は PR 前提）"| FX
  XFR2 -.->|"R2 の後"| XC2b -.->|"✕ R2 後段の 1b を拒否"| W
  D2 -->|"R4"| XC4 -.->|"✕ R4"| W
  D2 -->|"R5"| X1R5 -.->|"✕ R5 PHASE_TARGET_INVALID"| W
  X1R5 -.->|"R5 を代行で通した後"| XC5p -.->|"✕ R5'"| W
  D3 -->|"R6"| XC6 -.->|"✕ R6"| W
  D3 -->|"R7"| XFR7 -->|"△ R7 通るが契約外（2a 時点で PR なし）"| FX
  XFR7 -.->|"R7 の後"| XC7 -.->|"✕ R7 後段の 2b を拒否"| W
  D4 -->|"R8"| XFR8 -->|"R8 ALLOW（設計どおり）"| FX
  FX -->|"R9"| X4 -->|"R9 ALLOW（承認集合を取り直した場合）"| PR
  PR -->|"R12 再 round"| D4
  D5 -->|"R10 1b へ"| XC10 -.->|"✕ R10"| W
  D5 -->|"R11 2a へ"| XC11 -.->|"✕ R11"| W
```

拒否辺の行き先 W は、gate の拒否の後の運用上の迂回を表す。迂回の実績を §3.2 に記録しているのは R1（新 branch `-rN`・代行）と R4（代行）で、D-7 は R1・R4・R6・R7・F10 を代行の運用に挙げる。R2（後段の 1b）・R5・R5'・R10・R11 は gate の拒否までを確認しており、拒否の後の迂回は記録が無い。これらは `FBK-20261208-壊れたゲートは儀式なしで迂回する`（壊れた gate は代行で迂回する一般規定）が適用される運用と見て W へ向けた [推定]。

### 2.3 中断・再開

```mermaid
flowchart TB
  subgraph ROLE["書込 role（5 role 共通）"]
    S0["作業中"]
    SL1["Codex 実行者が上限: codex-limit receipt を書いて STOP"]
    SL2["Claude role 自身が上限で停止（handoff 未作成）— 書込5 role 共通"]
    SN["通常 STOP / 権限外操作 STOP（削除・baseline）"]
    SF["adopt-branch 失敗"]
  end
  subgraph RO["read-only role"]
    RL["Claude / Codex 上限で停止（S19）"]
    RR["再 dispatch 後の審査（台帳外・継続検査なし）"]
  end
  subgraph HK["SubagentStop（collect-worktree を起動）・rate-limit watcher"]
    Q1h{"自分の handoff があるか"}
    Q2["collect→released→worktree 削除"]
    Q3["running のまま保留（collect は WORKTREE_LIVE）"]
    Q4["rate-limit watcher の掃引: running→stopped→回収・解放／stale／kept"]
    Q5["stale へ落とす経路: SubagentStop の失敗系（ENTRY_UNBOUND・HANDOFF_AMBIGUOUS・WORKTREE_UNKNOWN・COLLECT_FAILED 等）、watcher の掃引、残留検査時の sweep_orphans、release_pending 削除の再試行失敗の昇格"]
  end
  subgraph CC["Claude Code ハーネス"]
    C1["SendMessage 再開（issue_start の束縛なし。PreToolUse * の karte_stop_once は掛かる）"]
    C2["background 完了で自動再開（PreToolUse を通らない）"]
    C3["無変更停止の worktree を自動削除"]
  end
  subgraph MAIN["主文脈"]
    N1{"STOP 種別"}
    N2["claude-limit receipt を書き collect（stopped/stale のみ）"]
    N3["オーナーへ打ち上げ・判断"]
    N4["主文脈が対象 branch で削除・baseline を実行"]
    NR["karte 再 activate（新 run_id）"]
    NM["残留・掴まれた worktree の解消（RESIDUE: collect / forget、孤児の UNCLAIMED: release --force-uncollected、running の書込 role: forget→release。live の台帳外 agent は解放対象外）"]
  end
  subgraph GATE["issue_start（dispatch はすべて Z0 を通る）"]
    Z0{"残留検査（全 dispatch）"}
    ZS1{"S1/S4 継続検査: 同 role は上限 receipt のみ"}
    ZA{"S5/S7 ac-designer: managed 初回束縛（作業面 HEAD＝base_oid）"}
    ZS67{"S6/S7 継続検査: 非上限 receipt"}
    ZS13{"S13 継続検査: 失敗作者 entry が最新 owner"}
  end
  subgraph GG["gitgate（role の起動後）"]
    ZS18{"S18 adopt-branch / new-branch: 旧 worktree が branch を掴む"}
  end

  S0 --> SL1 --> Q1h
  S0 --> SN --> Q1h
  S0 --> SL2 --> Q1h
  Q1h -->|"あり"| Q2 --> N1
  Q1h -->|"なし"| Q3
  N1 -->|"S1/S2 codex-limit: 再 dispatch"| Z0
  N1 -->|"S5 ac-designer の Claude 上限（handoff 後）: 再 dispatch"| Z0
  N1 -->|"S6/S7 通常・権限外 STOP／S14 integrate-base-abort"| N3
  Q3 -->|"S3 継続検査対象の3 role"| N3
  Q3 -->|"S18 ac-designer / issue-fixer: 文書どおり同じ構成で再 dispatch"| Z0
  Q3 --> Q4 -->|"stale"| N2 -->|"S4 再 dispatch"| Z0
  N3 -->|"S6 権限外操作"| N4 -->|"S6 再 dispatch"| Z0
  N3 -->|"S7 オーナー判断後に再 dispatch"| Z0
  N3 -->|"S14 退避 tar を渡して fixer を再 dispatch"| Z0
  SF --> N3 -->|"S13 原因除去後に再 dispatch"| Z0
  RL -->|"S19"| NR -->|"S19 再 dispatch"| Z0
  Q5 -.->|"S17 stale が残る（RESIDUE）"| Z0
  Z0 -.->|"✕ S17 RESIDUE / S12 UNCLAIMED: 全 dispatch 停止"| NM
  Z0 -.->|"✕ S17 LEDGER_ERROR: 回復手順が文書に無い"| N3
  NM -->|"S17/S18 解消後に再 dispatch"| Z0
  Z0 -->|"S1/S4 継続 role"| ZS1 -->|"S1/S4 ALLOW"| S0
  Z0 -->|"S2/S6/S7/S13/S14 issue-fixer（継続検査なし）"| S0
  Z0 -->|"S5/S7 ac-designer"| ZA
  ZA -->|"S5 作業面 HEAD＝base_oid なら ALLOW"| S0
  ZA -.->|"✕ S5/S7 branch が base から進んでいれば拒否"| N3
  Z0 -->|"S6/S7 継続 role"| ZS67 -.->|"✕ S6/S7"| N3
  Z0 -->|"S13 後続作者"| ZS13 -.->|"✕ S13"| N3
  Z0 -->|"S18 gate は通過（running は残留ではない）"| ZS18
  ZS18 -.->|"✕ S18 issue-fixer の adopt 失敗: 主文脈が片付けて dispatch し直す"| NM
  ZS18 -.->|"✕ S18 ac-designer の new-branch 失敗（見込み）: 処置は文書に無い"| N3
  Z0 -->|"S19 read-only"| RR
  N3 -.->|"S6/S7 再開＝SendMessage？（L-2）"| C1
  S0 -->|"S8 worktree 生存中"| C1
  C3 -->|"S9 削除後"| C1
  C1 -.->|"△ S9 main checkout で動き書込可（#868）"| S0
  C2 -.->|"S10 gate 不能"| S0
```

図に描かない遷移：S11（セッション断。再入の経路が未定義で dispatch の辺を持たない）、S15（回収と削除の結合。dispatch の辺ではなく C3 と Q2 の時機の問題）、S16（1 dispatch の中の Codex 起動で、Task/Agent の dispatch ではない）。S12 は Z0 から NM への拒否辺に、S17 は Q5 と、Z0 から NM（RESIDUE）・N3（LEDGER_ERROR）への拒否辺に含めた。拒否辺の行き先は §2.1 の根拠の要点と同じ規定による（RESIDUE・孤児の UNCLAIMED は主文脈の解消、LEDGER_ERROR は回復手順が無いので打ち上げ）。S18 の issue-fixer は `.claude/skills/issue-pipeline/SKILL.md:133` と troubleshooting `:59,63,70-75` により主文脈の片付け（NM）の後に dispatch し直す。ac-designer の new-branch 失敗の処置は文書に無いので N3 へ向けた。

**注（凍結時・r4）**：S12・S18 の辺（Z0→NM の S12、ZS18 の出辺、Q3→Q4 の掃引経路）は、末尾節「10. 既知の残件（r4）」の記述が図と本注より優先する。

### 2.4 台帳 entry の状態（`worktree_ledger.py` の全許可遷移）

```mermaid
stateDiagram-v2
  [*] --> open: PreToolUse ALLOW で起票（managed / isolation_only）
  open --> running: SubagentStart bind
  open --> stale: SubagentStop の束縛前停止（ENTRY_UNBOUND）のみ。sweep_orphans・watcher は open を対象にしない
  open --> abandoned: worktree-forget
  running --> stopped: SubagentStop で自分の handoff 検出 / watcher の掃引（handoff あり、または捨ててよいと確認）
  running --> running: handoff なしの停止は保留
  running --> stale: 残留検査時の sweep_orphans（実体なし）/ watcher の掃引（handoff 不定・捨てられない）/ SubagentStop の HANDOFF_AMBIGUOUS・WORKTREE_UNKNOWN
  running --> abandoned: worktree-forget
  stopped --> collected: collect-worktree（SubagentStop・watcher・主文脈が起動）
  stopped --> stale: SubagentStop の collect 失敗（COLLECT_FAILED・COLLECT_UNRUNNABLE）・HANDOFF_AMBIGUOUS / watcher の回収失敗 / 残留検査時の sweep_orphans
  stopped --> abandoned: worktree-forget
  collected --> release_pending: collect の解放段で worktree 削除失敗
  collected --> released: collect の解放段 / worktree-release
  collected --> stale: SubagentStop が collect を再起動して失敗 / watcher の clean 検査・解放段の失敗
  collected --> abandoned: worktree-forget
  release_pending --> released: 残留検査時の再試行 / SessionStart の解放
  release_pending --> stale: 削除の再試行失敗が閾値（3回）を超えて昇格（gate_release）
  release_pending --> abandoned: worktree-forget
  stale --> collected: collect-worktree（主文脈）
  stale --> released: worktree-release --force-uncollected
  stale --> abandoned: worktree-forget
  released --> [*]
  abandoned --> [*]
```

根拠：`issue_start/worktree_ledger.py:110-122`（8 状態）・`:135-152`（`_TRANSITIONS`：上図はその全許可遷移。自己遷移の冪等 no-op は running の保留だけ描いた）、遷移の契機（各辺の `mark(..., <status>)` の呼び出し元）は、SubagentStop `subagent_hooks.py:735-759,779-795,801-805,820-863`、残留検査 `gate_residue.py:60-74`（`sweep_orphans`＝`worktree_ledger.py:748,803-850` は `CLAIMED_STATUSES`＝running／stopped だけを対象。UNCLAIMED 判定の claimed 集合＝running｜stopped｜release_pending（`:784`）とは別の集合、release_pending の再試行と昇格＝`gate_release.py:13,28-50`）、watcher の掃引 `gitgate/worktree_sweep.py:16`（running だけ）・`worktree_sweep_state.py:32-67`・`worktree_sweep_recovery.py:20-70`、collect `gitgate/worktree_collect_flow.py:26-44`・`worktree_collect_finish.py:35-38`、release `worktree_release_flow.py:79-95`、SessionStart `session_start.py:80-108`、forget `worktree_forget.py:30` [実装]。残留検査は `stale`／`stopped`／`collected` を RESIDUE として全 dispatch を止める（`gate_residue.py:39-45,76-83`。`release_pending` は含めない）。継続検査は「最新 entry が `released` かつ `closed_at` あり、`collected_to` の receipt」（`author_continuation.py:35-46`）を要求するので、`abandoned` や `collected_to` 空の `released` からは継続できない（SKILL `:223`、`tests/unit/test_claude_limit_running_stall.py` を SKILL が引用）[実装・文書]。

## 3. as-is 遷移表（実装根拠付き）

挙動の語彙：**通る**／**拒否**／**代行で迂回**（運用実績）／**未定義**（契約が無い）。すべての dispatch は残留検査を受ける（§1）。以下の「通る」は残留が無いことを前提とする（残留がある場合は S12・S17）。

### 3.1 前進（F）

| ID | 遷移 | as-is | 根拠 | 区分 |
|---|---|---|---|---|
| F0 | 必要時の investigation（issue-investigator）→1a | 通る（readonly・台帳外なので F1 の初回束縛に影響しない） | `creation-stage-contract.md:23`（investigation を工程の先頭に置く）、manifest `readonly`、`hook_early.py:27-33` | [文書]＋[実装] |
| Fa | adviser への相談（任意の段） | 通る（readonly、相談 binding） | `artifact_binding.py:45-51`、`.ai/skills/issue-pipeline/SKILL.md:128-131` | [実装]＋[文書] |
| F1 | AC 点検→1a ac-designer（新規 branch） | 通る | `gate_dispatch.py:75-97`、`phase_target_binding.py:19-35`、`.claude/skills/issue-pipeline/SKILL.md:23-37` | [実装] |
| F1b | stacked 初回 1a（base_pr 非 null） | 拒否（見込み） | #885 本文：initial 経路が `git rev-parse <base_ref>`＝`base_oid` を要求し base_pr を見ない（`phase_target_binding.py:32-35`）。実 dispatch は未実行 | [実装]＋[推定] |
| F2 | 1a→plan-reviewer（1a 単独レビュー） | 通る（gate。成果物 binding の source snapshot 検査を含む）。handoff Write は「パス不正」で拒否されうる（R14） | `readonly_phase_dispatch.py:35-37`、`phase_dispatch.py:34,53-54` | [実装] |
| F3 | 1a clean→1b change-planner | 通る | 最新 owner＝ac-designer（read-only は台帳外）。`author_continuation.py:12,29-37`、`phase_dispatch.py:12,34` | [実装] |
| F4 | 1b→plan-reviewer（整合レビュー） | 通る（F2 と同じ注記） | 同上 | [実装] |
| F5 | owner plan/split 承認→2a test-writer | 通る | `author_continuation.py:12`、`phase_dispatch.py:13,34`、approval の `owner_approved` `phase_dispatch.py:48-50`、`work_unit` 束縛 `:38-47` | [実装] |
| F6 | 2a→pr-reviewer（TestDesign 単独レビュー） | 通る | `phase_review_receipts.py:23`（test_design の reviewer は pr-reviewer）、`phase_dispatch.py:34,55-56` | [実装] |
| F7 | 2a clean→2b issue-implementer | 通る | `author_continuation.py:13`、`phase_dispatch.py:14,34`、TestDesign receipt の `work_unit` 束縛 `phase_review_receipts.py:47-50` | [実装] |
| F8 | 2b→pr-reviewer（PR レビュー） | 通る（1a/1b/2a の receipt と source snapshot 検査を含む） | `phase_dispatch.py:34,55-58` | [実装] |
| F9 | clean→report→owner 手動 merge→close | 通る（AI は merge しない） | SKILL `:327-331` | [文書] |
| F10 | 同一 branch の次 work unit の 2a（WU1 の 2b 後） | **拒否** | test-writer の直前 role は change-planner 固定（`author_continuation.py:12-13`）。最新 owner は implementer か fixer（`:31-37`）。加えて approval と TestDesign receipt は `work_unit` に束縛される（`phase_dispatch.py:38-47`、`phase_review_receipts.py:47-50`）。N1(i) | [実装] |
| F10' | 次 work unit を別 branch／別 PR で始める | **拒否** | 新 branch には候補 entry が無く `predecessor must be latest branch owner`（`author_continuation.py:31-32`）。初回入口は ac-designer だけ | [実装] |
| F11 | VD の ST/IT-TC を `tests/<tool>/` へ実コード化 | **未定義**（担当 role なし。#655 ではオーナー判断で例外承認） | #663 本文、`creation-stage-contract.md:45` | [文書]＋[一次] |

### 3.2 手戻り（R）

| ID | 遷移 | as-is | 根拠 | 区分 |
|---|---|---|---|---|
| R1 | 1a 要是正→ac-designer を同 branch へ再 dispatch | **拒否**（実運用は新 branch `-rN` か代行） | managed は `initial=True` 固定（`gate_dispatch.py:96`）で `phase_target_binding.py:19-35` を通る：target の expected_oid＝`base_oid`（`:19-22`）、**承認の inspected OID（＝dispatch 作業面の HEAD、`phase_dispatch.py:29,74`）と base_oid の照合（`:23-24`。#607 の実測の拒否 `phase inspected OID/native OID mismatch` はここ）**、origin のリポジトリと HEAD の照合（`:29-31`）、snapshot_oid と `base_ref` の解決値の照合（`:32-35`）。branch が進んだ作業面から dispatch すると、まず `:23-24` で拒否される。#655 の `-r2`/`-r3`（#662 本文）、#607 の `PHASE_TARGET_INVALID` 実測（#662 第3コメント） | [実装]＋[実測(他)] |
| R2 | 1a 要是正→issue-fixer | gate は通る／契約外。後続の 1b を壊す | fixer は継続検査外（`author_continuation.py:21-22`）。契約は「pr-reviewer 指摘後・既に開いている PR」専用（`.ai/agents/issue-fixer.md:3`）。fixer が最新 owner になると change-planner の継続検査が拒否（`author_continuation.py:35-37`）。SKILL `:79` は「レビュー後の是正は既存②-c」とし、②-c の是正担当（`:287`）が誰かは 1a/1b では読み取れない（#662 本文） | [実装]＋[文書]（文書間の食い違い D-1） |
| R3 | 1a/1b 再レビュー（round n+1） | 通る | readonly は台帳外。round 連番取り込みは #887（closed）で整備 | [実装] |
| R4 | 1b 要是正→change-planner 再 dispatch | **拒否**（N3、代行で迂回） | 最新 owner＝自分、receipt が上限 STOP でない（`author_continuation.py:34,47-48`、`executor_limit_receipt.py:31-33`）。#607 実測（主文脈確認） | [実装]＋[実測(他)] |
| R5 | 1b で 1a 改訂が必要→ac-designer へ差し戻し | **拒否** | R1 と同機構（`phase_target_binding.py:19-35`、実測の拒否は `:23-24`）。#607 で branch 先端 `6c8675e1`（1b 載せ後）から 1a 再著作が `PHASE_TARGET_INVALID`（#662 第3コメント） | [実装]＋[実測(他)] |
| R5' | 1a 改訂後に 1b を再度 | **拒否**（R5 を通せても） | change-planner の直前 role は ac-designer。R5 が別経路（代行）だと最新 owner が一致しない | [実装]＋[推定] |
| R6 | 2a 要是正→test-writer 再 dispatch | **拒否** | R4 と同機構 | [実装] |
| R7 | 2a 要是正→issue-fixer→2b implementer | fixer は通る（契約外：2a 時点で PR なし）。**2b が拒否**（N1(ii)） | `author_continuation.py:13,35-37`。draft PR は 2b の成果（SKILL `:61`） | [実装]＋[文書] |
| R8 | 2b 要是正→issue-fixer | 通る（設計どおり） | `gate_markers.py:34-90`、`.claude/skills/issue-pipeline/SKILL.md:119-133`。adopt-branch `gitgate/adopt_remote.py:24-41`。SubagentStop で karte check が通るまで1回 block（`subagent_hooks.py:522-586`） | [実装] |
| R9 | fixer 後→pr-reviewer 再レビュー | 通る（`ISSUE_PHASE_INPUT_V1` 経由。継続検査は無い）。ただし成果物 binding の source snapshot 検査が毎回走るので、fixer が変えた source を覆う承認集合（`source_changes`）を主文脈が取り直さないと拒否されうる [推定]。承認集合の作り直しは主文脈の現行手順（`.ai/skills/issue-pipeline/SKILL.md:142-146`「snapshot後の…2b実装は、主文脈が承認済み差分を…`source_changes` へ渡す」）で、F2〜F8 と同じ前提条件である。作り直しは主文脈による承認であり、成果物からの無条件生成ではない（同 `:146`「承認外path・bytes差分・未commitの変更は拒否する。期待値を成果物から無条件生成して承認しない」）。旧 policy 用 `ISSUE_PR_REREVIEW_V1` は台帳の最新 fixer entry を読み、新工程 branch では拒否（意図どおり） | `readonly_phase_dispatch.py:29-37`、`pr_rereview.py:31-41`（`:34-35` が新工程 branch を拒否）、`.claude/skills/issue-pipeline/SKILL.md:134-139`。再レビュー用 approval の必須 review receipt は 1a/1b、2b の PR レビュー（source phase＝solution_planning）では 2a も（`phase_dispatch.py:55-58`）。snapshot 検査 `phase_dispatch.py:34`→`artifact_binding.py:65-66`→`source_snapshot.py:37-60`。完走は未実測（#652） | [実装]＋[推定] |
| R10 | 2b で計画外→1b change-planner へ差し戻し | **拒否** | SKILL `:73`「計画外判断なら上流へ STOP」。change-planner の直前 role は ac-designer（`author_continuation.py:12`）、最新 owner は implementer | [文書]＋[実装] |
| R11 | 2b で test 設計の不足→2a test-writer へ差し戻し | **拒否** | 直前 role は change-planner、最新 owner は implementer／fixer | [実装] |
| R12 | 2b の是正ループ反復（fixer→再レビュー→fixer） | 通る（再レビューは R9 と同じ snapshot 検査の条件付き） | fixer は継続検査外。無進捗判定は karte（SKILL `:358`） | [実装]＋[文書] |
| R13 | レビュー報告の取り込み（書式揺れ・INCOMPLETE） | INCOMPLETE（exit 5）は再 activate→再レビューで通る。書式拒否は主文脈の書式手直しで迂回（N8） | SKILL `:303-305`。N8 の拒否条件は未再読（調査 §1 N8） | [文書]＋[不明] |
| R14 | plan-reviewer の専用 handoff Write | **拒否されうる**→最終応答で全文を返し主文脈が取り込む（迂回） | `phase_tool_gate.py:44-48` は root を `main_worktree_root(CLAUDE_PROJECT_DIR or cwd)`、`karte/handoff_path.py:18-21` は repo-root 直下の `tmp/_handoff` を要求。一方 phase 入力は dispatch cwd（linked 作業面）基準（`phase_dispatch.py:28-35`、`.claude/skills/issue-pipeline/SKILL.md:98-99`）。plan-reviewer の契約は書き先を相対パスでしか規定しない（L-3）。linked 絶対パスで書けば root 外で拒否。#607 round 14〜16 で再現（主文脈確認） | [実装]＋[文書]＋[推定]（発火条件） |
| R15 | 無進捗・処置方針未決→オーナーへ STOP | 文書で定義。機械側は **karte_stop_once が1回 deny＋STOP 指示の注入**（fail-open・セッション単位・捕捉範囲外あり）。持続的な fail-close はしない | SKILL `:354-360`、`karte_stop_once/README.md`、`.claude/settings.json:4-12,103-111`。#513（open、オーナー決定 2026-11-19「1回deny試行を先行実施」）、子 #867（closed）、PR #862（実機検証） | [文書]＋[実装]＋[実測(他)] |

### 3.3 中断・再開（S）

| ID | 遷移 | as-is | 根拠 | 区分 |
|---|---|---|---|---|
| S1 | Codex 実行者上限（test-writer／implementer）→同 role を Claude で再 dispatch | 通る（完走は未実測） | `executor_limit_receipt.py:3,9-12`、`author_continuation.py:47-48`、SKILL `:178-203,191` | [実装]＋[文書] |
| S2 | Codex 上限（issue-fixer）→再 dispatch | 通る | fixer は継続検査外 | [実装] |
| S3 | Claude role 自身の上限で handoff 前に停止（entry `running`）→同 role 再 dispatch（継続検査対象の change-planner／test-writer／issue-implementer） | **拒否**（オーナー打ち上げ・新 branch 判断）と文書が規定 | SubagentStop は handoff 無しを保留（`subagent_hooks.py:797-819`）。`collect-worktree` は `WORKTREE_LIVE`（`gitgate/worktree_collect_target.py:42`）、forget→force-release は `collected_to` 空で継続検査が拒否（SKILL `:223`）。SKILL 自身が「台帳の状態管理の側の問題で、別 Issue で扱う」と書く | [実装]＋[文書] |
| S4 | Claude 上限で entry が `stopped`/`stale`→主文脈が `claude-limit` receipt を書いて collect→再 dispatch | 通る（未実測） | SKILL `:224-233`、`executor_limit_receipt.py:10` | [文書]＋[実装] |
| S5 | ac-designer の Claude 上限→再 dispatch（handoff を書いた後で、停止前に push 済みの VD がある場合） | **文書＝通る／コード＝条件付き** | 文書は「継続検査の対象外の role は同じ構成で再 dispatch」（SKILL `:221`）。コードは managed 初回束縛で dispatch 作業面 HEAD＝base_oid を要求（`phase_target_binding.py:19-35`。承認の inspected OID の照合 `:23-24`、`rev-parse HEAD` の照合 `:29-31`）。再 dispatch 後の ac-designer が new-branch／adopt のどちらで既存 branch を扱えるかは未確認。handoff 前に止まった場合は S18 | [文書]＋[実装]＋[不明] |
| S6 | 権限外操作 STOP（削除・baseline）→主文脈が実行→担当が「再開」 | **未定義**（再開手段が書かれていない）。再 dispatch なら継続 role は**拒否**、fixer は通る。SendMessage なら S8/S9 | `.ai/skills/issue-pipeline/SKILL.md:262-266`、`.ai/agents/issue-implementer.md:74-78`、`.ai/agents/issue-fixer.md:12-16`。継続 role の同 role 再 dispatch は上限 receipt 限定（`author_continuation.py:47-48`）。N2 | [文書]＋[実装] |
| S7 | 通常 STOP（矛盾・情報不足・未決 owner decision）→オーナー判断→同 role 続行 | 継続 role は**拒否**、fixer は通る、ac-designer は branch が進んでいれば**拒否** | SKILL `:259-260,360`、`author_continuation.py:47-48`、R1 と同機構。N1(iii) | [実装]＋[文書] |
| S8 | worktree 生存中の SendMessage 再開 | 通る（issue_start の dispatch gate・継続検査・作業場所の束縛は無い。PreToolUse `*` の karte_stop_once だけは掛かるが、STOP 武装時の1回 deny で束縛ではない）。契約は**未定義**（L-2、#662 で判断待ち） | `.claude/settings.json:2-218` の hook 登録に `SendMessage` 専用の matcher は無く、`*` は karte_stop_once（`:4-12`）。#855（closed）の結論を #662 第1コメントへ移送 | [実装]＋[一次] |
| S9 | worktree 自動削除・release 後の SendMessage 再開 | 通る（**危険**：main checkout で動き tracked と commit に触れる） | #868 本文（#859 実測、使い捨て環境）。SubagentStop の同期 collect→削除（`.ai/troubleshooting/issue-pipeline.md:81`）とハーネスの無変更停止時自動削除（#875） | [実測(他)]＋[実装] |
| S10 | background 完了による自動再開 | 通る（PreToolUse を通らず gate 不能） | #868・#662 第2コメント | [実測(他)] |
| S11 | 主文脈のセッション断→再起動→工程の再開 | **未定義**。台帳は永続し、SessionStart は `release_pending` の掃除だけ。`running` は残留扱いされない | `issue_start/session_start.py:1-25`、`.claude/settings.json:168-216`、`gate_residue.py:39-50` | [実装]＋[不明]（subagent の生死・再入手順） |
| S12 | 台帳外の実行中 agent（general-purpose 代行など）の worktree がある間の gated／unmanaged dispatch | **拒否**（`ISSUE_START_WORKTREE_UNCLAIMED`）。代行に使う unmanaged dispatch も止まる | `gate_residue.py:84-90`、`hook_execution.py:41-44`。N5、#559 観測1 | [実装]＋[実測(他)] |
| S13 | 後続作者の adopt-branch 失敗→同 branch で継続 | **拒否**（失敗作者 entry が最新 owner に残る）。fixer は再 dispatch 可 | 後続作者（isolation_only）の起票は `hook_early.py:46-69`（`:62-66`）→`record_isolation_only_entry`（`hook.py:57-58`、ALLOW 時に無条件・fail-open）、`.ai/troubleshooting/issue-pipeline.md:57-59`、`.claude/skills/issue-pipeline/SKILL.md:104-106`、#694 項目2 | [実装]＋[文書] |
| S14 | fixer の integrate-base-abort STOP→主文脈が退避 tar を取り出し→fixer 再 dispatch | 通る | `.ai/agents/issue-fixer.md:55`、SKILL `:317` | [文書] |
| S15 | Claude Code が無変更停止の worktree を削除した後、handoff の回収 | 回収と削除が結合（削除で handoff も消えうる） | #875 本文（#859 実測）。SubagentStop 時点では残り約3秒後に消える | [実測(他)] |
| S16 | 同一 dispatch 内で Codex を2回目以降に起動（書く→走らせる→直す） | **拒否** | `codex_worktree_exec/source_snapshot.py:37-60`、`artifact_binding.py:65-66`（#895 追記コメント、調査「追記」）。同じ検査は phase dispatch の入力検証でも走る（F2〜F8・R9） | [実装] |
| S17 | `stale`／`stopped`／`collected` の entry が1件でもある間の dispatch（全区分） | **拒否**（`ISSUE_START_WORKTREE_RESIDUE`。解消コマンド付き deny。主文脈が collect-worktree か worktree-forget で回収するまで全 dispatch が止まる）。同じ残留検査は、台帳の破損・読取不能のときも全 dispatch を止める（`ISSUE_START_WORKTREE_LEDGER_ERROR`、fail-close）。LEDGER_ERROR の回復手順はどの文書にも無く（`.claude/hooks/README.md:766` は「台帳を直すまで通さない」とするが、台帳の直接編集は troubleshooting `:21,77` が禁止）、主文脈は STOP して報告する側になる | `gate_residue.py:22-28,39-50,60-83`、`hook_execution.py:41-44`。`stale` は、SubagentStop の失敗系（`subagent_hooks.py:735-863`）、watcher の掃引（`gitgate/worktree_sweep_state.py:32-56`・`worktree_sweep_recovery.py:20-70`）、残留検査時の `sweep_orphans`（`worktree_ledger.py:803-850`）、release_pending 削除の再試行失敗の閾値超過（`gate_release.py:28-50`）から生じる（§2.4）。#559 観測2（回収済みなのに実体が残留）、#694 項目11(d) | [実装]＋[実測(他)] |
| S18 | 継続検査対象外の書込 role（ac-designer・issue-fixer）が Claude 上限で handoff 前に停止→同じ構成で再 dispatch | **詰まる**：文書は「同じ構成で再 dispatch」とするが、entry は `running` で保留され、`collect-worktree` は `WORKTREE_LIVE` で拒否するので回収・解放できない。旧 worktree が branch を掴んだまま残るので、fixer の `adopt-branch` は `BRANCH_ADOPT_ALREADY_CHECKED_OUT` になる。ac-designer の `new-branch` も同名 branch が掴まれていて失敗する見込み [推定]。文書上の回復：issue-fixer は、主文脈が troubleshooting の手順（`collect-worktree` は `WORKTREE_LIVE` で使えないので `worktree-forget`→`worktree-release --force-uncollected`。`collected_to` は空になる）で片付けた後に dispatch し直す。fixer は継続検査が無いので片付けの後は通る見込み [推定：#559 観測4 のローカル ref 残留で失敗しうる]。ac-designer の new-branch 失敗の処置は文書に無く、オーナーへ打ち上げる側になる | `.claude/settings.json:80-90`（SubagentStop の matcher は書込5 role）、`subagent_hooks.py:810-819`、`gitgate/worktree_collect_target.py:42`、`gitgate/adopt_checkout.py:14-16`、`.claude/skills/issue-pipeline/SKILL.md:133`（adopt 失敗時は主文脈が回収手順）、`.ai/troubleshooting/issue-pipeline.md:59,63,70-75`（fixer は主体別の処置の後に dispatch し直せる、running のまま残ったら forget→release）、`.ai/skills/issue-pipeline/SKILL.md:221`。#559 観測3（`running` 残留・非稼働）、観測4（implementer の 429 後、解放後も残ったローカル branch ref で同名 new-branch が失敗） | [実装]＋[文書]＋[実測(他)]＋[推定] |
| S19 | read-only role（plan-reviewer・pr-reviewer・issue-investigator・adviser）の上限停止→同じ構成で再 dispatch | 通る（台帳外。残留検査は受ける）。karte の期待値は待機を取り消して再 activate（新しい `run_id`）を伴う。Codex 実行の read-only は上限の証拠で Claude へ切り替える | `.ai/skills/issue-pipeline/SKILL.md:221`・`:292`（「待機を取り消して再dispatchするときは新しい `run_id` を発行する」）・`:128-130`、`hook_early.py:27-33` | [実装]＋[文書] |

## 4. 文書・コードの食い違いと契約の欠落

### 4.1 食い違い（互いに否定し合う規定がある。両方を記す）

| # | 文書側 | コード側（または他の文書・決定） | 影響する遷移 |
|---|---|---|---|
| D-1 | SKILL `:79`「レビュー後の是正は既存②-c」、②-c `:287`「是正担当へ差し戻す」（1a/1b のレビューにも適用すると読める） | 是正担当 issue-fixer の契約は PR 前提（`issue-fixer.md:3`）。gate は fixer をどの段でも通す（`author_continuation.py:21-22`）が、その後の継続検査が壊れる | R2・R7 |
| D-2 | SKILL `:262-266`・`issue-implementer.md:78`・`issue-fixer.md:16`「担当がその状態を確認して再開する」（再 dispatch で再開するなら） | 同 role 再 dispatch は上限 receipt 限定（`author_continuation.py:47-48`）。SendMessage による再開の側は契約が無い（L-2） | S6・S7（N2） |
| D-3 | SKILL `:221`「継続検査の対象外の role（ac-designer・issue-fixer と read-only role）は既存の回収・解放の契約に従って同じ構成で再 dispatch」 | ac-designer は managed 初回束縛のみ（`gate_dispatch.py:96`）。さらに handoff 前に止まった書込 role の entry は `running` で保留され、`collect-worktree` による回収はできない（`subagent_hooks.py:810-819`、`worktree_collect_target.py:42`。書込5 role 共通）。forget→`release --force-uncollected` による片付けはできるが `collected_to` は空になる（troubleshooting `:70-75`、SKILL `:223`） | S5・S18・R1 |
| D-4 | `.ai/troubleshooting/issue-pipeline.md:100`「issue-implementer／issue-fixer が内側から subagent へ委譲することは制限しない」、`:66-70`・`subagent_hooks.py:21-49` は入れ子委譲を理由に handoff 無し停止を `running` 保留 | `gate_dispatch.py:41-48` は GATED_ROLES（書込5 role と READ_ONLY_ROLES）を呼び出し元とする Task/Agent dispatch を `ISSUE_START_GATED_ROLE_TASK_DENIED` で拒否（#517）。#519 の実測（issue-implementer）でも拒否された。frontmatter の `tools:` から `Task` を外す層は効かない（#519 のコメント、#714 Out of scope）ので防御層には数えない。入れ子委譲は gate によって起きない [実装]＋[実測(他)]。保留が入れ子委譲以外の経路（異常終了・上限停止など）で要るかは未確認 [推定]（#714「未確認の点」） | S3・S18。#714 (1) |
| D-5 | `creation-stage-contract.md:64`・`.ai/skills/issue-pipeline/SKILL.md:81` plan-reviewer は専用 handoff の新規 Write が例外として許される | `phase_tool_gate.py:44-48` が main worktree root 基準で判定、phase 入力は linked cwd 基準。linked 作業面で書いた handoff は拒否されうる | R14（N4） |
| D-6 | `creation-stage-contract.md:43` ADR は `<tool>/adr/<issue>-<slug>.toml` | 実ファイルと ADR CLI は `ADR-YYYYMMDD-<slug>.toml`（調査 N7） | 工程遷移ではなく成果物配置。N7 |
| D-7 | SKILL `:401`「主文脈は実装・レビューを代行しない」 | オーナー決定 `FBK-20261208-壊れたゲートは儀式なしで迂回する`（写し `tmp/issue-895/FBK-20261208-broken-gate.toml`、main 未 merge）が general-purpose 代行を正当化 | R1・R4・R6・R7・F10 の運用（文書とオーナー決定の食い違い。コードではない） |
| D-8 | （欠番。食い違いではなく欠落のため §4.2 L-1 へ移した） | — | — |
| D-9 | `.claude/skills/issue-pipeline/SKILL.md:64-66`「read-only は直接 Write/Edit/NotebookEdit も拒否し、出力の保存は信頼された呼び出し元の capture 経路を使う」 | `creation-stage-contract.md:64`・`.ai/skills/issue-pipeline/SKILL.md:81`（plan-reviewer は専用 handoff の新規 Write）、`phase_tool_gate.py:11,64-65`（pr-reviewer・plan-reviewer の handoff Write を許可）、`.claude/agents/pr-reviewer.md:21` | R14・F2・F4・F6・F8（reviewer の結果の受け渡し経路） |

### 4.2 契約の欠落（文書・コードの一方または両方に規定が無い）

| # | 欠落している規定 | 確認した範囲 | 影響する遷移 | 対応する RC |
|---|---|---|---|---|
| L-1 | 1a（ac-designer）の非初回の入口（是正・差し戻し・上限後の再入） | `.claude/skills/issue-pipeline/SKILL.md:41` は marker の要否だけを書き、非初回入口を規定しない。コードも managed は初回しか持たない（`gate_dispatch.py:95-96`） | R1・R5・S5・S18 | RC3 |
| L-2 | SendMessage・background 自動再開による再開の契約（許すか、許すならどの束縛を通すか） | 文書に規定が無く（#662 第1コメントで未決）、コードにも issue_start の束縛が無い（S8） | S6・S7・S8・S10 | RC6 |
| L-3 | plan-reviewer の handoff の書き先（主チェックアウト基準か） | pr-reviewer の契約は主チェックアウトの絶対パス `<repo-root>/tmp/_handoff/...` へ Write すると明記する（`.claude/agents/pr-reviewer.md:21`、`.ai/agents/pr-reviewer.md:76`、#802 本文）。plan-reviewer の契約は相対の固定形式 `tmp/_handoff/plan-reviewer--<key>.md` だけ（`.claude/agents/plan-reviewer.md:22`、`.ai/agents/plan-reviewer.md:54`） | R14 | RC9 |

## 5. to-be（要求レベル）

### 5.1 通るべき遷移（主文脈の代行・新 branch なし）

根拠の略号：
- **[本文]**＝#895 本文（オーナー逐語 `FBK-20261208-issue-pipelineは全面再設計してから直す` に基づく AI 起票。利用者価値 11 行目「工程（1a〜2b、是正、再開）が、主文脈の代行や新 branch の作り直しなしで通る」、N#、2-2 等の収録項目）。
- **[FBK]**＝FBK エントリ。**[決定]**＝既存の決定・契約文書。**[一次]**＝Issue コメント等の決定記録。
- **[他Issue-owner]**＝他 Issue 本文のうち、オーナー逐語・オーナー決定の記録がある部分。
- **[他Issue-AI]**＝他 Issue 本文のうち、AI が書いた利用者価値・観測だけの部分。[他Issue-AI] だけを根拠にする遷移には**要オーナー確認**を付ける。[本文] で包含できるものは [本文] を主根拠にする。
- 根拠が無いものは **要オーナー確認**。

本表の ID の集合は §3 の全遷移 ID（F0・Fa・F1・F1b・F2〜F11・F10'、R1〜R15・R5'、S1〜S19）と一致する（維持する遷移も行に含める）。

| ID | to-be | 根拠 |
|---|---|---|
| F0・Fa・F1・F2〜F9（F1b は別行） | 現行どおり通る（工程順・独立レビュー・owner 承認を維持） | [決定] SKILL `:52-74`、`creation-stage-contract.md:23-27`、FBK-20261017 |
| F1b | stacked 初回 1a が契約どおりに通る | [他Issue-owner] #885（本文の「オーナー要望：…stacked 初回の分岐元を契約として一貫して扱えるよう gate を修正する」） |
| F10 | 同一 branch で複数 work unit の 2a/2b を順に通せる | [本文] N1(i)、[FBK] FBK-20261208 背景（「1本の branch で work unit 5つの 2a/2b を順に行う」を正当な並びとし、オーナーが gate を「壊れている」と認定）。FBK-20261110（AC は 1 PR で満たす）とも整合 |
| F10' | work unit を別 PR に分ける場合の開始経路 | **要オーナー確認**（SKILL「AC の PR 割り当て」は複数 PR を分割案として扱うが、同一 Issue 内で別 branch を始める工程は規定が無い） |
| F11 | ST/IT-TC の実コード化を担う工程が、Issue ごとの例外承認に頼らず契約から一意に読める | [他Issue-owner] #663（#655 でのオーナー判断 2026-10-18：「ST/IT の TC の実コード化は 2a で test-writer が `tests/<tool>/` に行う」を承認済みの例外とし、「契約文言の隙間は別 Issue で扱う」とした） |
| R1 | 1a の是正が同一 branch で通る | [本文] 利用者価値、[他Issue-AI] #662（1 Issue＝1 branch）。**是正を担う role（著作者本人か是正担当か）は要オーナー確認**（#662 の案 A1／A2 は未決） |
| R2・R7 | 是正担当が後続工程の継続を壊さない | [本文] N1(ii)、[FBK] FBK-20261208 背景（「2a の是正後に 2b を行う」） |
| R3・R8・R9・R12 | 現行どおり通る（2b の是正 R8、是正の後の再レビューも含む。R9・R12 は主文脈が承認集合を作り直す現行手順を含む。作り直しは主文脈の承認で、成果物からの無条件生成ではない：SKILL `:146`。完走は未実測：#652） | [決定] SKILL `:76-79,142-146,318`、`.claude/skills/issue-pipeline/SKILL.md:119-133`（R8） |
| R4・R6 | 1b・2a の是正が同一 branch で通る | [本文] N3、[他Issue-AI] #662 Scope 3 |
| R5・R5'・R10・R11 | 上流への差し戻し（2b→1b、1b→1a、2b→2a）と、その後の再前進が同一 branch で通る | [決定] SKILL `:73`（計画外なら上流へ STOP）、`plan-reviewer.md:24`（1b 時点で AC/VD が変わりうる前提）。**差し戻し後に独立レビュー・owner 承認をどこから取り直すかは要オーナー確認** |
| R13 | 書式揺れで主文脈の手直しが要らない | [本文] N8 |
| R14 | plan-review の結果が、主文脈の手直しや最終応答経由の取り込みなしに、記録主体の分離を保って karte へ入る。**手段（reviewer 自身の handoff Write か、呼び出し元の capture か）は要オーナー確認**（文書間の食い違い D-9 があるため） | [本文] N4、[決定] `creation-stage-contract.md:64` と `.claude/skills/issue-pipeline/SKILL.md:64-66`（D-9）、§5.2「是正当事者は karte ingest-review 等を実行できない」 |
| R15 | 停止要件に達したとき、AI が停止を見落として作業を続けない | [他Issue-owner] #513（オーナー決定 2026-11-19：1回 deny の試行を先行実施、子 #867 closed・PR #862 で実機検証済み）。**1回 deny の先（持続的な停止）を再設計の範囲に入れるかは要オーナー確認**（#895 本文 2-3 は入力として列挙するのみ。`karte_stop_once/README.md` は「警告の無視が観測されたら持続ゲートを検討する」とする） |
| S1・S2・S4 | 現行どおり通る（降格なし） | [決定] #829（`.ai/rationale/executor-rate-limit-switch-829.md`、SKILL `:178-233`）、`.claude/rules/03-operational.md`「レートリミット由来の品質降格の禁止」 |
| S3・S18 | handoff 前の Claude 上限停止からも、書込5 role のどれでも同一 branch で再開できる | [決定] SKILL `:223`（「台帳の状態管理の側の問題で、別 Issue で扱う」＝詰まりを欠陥と位置づけ）・`:221`（対象外の role は同じ構成で再 dispatch）、[本文] 利用者価値「再開」。**オーナー判断なしで再開してよいか**は #829 の例外範囲の拡張になるため要オーナー確認 |
| S5 | ac-designer の上限停止後も同一 branch で再開できる | [決定] SKILL `:221`（同構成で再 dispatch） |
| S6・S7 | 上限以外の STOP の後、オーナー判断を経て同一 branch で同 role が続行できる | [本文] N1(iii)・N2、[決定] SKILL `:266`（担当が再開する）。**再開手段（再 dispatch か SendMessage か）は要オーナー確認**（#662 が #855 から引き継いだ未決判断） |
| S8・S10 | 管理対象 role の再開（SendMessage・自動再開）を許すか禁止するか | **要オーナー確認**（#662 第1コメント。未決） |
| S9 | どの再開経路でも、管理対象 role が main checkout の tracked・commit に触れない | [FBK] FBK-20261017（各作者は専用 isolated worktree）、[他Issue-AI] #868 |
| S11 | セッション断の後、工程状態を失わず同一 branch で再開できる | **要オーナー確認**（#895 本文の「再開」は STOP 後を指し、セッション断を明示していない） |
| S12 | 台帳外の実行中 agent が他の dispatch を止めない | [本文] N5、[他Issue-AI] #559 観測1（起票はオーナー指示、観測は AI）。制約として [一次] #859 AC9（生存判定に lock を使わない） |
| S13 | adopt 失敗の後、原因を除けば同一 branch で継続できる | [本文] 2-2（#694 項目2 を収録）、[他Issue-AI] #694 項目2 |
| S14 | 現行どおり通る（integrate-base-abort の後の fixer 再 dispatch） | [決定] `.ai/skills/issue-pipeline/SKILL.md:317`、`.ai/agents/issue-fixer.md:55` |
| S15 | handoff の回収結果が、worktree の物理削除の時機に左右されない | [一次] #859 AC9 のオーナー決定（B：台帳の最小化）、[他Issue-AI] #875（同決定に基づく実装単位） |
| S16 | 1 dispatch の中で「書く→走らせる→直す」を、承認外差分の拒否を弱めずに繰り返せる | **要オーナー確認**（出典は #895 への AI の追記コメント `issue-comments-snapshot.md` で、オーナーの要求ではない）。承認外差分の拒否を緩めてよいかも要オーナー確認 |
| S17 | 残留がある間の dispatch 停止は維持する（§5.2）。残留を生んだ失敗（回収失敗・実体残留）から、主文脈の手作業なしに回復できるか | **要オーナー確認**（[他Issue-AI] #559 観測2・[他Issue-AI] #694 項目11(d)。#354 の意図的設計を覆さない範囲で） |
| S19 | 現行どおり通る | [決定] SKILL `:221`・`:292` |

### 5.2 維持すべき安全境界・意図的設計（to-be でも変えない）

| 項目 | 一次記録 | to-be への効き方 |
|---|---|---|
| D1 profile pin、D5 cwd 一致、project trust、read-only profile | #895 Scope「設計の制約」、SKILL `:101-105` | 再開・差し戻しの経路でも同じ束縛を通す |
| merge 禁止（AI は merge しない） | SKILL `:328`、`.claude/settings.json` deny、`agent-command-gate.sh` | 変更なし |
| 独立レビュー・owner 承認の省略禁止 | SKILL `:52-54,72`、`creation-stage-contract.md:26` | 手戻り・差し戻し後も工程ごとのレビューと承認を残す |
| 使用中 worktree の奪取禁止、既存 collect／release の迂回禁止 | #895 Scope、`creation-stage-contract.md:34` | 再開で別 run の worktree を掴まない |
| 残留 worktree がある間は全 dispatch を止める（deny を弱めず、解消コマンドと worktree-forget で緩和） | #354（`gate_residue.py:22-28` の docstring に経緯） | S17 の to-be は回復の手作業の削減に留め、停止自体は維持 |
| 承認外の source 差分・未追跡 source を拒否する | `source_snapshot.py:37-38`（docstring「1byteでも外れれば拒否」）、#895 追記 | S16 の要求でも、R9・R12 の承認集合の作り直しでも拒否を弱めない（S16 での緩和の可否は要オーナー確認） |
| 各作者は専用 isolated worktree、前作者の終了・push・回収・release 確認後に継承 | `FBK-20261017-工程別worktreeへ同一branchを継承する`（オーナー逐語「各ロール専用 worktree へ同一ブランチを継承する（推奨）」） | 逐語は前進方向のみ。是正・反復・差し戻しは未決（§5.1 R1 等） |
| 上限 STOP だけはオーナー判断なしで同 role 再 dispatch、品質降格禁止 | #829、`.ai/rationale/executor-rate-limit-switch-829.md`、`.claude/rules/03-operational.md` | S3・S18・S6・S7 を同列に自動化するかは別判断 |
| 台帳の最小化（B）、生存判定に lock を使わない | #859 AC9 決定コメント（https://github.com/hiratashinnya/review-system/issues/859#issuecomment-7151898353） | S3・S12・S15・S18 の要求を満たす前提条件 |
| adopt-branch のローカル tip 不一致拒否は defense-in-depth | #694 項目1 の記載（AI の記述。#426 本文側は未確認：調査 §5） | S13 で原因除去後の継続を求めても、この拒否は残す（一次記録の確認は未了） |
| 書込 role・read-only role は Task/Agent を発行できない | #517、`gate_dispatch.py:41-48`、#519 実測（frontmatter の tools は防御層に数えない） | 入れ子委譲を前提にした保留規定（D-4）とは別に維持 |
| 是正当事者は karte `ingest-review` 等を実行できない | SKILL `:316` | R13・R14 の改善でも記録主体の分離を保つ |
| 壊れた gate は儀式なしで迂回し、品質は独立レビューと役割分離で担保 | `FBK-20261208-壊れたゲートは儀式なしで迂回する`（main 未 merge） | 再設計完了までの運用根拠。to-be では代行が不要になることが目的（#895 利用者価値） |

## 6. GAP 表

根本原因（RC）の定義（as-is で何が・何を入力に・どう判定し・何が起きるかの観測。解決策は書かない）：

- **RC1** 継続の合法性は、同 Issue・branch の台帳末尾 entry の role が固定3対の直前 role か（同 role なら上限 receipt か）だけで判定される（`author_continuation.py:12-13,29-37,47-48`）。工程の反復（WU）・是正・差し戻しの遷移は、この判定ではすべて「直前 role と不一致」として拒否される。
- **RC2** 同 role の継続は、最新 entry の回収 receipt が上限 STOP（`codex-limit`／`claude-limit`）の場合だけ許される（`author_continuation.py:47-48`、`executor_limit_receipt.py:31-33`）。上限以外の STOP（権限外操作・矛盾・情報不足）の後の同 role 継続は、STOP の種別やオーナー判断の有無にかかわらず拒否される。
- **RC3** ac-designer の dispatch は常に初回として検査され（`gate_dispatch.py:96`）、dispatch 作業面の HEAD（承認の inspected OID `:23-24` と `rev-parse HEAD` `:29-31`）・snapshot_oid・`base_ref` の解決値（`:32-35`）が `base_oid` に一致することを要求する（`phase_target_binding.py:19-35`）。branch が base から進んだ後の 1a は入口で拒否される。初回 base の意味も stacked と一致しない（#885）。文書にも非初回入口の規定が無い（L-1）。
- **RC4** 1a/1b/2a の是正担当の責務は契約上定まっていない（D-1）。issue-fixer は gate 上どの段でも通るが、fixer が最新 owner になった後の後続作者の継続は、RC1 の判定で「直前 role と不一致」として拒否される。
- **RC5** ALLOW 時点で台帳 entry を無条件に起票する（managed：`hook_execution.py:65-75`、isolation_only：`hook_early.py:62-66`→`record_isolation_only_entry`）。dispatch 後に始まらなかった・adopt に失敗した作者も最新 owner になる。
- **RC6** 再開（SendMessage・自動再開）は、issue_start の dispatch gate・継続検査・作業場所の束縛を通らない（PreToolUse `*` の karte_stop_once は掛かるが束縛はしない。自動再開は PreToolUse 自体を通らない、#868）。STOP 種別ごとの再開手段は文書に規定されていない（L-2、N2）。
- **RC7** SubagentStop は handoff 無しの停止を「入れ子委譲中の一時停止かもしれない」として `running` のまま保留する（`subagent_hooks.py:797-819`）。保留中の entry は `collect-worktree` が `WORKTREE_LIVE` で拒否する。入れ子委譲は gate が拒否するので起きない [実装]＋#519 実測。保留が入れ子委譲以外の経路で要るかは未確認 [推定]（D-4、#714）。
- **RC8** 残留検査は、どの `running`／`stopped`／`release_pending` entry にも紐づかない `agent-*` worktree を UNCLAIMED（`worktree_ledger.py:784`。`sweep_orphans` の対象 running／stopped とは別集合：§1 の注）、`stale`／`stopped`／`collected` の entry を RESIDUE として、区分を問わず全 dispatch を拒否する（`gate_residue.py:39-50,76-90`、`hook_execution.py:41-44`）。台帳外で実行中の agent の worktree も UNCLAIMED に分類され、SubagentStop の失敗系・watcher の掃引・残留検査時の `sweep_orphans`・release_pending 削除の再試行失敗の昇格（`gate_release.py:28-50`）が `stale` に落とした entry は、回収されるまで RESIDUE として残る（§2.4）。台帳が読めない・壊れているときも同じ検査が LEDGER_ERROR で全 dispatch を拒否する（`gate_residue.py:60-74`）。
- **RC9** reviewer handoff Write の判定は main worktree root 基準（`phase_tool_gate.py:44`、`karte/handoff_path.py:18-21`）、phase 入力は dispatch cwd（linked）基準（`phase_dispatch.py:28-35`）で行われる。plan-reviewer の契約は書き先を相対パスでしか規定せず、pr-reviewer の契約にある主チェックアウト絶対パスの指示を持たない（L-3）[推定：発火条件。確認先は R14 の再現時の書込パスと plan-reviewer 契約]。
- **RC10** レビュー報告書式の正本が reviewer プロンプト・binding・envelope parser に分散（調査 N8）[推定]。
- **RC11** phase dispatch の入力検証（成果物 binding、`phase_dispatch.py:34`）と Codex 起動（`artifact_binding.py:65-66`）のそれぞれで、snapshot_oid からの source 差分を承認集合（`source_changes`）と照合し、承認外の差分・未追跡 source を拒否する（`source_snapshot.py:37-60`）。同一 dispatch 内で作業が進むと、差分が承認集合から外れる（S16）。是正の後の再レビューでも差分は外れるが、主文脈が承認集合を作り直す現行手順（`.ai/skills/issue-pipeline/SKILL.md:142-146`。無条件生成はしない：`:146`）で通る（R9・R12）。
- **RC12** handoff 回収と worktree 物理削除が SubagentStop の同じ同期処理で続けて行われ（`.ai/troubleshooting/issue-pipeline.md:81`）、ハーネスの無変更停止時自動削除とも競合する（#875）。再開時の作業場所が消える。
- **RC13** セッション断の後に工程の現在位置（phase・round・最新 owner・未処置 finding）を再構成する手順は文書に規定されておらず、SessionStart hook は `release_pending` の掃除だけを行う（`session_start.py:1-25`）[推定：再入の挙動は未確認]。
- **RC14** 契約文書が機械検査の写しになっていて、片方の変更で食い違う（調査クラスタ E、D-1〜D-7・D-9）。欠落（L-1〜L-3）は RC14 ではなく、それぞれ RC3・RC6・RC9 に結ぶ。

| GAP | 遷移 | as-is | to-be | 根本原因 | N# | Issue |
|---|---|---|---|---|---|---|
| G1 | F10・F10' | 拒否 | 通る（F10'は要確認） | RC1 | N1(i) | #895（他 Issue なし。#873 は CP 検査側で隣接） |
| G2 | R1 | 拒否→新 branch／代行 | 通る | RC3・RC1 | N3（別経路） | #662 |
| G3 | R2・R7 | fixer は通るが契約外、後段が拒否 | 通る | RC4・RC1 | N1(ii) | #662（案 A2） |
| G4 | R4・R6 | 拒否→代行 | 通る | RC1・RC2 | N3 | #662 Scope 3 |
| G5 | R5・R5'・R10・R11 | 拒否 | 通る（レビュー・承認の取り直し範囲は要確認） | RC1・RC3 | N3（別経路） | #662 第3コメントのみ（AC 外） |
| G6 | S3・S18（書込5 role の handoff 前停止） | S3：拒否・collect 不能→オーナー打ち上げ・新 branch。S18：issue-fixer は主文脈の手作業の片付け（forget→release）の後に再 dispatch、ac-designer は打ち上げ [推定] | 通る（自動化の可否は要確認） | RC7・RC2・RC5・RC3 | — | #714（保留の前提）、#875、#896、#559 観測3・観測4（SKILL `:223` は「別 Issue」と書くが番号を示さない）。G7 と同じ ac-designer の再入口を共有 |
| G7 | S5 | 文書＝通る／コード＝条件付き | 通る | RC3・RC14 | — | （なし）。G6（S18）と結ぶ |
| G8 | S6・S7 | 未定義／拒否 | 通る（手段は要確認） | RC2・RC6・RC14 | N1(iii)・N2 | #662（再開契約）、#694 項目3 |
| G9 | S8・S10 | issue_start の束縛なしで通る・契約未定義 | 要オーナー確認 | RC6 | — | #662、#859（実測） |
| G10 | S9 | 通る（main checkout へ書込可） | main checkout に触れない | RC6・RC12 | — | #868、#875 |
| G11 | S11 | 未定義 | 要オーナー確認 | RC13 | — | #409 が候補 [推定]（「再起動後も復元できる」を要件に持つ AgentRun ledger。#896・#859 AC9 の台帳最小化との関係は未確認）。#897 は再開経路の実測を含むが S11 の契約は扱わない |
| G12 | S12 | 拒否（代行の unmanaged dispatch も止まる） | 止めない | RC8 | N5 | #559 観測1、#694 項目11(c)、#896、#858 |
| G13 | S13 | 拒否 | 通る | RC5・RC1 | — | #694 項目2（項目1・#426 は維持側） |
| G14 | S15 | 回収と削除が結合 | 削除に左右されない | RC12 | — | #875 |
| G15 | S16 | 拒否 | 要オーナー確認（緩和範囲も要確認） | RC11 | 追記 | #895 追記のみ。接点：R9・R12 も同じ検査を受けるが、主文脈が承認集合を作り直す現行手順で通るので GAP に含めない（§5.1 で現行どおり） |
| G16 | R14 | 拒否されうる→主文脈取り込みで迂回 | plan-review の結果が手直し・最終応答経由なしに記録主体の分離を保って karte へ入る（手段は要確認） | RC9・RC14（D-9） | N4 | 隣接（同じ gate、別の role）：#802（pr-reviewer での `phase_tool_gate` の実測）、#810 項目(1)（pr-reviewer の Write 検査の相対パス解決）、#375・#803（pr-reviewer の handoff と権限分離）。いずれも対象 role は pr-reviewer で、plan-reviewer 側の発火条件と L-3（契約の非対称）は確定しない。plan-reviewer 固有の部分は #895 以外に受け皿が無い（§7.1） |
| G17 | R13 | 書式手直しで迂回 | 手直し不要 | RC10 | N8 | #793、#792、#810、#894 |
| G18 | R15 | 文書＋1回 deny（試行、fail-open） | 1回 deny の先の持続的な停止を範囲に入れるかは要確認 | — | — | #513（#330 の子）、#867（closed）・PR #862（先行試行・実機検証） |
| G19 | F1b | 拒否（見込み） | 通る | RC3 | — | #885 |
| G20 | F11 | 未定義（例外承認で運用） | 担当工程が契約から一意に読める | 工程責務の欠落 | — | #663 |
| G21 | 文書間・文書とコードの食い違い（D-1〜D-7・D-9） | 食い違い | 一意に読める | RC14 | N2・N7 | #714、#562、N7 |
| G22 | S17 | 残留の間は全 dispatch 停止、回収は主文脈の手作業 | 停止は維持。回復の手作業の削減は要確認 | RC8・RC7 | — | #559 観測2、#694 項目11(d) |

## 7. 対応関係の点検

### 7.1 #895 以外のどの Issue にも割り当たらない GAP

- **G1**（同一 branch の複数 work unit）：#895 の N1(i) だけが受け皿。#662 の案 A1 は「最新 owner が自分」を前提とし WU 反復を扱わない（#662 第3コメント自身が前提外と記す）。
- **G5**（上流への差し戻し）：#662 第3コメントに観測があるが、#662 の AC には無い。
- **G7**（ac-designer の上限停止の再 dispatch：文書とコードの食い違い）：Issue なし（G6 の S18 と同じ再入口の問題）。
- **G15**（source snapshot 検査と dispatch 内の反復）：#895 の追記コメントだけ。
- **G16 のうち plan-reviewer 固有の部分**（L-3：plan-reviewer の契約にだけ主チェックアウト基準の書き先の指示が無い）：G16 に挙げた Issue はいずれも pr-reviewer が対象で、plan-reviewer 側を扱う Issue は無い。
- G11（セッション断）は #409 が受け皿の候補 [推定] なので本節から外した。

### 7.2 GAP に割り当たらない Issue（本 PFD の遷移には現れない）

| Issue | 状態 | 割り当たらない理由 |
|---|---|---|
| #893（標準ライブラリ同名ファイル） | open | 信頼境界。工程遷移の可否を変えない（#694 項目4・5 と同一脅威：調査クラスタ D） |
| #694 項目4〜10 | open | hook の信頼境界・登録・文書。遷移ではない |
| #833（gh-create-issue receipt）、N6 | open | issue-pipeline の工程外 |
| #891（agy-delegate の並行） | open | 工程外（agy は工程 role で無効：SKILL `:103`） |
| #721（karte の終了コード衝突） | open | karte CLI 契約。遷移の可否は変えない [推定] |
| #863（Codex 引き継ぎの機械側の穴） | open | S1 は「通る」側。S1 を維持する際の検査強化で、GAP ではない |
| #713（承認を一時タグで固定） | open | 承認境界の改善。遷移の可否は変えない（R9・R12 の承認集合の作り直し、G15 の承認外差分の拒否と接する） |
| #330（指摘修正ループの改善 karte system、tracking） | open | #513 の親の tracking。遷移の GAP には、G18 の Issue 列に挙げた子 #513 だけが割り当たり、#330 自体は割り当たらない。調査 §0 が統廃合の検討対象とするのは別観点（#310 の行と同じ） |
| #310（②-c をカルテ機構へ結線） | open | ②-c の fixer dispatch 契約と karte の結線（本文「#371は既存②-a〜②-dの番号を保持し、本Issueは②-cだけを更新する」）。1a/1b/2a の是正担当（G3）は扱わない。調査 §0 が #310・#330 を「統廃合の検討対象」とするのは工程契約の書換えと衝突しうるという別の観点で、本表の「遷移の GAP に割り当たらない」と両立する |
| #521（オーナー判断のフィードバックループ、トラッキング） | open | オーナー判断の捕捉・棚卸し・反映の運用ループ。遷移の可否は変えない |
| #823（変更影響面と同型根本原因探索を IR/CP へ結線） | open | IR/CP の内容の拡充。新 phase・新 ledger を作らないと本文が明記。遷移の可否は変えない |
| #825（live 検証の要否判定を CP へ接続） | open | CP の内容。遷移の可否は変えない |
| #824（Claude/Codex hook の ALLOW/DENY 対照 fixture） | open | command gate の検証基盤。再設計後の gate の回帰検出に使える（G1〜G22 の解消確認の手段） |
| #826（安全重要 verb の actor・target・OID を trusted binding へ束縛） | open | gitgate・command gate の権限境界。遷移の可否は変えないが、再設計で gitgate の入口を変える場合の制約になる [推定] |
| #831（工程に乗らない作業を Codex へ渡す経路） | open | 工程外の経路。工程遷移ではない |
| #576（公開前 remote 検証の要件の引き渡し） | open | push 前の remote 照合の要件（#538／gitgate の複数ロール push 設計へ。引き渡し先の #538（Codex supervisor 撤去）は closed）。遷移の可否は変えない |
| #869・#871・#873・#874（closing 不整合） | open | F9 以降の PR／Issue の閉じ方。遷移の可否ではない（#873 は G1 と隣接） |
| #691・#784・#785・#786・#832・#857（triage） | open | 是正ループ内の「処置方針の決定」段の自動化。遷移の可否は変えない（#691 は未実装の finding-triager） |
| #652・#897（実機検証）、#848 | open | 検証 Issue。GAP の解消確認に使う |
| #745・#752〜#756（maintainability） | open | 同じモジュール（`subagent_hooks.py`・`worktree_ledger.py`・`durable_lock.py`）の構造変更。遷移は変えない。#896 が #754・#755 の AC を引き受け済み（#896 本文） |
| #835・#838〜#842（設計発掘） | open | 本書の入力・出力先。遷移ではない |
| #368・#370（計測） | open | 再設計後の効果測定 |
| #565・#534（PF 間・auto mode 注入の契約） | open | 主文脈・Codex の指示衝突。遷移の可否は変えない [推定] |
| #607 | open | 発見元。代行運用の実例 |
| #855・#867・#887・#890 | closed | #855 は #662・#859 へ移送済み、#867 は R15 の先行試行（G18）、#887 は R3 を整備済み、#890 は F1 前の AC 点検を整備済み |

## 8. 統廃合への含意（事実のみ。決定はしない）

- **同じ判定（RC1・RC2・RC3・RC5）を扱う Issue 群**：G1〜G5・G7・G8・G13・G19 は、いずれも `issue_start/author_continuation.py`・`phase_target_binding.py`・`gate_dispatch.py`・`hook_execution.py`／`hook_early.py` の判定と起票に帰着する。該当 Issue は #662・#694 項目2・#885 と、#895 の N1〜N3。L-1（1a の非初回入口の欠落）もここに入り、文書修正 Issue（#714・#562）の対象ではない。#896 は `author_continuation.py`・`pr_rereview.py` が依存する台帳の形を変える（#896 本文「現状と根拠」）。
- **同じ機構（RC6・RC12）を扱う Issue 群**：G8〜G10・G14 は再開経路と回収・削除の結合に帰着する。該当は #662（再開の可否、L-2）、#868（作業場所）、#875（回収と削除の分離）、#859・#897（実測）。#868 本文は「材料は #662 と共有、成果は別」と書いている。
- **台帳・残留（RC7・RC8）を扱う Issue 群**：G6・G12・G22 は #559（観測1〜4）・#694 項目11(c)(d)・#714 (1)（保留の前提）・#875・#896・#858・#409 にまたがる。#858 の計画順は #859→#875（I-1）→#662→#559→#896（I-4）→#897（V）（調査 §4 B、#875 本文）で、#662 が台帳縮小（#896）より前に置かれている。#409（AgentRun ledger）は G11 の受け皿候補でもあり、#859 AC9（台帳の最小化）との関係は未確認。
- **reviewer 取り込み（RC9・RC10）**：G16・G17 は #802・#810・#375・#803・#793・#792・#894 と N4・N8、D-9・L-3。#810 項目(1)・#375・#802・N4 は同じ gate（`phase_tool_gate.py`・`karte/handoff_path.py`）を指すが、role が別である：#810 項目(1)・#375・#802・#803 は pr-reviewer、N4（R14）は plan-reviewer。pr-reviewer 側の実測・是正で plan-reviewer 固有の原因（L-3）は確定しない（調査クラスタ C）。
- **source snapshot（RC11）**：RC11 は Codex 起動（S16）だけでなく phase dispatch の再レビュー（R9・R12）にも効く。ただし R9・R12 は主文脈が承認集合を作り直す現行手順で通るので、GAP は G15（S16）だけである。承認集合の作り直しと承認外差分の拒否は #713（承認の固定）と接する。
- **停止の機械強制（G18）**：#513 の先行試行（#867・PR #862）は完了し、残りは持続的な停止の要否。#895 本文 2-3 は #513 を入力として列挙するのみ。
- **文書整合（RC14）**：G21 と D-1〜D-7・D-9 は #714・#562・N2・N7 にまたがる。D-7（主文脈の代行禁止と FBK-20261208）は文書とオーナー決定の食い違いで、コード修正の Issue は無い。
- **割り当て先の無い GAP**（§7.1：G1・G5・G7・G15、G16 のうち plan-reviewer 固有の部分）は、現状 #895 の本文・追記にしか受け皿が無い。

## 9. 網羅できなかった範囲・未確認

- 実行はしていない。すべて静的読取と他 Issue の実測記録に基づく。特に S1・S4・R9 の完走、R14 の発火条件、S11・S18 の挙動は未実測。
- `gitgate new-branch` が既存 remote branch・旧 worktree が掴む同名 branch に対してどう振る舞うか（S5・S18・R1 の代替経路）はコードを追っていない（S18 の ac-designer は #559 観測4 からの推定）。
- `codex_worktree_exec` の経路（Codex 実行者）が台帳・継続検査に及ぶ範囲は S16 以外を見ていない。read-only の Codex 入口（`issue_start/readonly_workspace.py`）の遷移は図に入れていない。managed 初回の `validate_initial_binding`・adviser の `validate_adviser_request` の内部は読んでいない。
- karte の N8 拒否条件、`ingest-reviewer` の検査詳細、`karte_notify` の通知条件は未再読。
- SubagentStart の再発火時（再開時）に `run_bind` が台帳をどう扱うかはコード未確認（#859 の「自動再開による台帳の誤束縛」は #855 調査コメントの記録で、本書では読んでいない）。
- #426 の本文は未読。#745 子 #752〜#756 は題名のみ。
- Issue の洗い出し：`gh issue list --state open --limit 400`（2026-12-08）で open 146件の題名を全件照合した。本書が番号で参照しない open Issue は照合時点で 88件（範囲表記の中の番号も未参照に数える単純照合）。issue-pipeline・issue_start・gitgate・karte・hook・reviewer に触れる候補として #802・#714・#310・#409・#826・#824・#831・#521・#823・#825・#576 の本文を読み、GAP 表か §7.2 に載せた。ほかに本文を読んだのは #662・#663・#694・#559・#513・#868・#875・#885・#896・#897・#894・#893・#891・#873。残りの未参照 Issue は題名から doc_system・review_system 本体・maintainability（工程外の領域）・ISO 25010・feedback 運用等と判断した（本文は読んでいない）。
- `origin/issue-607-agy-daily-use` 上の FBK（`FBK-20261208-issue-pipelineは全面再設計してから直す` 等）は写し以外を読んでいない。
- architecture-recovery の手順 4 後半（DFD・補助依存図）、7（ADR 判定）、8（ドリフト再照合）は実施していない。手順 9（独立レビュー）は round 1 の是正（`pfd-gap-fix-r1.md`）、再レビュー round 2（`pfd-gap-review-r2.md`）、round 2 の是正（`pfd-gap-fix-r2.md`）、再レビュー round 3（`pfd-gap-review-r3.md`）、round 3 の是正（`pfd-gap-fix-r3.md`）まで行った（round 3 是正後の再レビューは未実施）。本書は #839/#840 の成果物ではない。

## 10. 既知の残件（r4）

追記：Claude Code (AI)（凍結処置の担当・作成者／各レビュー担当／各是正担当と別文脈）、2026-12-09。オーナー決定 Q4-A（`tmp/issue-895/triage-r2.md`「Q4」）に従い、再レビュー round 4（`tmp/issue-895/pfd-gap-review-r4.md`）の finding F-895-PFD-24〜28 を、**図・既存の表を直さずに**本節へ残件として記録する。本節の記述は、§2.1・§2.3 の図、§3.3 の S12・S18 の行、§4.1 D 表、§6 G6・G21、§1 の注と食い違う箇所について**それらより優先する**。根拠の file:line はすべて HEAD `b24c5035` で再確認した。§9 末尾の「round 3 是正後の再レビューは未実施」は、round 4 の実施（上記）により古くなっている。本節は別文脈で照合した（`tmp/issue-895/pfd-gap-freeze-check.md`、finding F-895-FRZ-01・02）。その是正（別文脈、`tmp/issue-895/pfd-gap-freeze-fix.md`）を 10.2〜10.5 に反映済み。是正後の再照合は別文脈で実施し clean（新規 finding 0件、`tmp/issue-895/pfd-gap-freeze-check.md` 末尾「再照合（是正後）」。この1文は主文脈 Claude Code (AI) が 2026-12-09 に更新）。**本文書はこの状態で凍結する。**

### 10.1 S12（live の台帳外 agent による UNCLAIMED）の行き先（F-895-PFD-24）

- **正しい事実**：S12 の UNCLAIMED は定義上すべて live（実行中）の台帳外 agent の worktree である。主文脈がコマンドで解消できる経路は文書に無い。手動解放（`worktree-release --force-uncollected`）は「現在 live の dispatch が所有する worktree を対象にしない」。live の UNCLAIMED の回復手順はどの文書にも無い [文書：規定なし]。したがって as-is の S12 は、LEDGER_ERROR と同じく「主文脈は STOP して報告する（MS／N3）」側である。live の agent の終了を待てば孤児の UNCLAIMED（S 番号なし）になり release で解消できる、というのは [推定] の経路である。deny 文言は live かどうかを区別せず release を案内する。
- **図との食い違い**：§2.1 `G0 → MR`（`✕ RESIDUE（S17）/ UNCLAIMED（S12）`）と §2.3 `Z0 → NM`（`✕ S17 RESIDUE / S12 UNCLAIMED`）、および §2.3 の図の下の注「S12 は Z0 から NM への拒否辺に」は、S12 を主文脈が解消できると読める。MR のノード文言自体は「S12 の live な台帳外 agent は解放対象外」と書いており、辺とノードが食い違う。MR／NM への UNCLAIMED の辺は**孤児の UNCLAIMED（S 番号なし）だけ**に当たると読み替える。
- **根拠**：`.ai/troubleshooting/issue-pipeline.md:20`（UNCLAIMED の解消コマンド）、`:23`（live の dispatch が所有する worktree を対象にしない）、`issue_start/gate_residue.py:84-90`（deny 文言は無条件に release を案内）、`issue_start/worktree_ledger.py:784,788`（unclaimed＝ディスク上の worktree − claimed）、本書 §3.3 S12 の定義。
- **影響する ID**：S12、S17（同じ拒否辺）、G12（S12：止めない）、RC7・RC8、§2.1 MR、§2.3 NM。
- **申し送り先**：2b の対応表（S12 の as-is を「回復手順が文書に無い→STOP して報告」として入力する）。2b で G12 を設計するとき、現行の回復主体を「主文脈が release で解消」としない。

### 10.2 ZS18 の通過辺（F-895-PFD-25）

- **正しい事実**：issue-fixer は継続検査を持たないので、旧 worktree が片付けられた後（NM の手作業、または 10.4 の watcher による解放の後）に再 dispatch したときの adopt-branch の結果は、片付けの後に残るローカル ref の tip で分かれる。`worktree-release` はローカル ref を、tip が fetch した remote の tip に含まれるときだけ削除する。
  - ローカル ref が残っていない、または残っていても tip が remote と一致し、掴む worktree が無い → 通る [推定：後者は `adopt_local.py` が stray ref を削除して続行する]。
  - 旧 worktree に未 push の commit があった等で、残ったローカル ref の tip が remote と違う → 片付けの後も `BRANCH_ADOPT_LOCAL_EXISTS`（掴んでいる主体なし）で失敗する [推定]。troubleshooting は「内容を確認せずに消さない」とだけ書き、確認後の手順は無い [文書：規定なし]。主文脈は STOP して報告する側（→N3 相当）になる。§3.3 S18 の「#559 観測4 のローカル ref 残留で失敗しうる」はこの分岐に当たり、本項はそれを打ち消さない。
  - §2.3 の ZS18 には拒否の辺しか無いが、as-is の結論の集合は「issue-fixer：片付け前は拒否（→NM）、片付けの後は tip が remote と一致すれば通る [推定]／tip が違えば拒否（→N3 相当）[推定]」「ac-designer：拒否（→N3）」である。ZS18 → S0（S18 issue-fixer、片付け後・tip 一致）の通過辺と、ZS18 → N3（S18 issue-fixer、片付け後・tip 不一致）の拒否辺があるものとして読む。
- **根拠**：`gitgate/adopt.py:40-41`（`_check_local` → `_checkout` の順）、`gitgate/adopt_local.py:14-50`（`:18-27` tip 不一致なら主体なしで `BRANCH_ADOPT_LOCAL_EXISTS`、`:31-47` 掴む主体ありで同コード、`:48-50` どちらでもなければ stray ref を `git branch -D` して続行）、`gitgate/worktree_release_flow.py:21,58-59,93-94`（release は既定でローカル ref の片付けを呼ぶ）、`gitgate/worktree_branch_cleanup.py:10`（tip が remote の tip に含まれるときだけ削除）、`.ai/troubleshooting/issue-pipeline.md:59`（issue-fixer は主体別の処置の後に dispatch し直せる）、`:64`（tip が origin と違う：内容を確認せずに消さない）、本書 §3.3 S18。
- **影響する ID**：S18、G6、§2.3 ZS18・NM・Z0。§2.3 の他の判定ノード（ZS1・ZA・ZS67・ZS13）は r4 の確認で §3.3 と一致している。
- **申し送り先**：2b の対応表（S18 の as-is の経路トレース）。

### 10.3 S18 のエラーコード、および文書の食い違い（D 表候補 1）（F-895-PFD-26）

- **正しい事実**：旧 worktree が branch を掴んだまま issue-fixer を再 dispatch すると、adopt-branch は `BRANCH_ADOPT_LOCAL_EXISTS` で失敗する（ローカル ref の tip が remote と一致すれば失敗文言に掴んでいる主体が載る。tip が違えば主体の判定より先に主体なしで失敗する：`adopt_local.py:18-27`）。`_check_local` が `_checkout` より先に走り、旧 worktree が branch を掴んでいれば必ずローカル ref があるので、`adopt_checkout.py` の `BRANCH_ADOPT_ALREADY_CHECKED_OUT` には到達しない。§3.3 S18 の「`BRANCH_ADOPT_ALREADY_CHECKED_OUT` になる」と根拠欄の `gitgate/adopt_checkout.py:14-16` は、`BRANCH_ADOPT_LOCAL_EXISTS`（`adopt.py:40` → `adopt_local.py:14-45`）に読み替える。
- **D 表候補 1（文書間・文書とコードの食い違い）**：
  - 規定 A：`.claude/skills/issue-pipeline/SKILL.md:133`「`adopt-branch` が `BRANCH_ADOPT_ALREADY_CHECKED_OUT` で失敗した場合や worktree が残留した場合は、troubleshooting の回収手順を主文脈で行う」。
  - 規定 B：`.ai/troubleshooting/issue-pipeline.md:27`（`running` のまま残った worktree では後続の adopt-branch が「必ず `BRANCH_ADOPT_LOCAL_EXISTS` で失敗する」）、`:53`（`BRANCH_ADOPT_LOCAL_EXISTS` 節）、`docs/tools/gitgate-base-integration.md:62`、コード `gitgate/adopt.py:40-41`・`gitgate/adopt_local.py:14-45`。
  - 本書の D 表には入れていない（D-1〜D-7・D-9 のまま）。G21・RC14・§8 の「D-1〜D-7・D-9」の範囲も変えていない。2b の対応表では、この1件を G21 の対象に加えて扱う。
- **未実施の同型点検**：本書が引く他の gitgate のエラーコード（`WORKTREE_LIVE`、`WORKTREE_PATH_SHAPE_INVALID` 等）が、引用した行より前の検査で別のコードに置き換わらないかの確認は行っていない。2b で経路トレースするときに確かめる。
- **影響する ID**：S18、G6、G21、RC14、§4.1 D 表、§8「文書整合（RC14）」。
- **申し送り先**：2b の対応表（D 表候補として G21 の入力に加える）。

### 10.4 S18 の as-is：watcher の掃引経路と「回収・解放できない」の文言（F-895-PFD-27）

- **正しい事実（watcher の経路）**：レートリミット・セッション上限で `running` のまま残った worktree には troubleshooting に専用の節があり、「**通常は手作業が要らない**」とする。レートリミット復帰の watcher が `worktree-sweep-abandoned --no-live-dispatch` を1度だけ実行し、`running` の entry を次のように処置する。
  - handoff があり、回収後に作業ツリーが clean → 解放（`released`、削除だけ遅れれば `release-pending`）。
  - handoff が無く、作業ツリーが clean かつ HEAD が `origin/<branch>` に含まれる → 解放（`released`、`collected_to` は空）。
  - それ以外 → 解放しない。git が `locked` と報告したものは `running` のまま（`kept-locked`）、ほかは `stale`（`kept-unresolved`／`kept-unsafe`／`kept-error`）。
- **S18 への当てはめ**：
  - 掃引で `released` → issue-fixer はそのまま再 dispatch できる。adopt-branch の結果は 10.2 と同じくローカル ref の tip で分かれる。handoff の無い解放は HEAD が `origin/<branch>` に含まれることを条件にするので、release がローカル ref を削除し通ることが多い [推定]。handoff がある解放は push を条件にしない（troubleshooting `:31`）ので、未 push の commit が残っていれば tip が remote と違い、`BRANCH_ADOPT_LOCAL_EXISTS`（主体なし）で失敗する（→N3 相当）[推定]。ac-designer は解放されても new-branch の失敗見込みは残る [推定：#559 観測4]。
  - 掃引で `stale` → RESIDUE として S17 と同じ解消（NM）へ。
  - `kept-locked`、または watcher の処置が及ばない場合（観測範囲は watcher に渡された単一ペインに限られる。`CLAUDE_RL_SWEEP_WORKTREES=0` で掃引を止めた環境）→ 本書 §3.3 S18 の「詰まる」と、主文脈の手作業の片付け（forget→release）。troubleshooting は手作業を、掃引で処置されなかったときの従来の手順と位置づけている。
  - §2.3 の `Q3 → Q4`（watcher の掃引）は S4 にしか結ばれていないが、S18 にも同じ経路があるものとして読む。§3.3 S18 と §6 G6 の as-is（「主文脈の手作業の片付けの後に再 dispatch」だけ）は、上記の分岐で読み替える。to-be（§5.1 の S3・S18）は変えない。
- **正しい事実（文言）**：§3.3 S18 の冒頭「`collect-worktree` は `WORKTREE_LIVE` で拒否するので回収・解放できない」は、D-3 と同じく「`collect-worktree` による回収はできない／`worktree-forget` → `worktree-release --force-uncollected` による片付け（解放）はできる（`collected_to` は空）」と読み替える。
- **根拠**：`.ai/troubleshooting/issue-pipeline.md:25-41`（`:27` LOCAL_EXISTS、`:29`「通常は手作業が要らない」、`:31-33` 処置の分岐、`:35` 観測範囲と `CLAUDE_RL_SWEEP_WORKTREES=0`、`:37` handoff の無い解放は `collected_to` 空、`:41` 手作業は従来の collect／forget→release）、`gitgate/worktree_sweep.py:16-20`（`running` の entry が掃引対象）、`gitgate/adopt_local.py:14-50`、`.ai/troubleshooting/issue-pipeline.md:70-75`（forget→release の手順）、`.ai/skills/issue-pipeline/SKILL.md:221`（継続検査の対象外の role は既存の回収・解放の契約で同じ構成で再 dispatch）、`.claude/skills/issue-pipeline/SKILL.md:172`。
- **影響する ID**：S18、S3（同じ掃引経路。r4 の確認で S3 の「拒否」は `.ai/skills/issue-pipeline/SKILL.md:223` と一致）、S4、G6、D-3、§2.3 Q3・Q4・ZS18。
- **申し送り先**：オーナー確認時の前提（`tmp/issue-895/triage-r2.md` (C) の 2b 行「S3・S18 の自動化」を聞くときは、本項の watcher の経路を前提として添える）。2b の対応表（S18・G6 の as-is）。

### 10.5 README の UNCLAIMED 定義（D 表候補 2）（F-895-PFD-28）

- **正しい事実**：UNCLAIMED の判定に使う claimed 集合は `running｜stopped｜release_pending` である（§1 の注と同じ）。ところが文書 `.claude/hooks/README.md:765` は `ISSUE_START_WORKTREE_UNCLAIMED` の条件を「ディスク上の `agent-*` が `running` / `stopped` のどれにも紐づかない」と書き、release_pending を落としている。§1 の注は同じ食い違いを「コード内の注記（docstring）の食い違いで、契約文書の食い違い（D 表・RC14）には含めない」としたが、README は文書なのでこの区分は当てはまらない。
- **D 表候補 2**：
  - 規定 A：`.claude/hooks/README.md:765`（UNCLAIMED＝`running` / `stopped` に紐づかない）。同じ表の `:766` は本書が LEDGER_ERROR の [文書] 根拠に使っている。
  - 規定 B：`issue_start/worktree_ledger.py:784,788`（`claimed = running | stopped | release_pending`。`:742-747` に release_pending を含める理由、Issue #464）。
  - 同種の docstring の食い違い（`issue_start/gate_residue.py:46-48`、`issue_start/worktree_ledger.py:765-766`）は §1 の注のとおり D 表の外に置く。investigation N5（`tmp/issue-895/investigation-report.md:58,220`）は docstring の食い違いだけを記録しており、README `:765` の食い違いを含まない。investigation-report.md は Q4-A の凍結の対象外なので本処置では書き換えず、本項を N5 の補足として扱う（申し送り先は下記）。
  - 本書の D 表・G21・RC14・§8 の範囲は変えていない。2b の対応表では、この1件を G21 の対象に加えて扱う。
- **影響する ID**：G21、RC14、RC8、S12、S17、§1 の注、§4.1 D 表、§8「文書整合（RC14）」。
- **申し送り先**：2b の対応表（D 表候補として G21 の入力に加える。investigation N5 を UNCLAIMED の定義の入力に使うときは、本項を併せて読み、README `:765` の食い違いを落とさない）。
