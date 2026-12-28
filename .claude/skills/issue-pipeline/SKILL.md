---
name: issue-pipeline
description: Orchestrate GitHub Issues through investigation, verification design, solution planning, Red tests, implementation and independent phase reviews. The main thread dispatches separate contexts, records owner decisions and reports blockers for owner manual merge. NOT for authoring doc-system-v2 nodes (use spec-pipeline / impl-design-pipeline).
---

> **共通本文（必読）**: [`.ai/skills/issue-pipeline/SKILL.md`](../../../.ai/skills/issue-pipeline/SKILL.md)。実行前に必ず読み、Claude Code 固有の起動・権限・hook 制約を追加適用する。

設計判断の根拠は [issue-pipeline の canonical rationale](../../../.ai/rationale/issue-pipeline.md) を必要なときだけ参照する。
Claude 固有の rationale pointer は [`.claude/rationale/issue-pipeline.md`](../../rationale/issue-pipeline.md) である。
worktree／handoff の回復手順は [issue-pipeline の troubleshooting](../../../.ai/troubleshooting/issue-pipeline.md) を必要なときだけ参照する。

## Claude Code 固有の dispatch 契約

- **Issue #523 捕捉**：dispatch 前後のオーナー判断で AI 推奨を覆したら、主文脈がその場で逐語・推奨・差分・根拠を `feedback_ledger new-entry` へ保存する。`waived` / reviewer scope の覆しは実在する FBK ID を `karte decide --override-ref` に渡す。レビュー/実装ロールへ台帳の著作を委譲しない。処置順・STOP・merge 等の機械非可視判断は主文脈の記録契約（fail-open）とする。詳細・復旧は共有 SKILL ②-c と `karte/README.md` を参照。
- **#801 AC契約**：主文脈は2bのreviewer起動前に元IssueのAC全文をsnapshotとして凍結し `karte activate ... --phase implementation --ac-snapshot-file <ファイル>` に与える。Claude reviewerはAC全件のSummaryとfindingをhandoffへ記入し、Codex reviewerはwrapperが注入した同一snapshotを審査する。AC判定付きの2bレビューの受理後は共通本文「レビュー受理後のAC後退確認」に従う。2aの `karte activate ... --phase test_design` と構造化findingの取り込みは従来どおり。clean後のACcheckbox更新は**主文脈のみ**が本文再取得・snapshot照合・更新後read-backを行う。文言変更やチェック取り外しは自動実施しない。


- 主文脈だけが `AskUserQuestion` を持ち、これを使ってオーナーの判断を仰ぐ。処置順の確定・先送り可否・スコープ拡張の起票要否・`scope` の覆し・`disposition` の決定はいずれもオーナーが決めるのであって主文脈が決めるのではない（`.ai/skills/issue-pipeline/SKILL.md`「役割分担」）。主文脈が担うのは原案の作成、`AskUserQuestion` での伺い、得られた決定の記録と実行である。`issue-implementer`、`issue-fixer`、`pr-reviewer` は `AskUserQuestion` を持たず、非対話で STOP 報告する。
- `.claude/hooks/issue-start-gate.sh`、`agent-command-gate.sh`、worktree／karte の hook が有効な managed path を使い、契約エラーは迂回せず fail-close する。
- 実装は `issue-implementer`、レビューは `pr-reviewer`、レビュー是正は `issue-fixer` に分ける。review が clean の場合も AI は fresh blocker report を作ってオーナーへ渡し、merge はオーナーが手動で行う。native deny は直接形の merge command prefix を拒否し、global option／wrapper／API／検査可能な間接実行は両 PF の共有 command hook が判定する。reviewer は push もできない。
- エージェント定義の変更後は、変更後の契約を前提にせず、各 dispatch の実際の STOP 理由・受理形状を観測して適用契約を確認する。

### `ac-designer` dispatch（`ISSUE_START_BINDING_V1` marker ＋ `isolation: "worktree"`）

この dispatch の前に、主文脈は共通本文の「作成工程（1a/1b/2a）」に従って AC の点検記録を照合する。独立点検が必要なら [gh-create-issue の「AC の独立点検を依頼する」](../gh-create-issue/SKILL.md#ac-の独立点検を依頼する) の `Explore` 起動手順を使う。

`Task`/`Agent` dispatch の `tool_input.prompt` に、次の marker 行をちょうど1つ含める。欠落・重複・値の不正はいずれも hook が dispatch そのものを deny する。

```
ISSUE_START_BINDING_V1={"entrypoint":"issue-pipeline","repository":"OWNER/REPO","issue":N,"branch_name":"BRANCH","base_ref":"DEFAULT","base_oid":"40-HEX","base_pr":null}
```

exact 7 field（過不足はどちらも拒否）：`entrypoint`（常にリテラル `"issue-pipeline"`）／`repository`（`OWNER/REPO` 正規化）／`issue`／`branch_name`／`base_ref`（既定ブランチ名）／`base_oid`（fresh fetch 済み exact 40 桁 hex）／`base_pr`（stacked branch のときだけ OPEN PR 番号、それ以外 `null`）。
`branch_name`/`base_ref`/`base_oid`/`base_pr` は後続の `python3 -m gitgate new-branch` へ渡す値と同じにする。同じ dispatch に `isolation: "worktree"`（`Task`/`Agent` のパラメータとして渡し、prompt 本文には書かない）を渡す。

`handoff_path` は主文脈が作業ツリールート相対で採番して渡す：
`tmp/_handoff/ac-designer--issue-<N>[-<suffix>].yaml`。絶対パスは渡さない。同一 Issue の複数ラウンドは `<suffix>` で分ける。handoff 回収は troubleshooting の手順に従う。

### 工程の入力と独立レビュー束縛（全工程必須）

managedな初回1aにも、後続のphase dispatchにも、別行で次をちょうど1つ付ける。

```text
ISSUE_PHASE_INPUT_V1={"binding_file":"tmp/phase-input.json","approval_file":"tmp/phase-approval.json"}
```

bindingは信頼された主文脈が用意し、producer/Issue/run/target/入力digest/OIDとartifact実bytesのdigestを束縛する。
初回調査・1aはraw Issue snapshotとinvestigation起動/省略理由を束縛する。
approvalはrecipient/run_id/issue/target_key/snapshot_oid/context_id/owner_approved/reviewsを持ち、1bには1a、
2aには1a/1b、2bには1a/1b/2aの独立clean receiptを要求する。
各receiptはphase、reviewer、producer_context、review_context、artifact、artifact_digest、statusを持つ。
承認済みTD/TC/ADR/実装の差分がある場合はsource_changes（正確なpath→sha256、commit済み削除はnull）
をbinding.expectedへ付ける。過去receiptを書き換えず、進行承認と独立レビュー済みartifact bytesを別に照合する。
同じコンテキストの著作とレビュー、別run/Issue/target/snapshot、古い入力、digest不一致は拒否される。
review capture本体は #375 の責務であり、主文脈の期待値をreviewerの自己承認に置き換えない。

後続の著作ロール `change-planner` / `test-writer` / `issue-implementer` は、phase用の入口を使う。

```text
ISSUE_PHASE_BINDING_V1={"issue":N,"round":R,"branch_name":"BRANCH","repository":"OWNER/REPO","expected_oid":"40-HEX","handoff_path":"tmp/_handoff/<role>--issue-N-phase.yaml"}
```

exact 6 fieldsと `isolation: "worktree"` を維持する。handoffは本体artifactを含めず短い完了receiptとする。
read-onlyの `issue-investigator` / `plan-reviewer` / `pr-reviewer` / `adviser` は共有作業面を読み、
branch/handoff markerと所有台帳起票は持たないが、ISSUE_PHASE_INPUT_V1の入力・承認束縛は必須。
直接Write/Edit/NotebookEditも拒否し、出力の保存は信頼された呼び出し元のcapture経路を使う。
実行者は共通本文「既定実行者」で決まる。`plan-reviewer` / `pr-reviewer` はClaude固定、
`issue-investigator` / `adviser` はCodex既定で、Claudeで実行するのは上限の証拠による切替か、オーナーの明示判断があるときだけとする。
Claudeで実行する場合はその共有作業面でnative dispatchする。Codexで実行する場合はClaudeのroleをdispatchせず、主文脈が
`python3 -m issue_start.readonly_workspace` を実行して、同一repo/HEADの登録済みlinked作業面へ
binding/approval/promptとtmp入力だけを転送する。binding/approval/prompt/outputには
repo相対のtmp配下pathを使い、`-C`と`--source`には絶対pathを渡す。
この入口はISSUE_PHASE_INPUT_V1のnative availability・入力承認を検査し、D1/profile pin、
project trust、D5/cwd一致を保ったexecutorをlinked cwdで起動する。
専用入口は主文脈専用であり、read-only担当の再委譲や任意cdの許可にはしない。

初回ac-designerだけがnew-branchを使い、著作者は自分の永続成果物をcommit/pushする。
worktree受渡しは `FBK-20261017-工程別worktreeへ同一branchを継承する` に従う。
主文脈は前作者の完了receiptを確認し、本人のcommit/pushとremote exact OIDを照合する。
前作者終了後に既存 `collect-worktree --entry <ID>` でreceiptを回収し、`released` まで確認する。
`release_pending` / running / stopped のまま次作者を起動しない。使用中worktreeを奪取しない。
主文脈が回収実bytesのsha256と台帳entry IDを次作者promptへ追加する。

```text
ISSUE_PHASE_PREDECESSOR_V1={"entry_id":"wl-...","receipt_sha256":"64-HEX"}
```

hookは同Issue/branchの最新owner、直前role、回収receipt bytes、解放済み台帳、remote exact OIDを照合する。
直前roleの例外は、上限で止まった同じroleの再dispatchだけで、回収receiptの `status: stop`・`stop_kind`・block scalarの
`stop_reason` で判別する。`stop_kind: codex-limit` は `test-writer`／`issue-implementer` のCodex実行者の上限（下記「Codex 実行者経路」）、
`stop_kind: claude-limit` は `change-planner`／`test-writer`／`issue-implementer` のClaude自身の上限（台帳entryが `stopped`／`stale` のときだけ主文脈が書く。
`running` のまま残ったときは再dispatchできずオーナーへ打ち上げる。共通本文「Claude の role 自身が上限で止まったときの再投入」）を示す。
hookが検査する作業面はhookプロセスのcwd、つまり主文脈のセッションcwdである。
主文脈は登録済みlinked作業面をこの用途に使い、primary checkoutは使わない。
1. EnterWorktree等でセッションcwdをそのlinked作業面へ移す。Bashの `cd` では移さない。
2. 作業面がcleanであることを確かめ、`git fetch origin BRANCH` の後に `git switch --detach OID`
   （OIDは `expected_oid`）を実行する。
3. `ISSUE_PHASE_INPUT_V1` のbinding/approvalはcwd基準の相対pathで読まれるので、その作業面の `tmp/` 配下に置く。
   primaryの `tmp/` に置いたファイルは読まれない。
4. その作業面から次作者を起動する。

hookはdetachedだけを受理し、対象branch上と別名branch上は入口で `ISSUE_START_PHASE_TARGET_INVALID` として拒否する。
作業面がdetachedでも、primary checkoutを含む他のworktreeが対象branchを掴んでいれば、掴んでいるpathを示して同じreasonで拒否する
（`git worktree list` が失敗して判定できないときも拒否する）。
対象branchを掴んだまま通すと次作者のadopt-branchが使用中branchとして必ず失敗し、hookが起票した失敗作者のentryが
最新ownerとして残るため、そのbranchでは継続できなくなる。入口での拒否は台帳起票の前なので、detachして出し直せる。
read-onlyのCodex経路（`issue_start.readonly_workspace`）はprimaryから起動する。主文脈はExitWorktree等で
作業面を残したままprimaryへ戻ってから実行し、後続作者を起動するときに作業面へ入り直してdetachを確かめる。
この作業面には `agent-<id>` 以外の名前を付ける。台帳entryを持たないのでgitgateのrelease系verbで消さない
（`worktree-release` は `.claude/worktrees/agent-<id>` 形しか受理せず、他の形は `WORKTREE_PATH_SHAPE_INVALID` で拒否する）。
次作者を別の `isolation: "worktree"` で起動し、本人が6field bindingの値を使って
`gitgate adopt-branch BRANCH --repository OWNER/REPO --expected-oid OID` を実行する。
失敗時はSTOPし、使用中branch拒否を迂回しない。独立reviewとowner承認を毎工程で維持する。
native入口は有効。Codex新profileの実dispatch成功はmerge後のverification Issueで検証し、
D1のorigin/main pin、D5のcwd一致、agy無効を維持する。
旧implementerへのmanaged新branch dispatchを使って工程を飛び越えてはならない。
STOP/availability拒否を生gitや別entrypointで迂回しない。

### `issue-fixer` dispatch（`ISSUE_FIX_BINDING_V1` marker）

`issue-implementer` と同様、次の marker と `isolation: "worktree"` を欠く dispatch は hook が呼び出し自体を deny する。

```
ISSUE_FIX_BINDING_V1={"issue":N,"round":R,"branch_name":"BRANCH","repository":"OWNER/REPO","expected_oid":"40-HEX","handoff_path":"tmp/_handoff/issue-fixer--issue-N-fixR.yaml"}
```

exact 6 field：`issue`／`round`（1始まり。レビューを挟むごとに進め、減らさない。上限による切替の再 dispatch は同じ値）／`branch_name`（既に PR が開いているブランチ名）／`repository`（`gitgate adopt-branch --repository` に渡す値）／`expected_oid`（remote 先端 exact 40 桁 hex）／`handoff_path`。
`isolation_only` 区分では shape・isolation・marker だけを検証する。

- **メインワークツリー（primary checkout）のブランチは切り替えない**。fixer dispatchは作業面のHEAD検査を持たないのでdetachも要らない。工程作者dispatchのdetachは上記のlinked作業面で行い、primary checkoutには及ばない。`issue-fixer` は自分の worktree で `python3 -m gitgate adopt-branch <branch> --repository <repository> --expected-oid <expected_oid>` を実行して PR ブランチを取得する。
- **レビュー結果を先にカルテへ取り込む**（dispatch 前）：`python3 -m karte ingest-review --issue <N> --round <R> --from <repo-root 配下のパス>`。これは主文脈が実行する。
- **カルテのパスは渡さない**。渡すのは `{issue, round}` だけで、`issue-fixer` は `python3 -m karte <verb> --issue <N> --round <R>` で触る。
- `adopt-branch` が `BRANCH_ADOPT_ALREADY_CHECKED_OUT` で失敗した場合や worktree が残留した場合は、troubleshooting の回収手順を主文脈で行う。

### 旧policy PRのfixer後再レビュー（native専用）

新2.0工程のPRは通常の `ISSUE_PHASE_INPUT_V1` とVD/CP/TD独立レビュー・owner承認を使う。
旧1.0運用で作成済みのOPEN PRだけ、trusted mainが次の専用入力でnative `pr-reviewer` を呼べる。
これはmarker欠落時の許可やlegacy自己申告ではなく、客観証拠を検査するread-only互換契約である。

```text
ISSUE_PR_REREVIEW_V1={"repository":"OWNER/REPO","issue":N,"pr":P,"branch_name":"BRANCH","expected_oid":"40-HEX","fixer_entry_id":"wl-...","receipt_sha256":"64-HEX"}
```

1. 主文脈は同repoのOPEN PRのbranch/head OIDを取得する。fixer本人のcommit/pushと完了receiptを確認し、
   fixer終了後に既存collect/releaseを完了する。最新branch ownerがreleasedのfixerでなければ起動しない。
2. 主文脈は台帳 `collected_to` の実ファイルbytesからsha256を計算し、Issue/PR/branch/OIDとentry IDを渡す。
   reviewerは共有base作業面で起動し、`isolation`、checkout、cd、別作業面準備は追加しない。
3. hookはfresh GitHub repo default、remote exact OID、fetchしたdefaultのfirst-parent履歴から
   policy major 1→2の実導入commitと時刻を導出する。未導入・取得不能・履歴不明なら拒否する。
   PR作成が導入より前、PR head treeがpolicy1.0、新工程artifactなし、導入commit非祖先を要求する。
   ac-designer/change-planner/test-writerの同branch台帳履歴があれば通常phase契約を要求する。
4. hookはsame-repo OPEN、branch/head SHA、remoteとfetchしたPR commit tree、最新fixerのIssue/解放/実receiptを照合する。
   base共有面にtracked変更や承認外未追跡sourceがあれば拒否する。PR exact OIDとbase作業面HEADを混同しない。
5. reviewerは従来の `gh pr view` / `rtk gh pr diff --no-compact` / `gh pr checks` でPRを審査する。
   取得前後にhead OIDを期待値へ照合し、更新されたらSTOPして主文脈へ返す。
   `gh pr checkout` は禁止のまま。手元テストはbase側の仮説確認でありPRテスト成功へ計上しない。

専用markerとphase markerの混在、他roleへの専用marker、欠落markerは拒否する。
この入口はnative read-only再レビューだけに限定し、Codex executorのbinding/profile例外へ拡張しない。
Codex新profileと製品live dispatchの実測は #652 で追跡し、unitのhook受理を実dispatch成功と報告しない。

### Codex 実行者経路（Claude Code 固有・Issue #538）

Codex 既定のロール（`issue-investigator`・`test-writer`・`issue-implementer`・`issue-fixer`・`adviser`）の作業は、linked worktree で元ロールの権限を維持したCodexが実行する。書込ロールは自分でCodexを起動し、read-only ロールは主文脈の専用入口がCodexを起動する（下の箇条書き）。Claude 固定のロール（`ac-designer`・`change-planner`・`plan-reviewer`・`pr-reviewer`）は Codex 実行者を使わない。どのロールがどちらかは共通本文「既定実行者」を正とする。read-only roleは編集profileを使わない。経路は `python3 -m codex_worktree_exec`（`codex exec -C <worktree>` の薄いラッパー）だけで、契約は `docs/methods/codex-workspace-binding.md` を正とする。

- **書込ロール（`test-writer`・`issue-implementer`・`issue-fixer`）の既定は、主文脈が dispatch prompt に Codex 実行者とモデル・推論予算を書くことで指定する。** 例：`Codex 実行者: --model <モデル> --reasoning-effort <low|medium|high|xhigh|max>`。選定はリスク信号表に従い、Codex 側のモデル名と推論予算は `.ai/Individually-managed-lists.md`「Bloom の model mapping」の Codex 行で写像する。書かなければロールは自分で著作・実装・是正するが、主文脈が書かずに dispatch してよいのは、上限の証拠による切替の再 dispatch と、オーナーが明示判断した場合だけである。
- **read-only ロール（`issue-investigator`・`adviser`）の既定では、主文脈が `python3 -m issue_start.readonly_workspace` を実行し、その入口が Codex を起動する**（上記「工程の入力と独立レビュー束縛」）。この経路では Claude のロールを dispatch しない。切替またはオーナー判断で Claude のロールを native dispatch するときは Codex 実行者を指定せず、ロールは Codex を起動せず自分で調査・回答する。この経路の実 dispatch は未実測である（#652）。
- **Claude 固定のロールの dispatch prompt には Codex 実行者を書かない。** gate と `codex_worktree_exec` はこれらのロールの起動形も受理するので、機械では止まらない。規律として守る。
- dispatch の marker・`isolation: "worktree"`・`handoff_path` の契約は変わらない。commit・pushは許可された著作ロール、PR作成はissue-implementerが行い、Codexは行わない。新ロールは `--binding-file` を指定する。`issue-fixer` は karte の診断を済ませてから起動する。
- **主文脈は自分でラッパーや `codex exec` を起動して実装・是正を代行しない。** 主文脈の起動は gate のロール専用層の対象外で機械では止められないため（設計の暫定決定 D7）、規律として守る。
- Claude のロール自身がレートリミットやセッション上限で止まったら、Codex のモデル・推論予算も含めて同じ構成で同じロールを再 dispatch する。`change-planner`／`test-writer`／`issue-implementer` では、止まったロールの台帳 entry が `running` のまま残る主な経路（handoff を書く前に止まった）は同じブランチで再 dispatch できないので、receipt を書かずにオーナーへ打ち上げる（`collect-worktree` は `WORKTREE_LIVE` で拒否し、`worktree-forget`→`--force-uncollected` で解放しても継続検査が拒否する）。handoff の無い entry が `stopped`／`stale` になるのは、SubagentStop ではなく、レートリミット復帰の掃引が解放せずに `stale` で残したとき（`.ai/troubleshooting/issue-pipeline.md`）である。entry が `stopped`／`stale` のときに限り、主文脈が止まった作業ツリーに未 commit・未 push の変更とロールの handoff が無いことを確かめ、その `handoff_path` に `status: stop`・`stop_kind: claude-limit`・上限の逐語を書いた `stop_reason` の receipt を新しく書き、`collect-worktree` で回収・解放してから、`ISSUE_PHASE_PREDECESSOR_V1` に entry ID と receipt の sha256 を渡して再 dispatch する。条件を満たさなければ書かずにオーナーへ打ち上げる。手順は共通本文「Claude の role 自身が上限で止まったときの再投入」に従う。
- **Codex 実行者が上限で止まったら、書込ロールは handoff に `status: stop`・`stop_kind: codex-limit`・上限の証拠（Codex の出力の逐語）を書いた `stop_reason` を記録して STOP を返す。** handoff は marker の `handoff_path` が指すファイルで、`test-writer` は完了 receipt に書く（様式は共通本文の各ロール契約「出力とハンドオフ」）。主文脈が逐語を確かめる場所はこの1か所である。ロールは自分で実行へ切り替えない。主文脈が逐語を確かめて切替の記録に残し、オーナーの判断を待たずに同じロールを `Codex 実行者:` の行なしで再 dispatch する（オーナーへの報告は事実の通知）。read-only 経路では、入口を実行した主文脈が出力から逐語を確かめて記録し、同じロールを native dispatch する。marker・`isolation: "worktree"`・回収と解放の契約は変わらない。`test-writer`／`issue-implementer` の再 dispatch では、`ISSUE_PHASE_PREDECESSOR_V1` に止まったロールの entry ID と回収 receipt の sha256 を渡し、継続検査は上の3欄を確かめて同じロールを通す。`stop_kind` は引き継ぎ commit を済ませたか未 commit の変更が無かった STOP にだけ付くので、欄の無い receipt はオーナーへ打ち上げ、主文脈は欄を書き足さない。引き継ぎ commit の後の OID・`source_changes`・`context_id`・`handoff_path` の作り直しと、完走が未実測であることは共通本文「Codex 実行者が上限で止まったときの切替」に従う。
- **未 commit の変更が残ったら、書込ロールが差分とテストで確かめる。** 依頼範囲内なら、テストが赤くても commit・push してから STOP を返し、主文脈は切り替えて、切替後のロールが続きから行う。コミットメッセージは、本文の末尾に `Handover: codex-limit` と `Tests: red-unfinished`／`Tests: red-intended`／`Tests: green` のどれか1行を置く（行の意味と、引き継ぎではない Red commit の書き方は共通本文に従う）。範囲外の変更が混じる、または確かめられないときは、ロールは commit せず STOP し、主文脈は再 dispatch せずオーナーへ打ち上げる。切替の再 dispatch は書込3ロールとも同じ `round` で行い、`handoff_path` だけ新しく採番する（`issue-fixer` の karte の記録は `.ai/agents/issue-fixer.md`「Codex 実行者の上限による引き継ぎ」）。
- 切替後の `model`／`effort` は、Codex 実行者に指定していた層と推論予算以上にする（対応表は共通本文「Codex 実行者が上限で止まったときの切替」）。ロール定義の値が下回るなら主文脈が dispatch で引き上げ、引き上げられなければ STOP する。
- 証拠の無い失敗（終了コード `2` の検査不合格、`124` の timeout、権限拒否、起動失敗）では切り替えず STOP する。発動条件（逐語による暫定運用）と記録項目は共通本文に従う。
- 実起動の検証設計は `tests/designs/TD-codex-worktree-exec-538-001.md`。TR とログは主文脈が検証専用環境で残す。

### karte 判定の直接通知（Claude Code 固有）

`karte ingest-review` / `karte close-attempt` の実行直後、通知機構が `karte status --json` の
判定を AI の出力を経由せずオーナーのチャットへ届ける。

- **発火対象**：`Bash` と主文脈・`issue-implementer`・`issue-fixer`・`pr-reviewer`・`dsv2-lookup` に付与済みの
  `ctx_execute`／`ctx_batch_execute` では、karte コマンド `ingest-review`・`ingest-reviewer`・`close-attempt`・`decide` を通知する。
  これとは別に、Codex wrapper 経路は `codex_worktree_exec` または `issue_start.readonly_workspace` の `--role pr-reviewer` を通知する（`pr-reviewer` は Claude 固定なので既定では通らない。機構として残る経路）。
- **通知本文に含まれる内容**：未解消/直近解消の finding 一覧、verdict の3集合
  （`blocking_findings` ⊇ `blocking_harmful` ⊇ `undecided_disposition`）を常に含み、
  `escalate: yes` のときはその根拠（`stalled_findings`・`saturated_groups`）を含む。
- **fail-open**：判定不能・`karte status` 実行失敗・トリガー語を含まない stdin はいずれも
  無出力 exit 0 とする。詳細は `.claude/hooks/README.md`
  「karte-notify」節。

## agyの有効化条件

#606の解除契約とロール別制限の実測が揃うまで、工程ロールからagyへの通常委譲は無効とする。振り分け方針は共通本文「agy の振り分け方針」に従い、方針は有効化の条件を変えない。疎通成功だけで起動を許可しない。未検証の経路を成功扱いせず、roleの権限と承認点を維持できない場合はSTOPする。運用状態の正本は .ai/agents/agy-delegate.md。
