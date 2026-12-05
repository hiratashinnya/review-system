# Issue 処理パイプライン（検証設計 → 解決設計 → テスト設計 → 実装 → 独立レビュー）

設計経緯や判断理由は [rationale](../../rationale/issue-pipeline.md)、障害・復旧手順は [troubleshooting](../../troubleshooting/issue-pipeline.md) を必要なときだけ参照する。

複数のオープン GitHub Issue を1件ずつ完結させる repo 運用オーケストレータ。主文脈は処置順の原案作成、オーナー判断の取り次ぎ、得られた決定の記録と実行、進捗管理を担い（**決めるのはオーナーであって主文脈ではない**——下記「役割分担」）、実装・レビューは利用可能な専用担当へ委譲する。

## 役割分担

- **主文脈＝オーナーとの対話窓口**：処置順の原案作成、オーナー判断を仰ぐこと、得られた決定の記録と実行を担う。**判断主体はオーナーであって主文脈ではない**——処置順の確定、先送り可否、スコープ拡張の起票要否、`scope` の覆し、`disposition` の決定はいずれもオーナーが決め、主文脈はそれを仰いだうえで取り込みレポートや台帳へ転記する担い手にすぎない（②-b・②-c）。
- **実装・レビュー担当＝非対話ファンアウト**：ユーザーへ直接質問せず、曖昧・矛盾・情報不足は STOP して原案＋比較＋理由付き推奨を返す。順序やオーナー判断を担当側で決めない。
- PF によって担当の権限境界と起動方式は異なる。機械ゲートがある PF はそれを使い、ない PF は wrapper に定める運用規律を守る。

## ① 処置順の原案 → オーナー承認

着手前に、主文脈はローカルの既定ブランチを `pull` で最新へ更新する。

1. オープン Issue の本文、依存（`depends on` / `blocked by`）、相互参照、同一ファイル群の競合を確認する。重い横断調査は read-only の調査担当へ委譲できるが、推奨順は主文脈が決める。
2. 各 Issue と Issue 集合の構成が妥当な単位に切られているかを、順序の検討とは独立に確認する。判定基準は `.ai/skills/gh-create-issue/SKILL.md` §3（材料は集約・軸1／軸2）・§4（成果は分割・`type:tracking` ＋ sub-issues への展開）を参照し、「材料（検討のインプット）」「成果（実行のアウトプット）」の概念を本 skill 側で再定義しない。次の2方向を**対称に**見る。
   - **分割漏れ**：1つの Issue が独立して完了判定できる複数の成果を抱えていないか。抱えているなら `type:tracking` ＋ sub-issues へ展開してから着手する。
   - **集約漏れ**：1つの設計判断に効く検討材料が複数の Issue に散っていないか。散っているなら検討を1箇所へ寄せてから着手する。
   検出しても Issue の分割・統合を自分で実行しない。`.ai/skills/gh-create-issue/SKILL.md` §1 の write 境界に従い、分割漏れ・集約漏れそれぞれについて、原案・比較・理由付き推奨を添えてオーナー判断を仰ぐ（PR7 の様式）。
   各 Issue の確認結果には、下記「AC の PR 割り当てと closure 宣言」の対応表と、必要な分割案を含める。
3. 依存を有向グラフ化し、順序必須と並列可を分け、ブロッカーを先に置く。
4. 依存グラフ要約、推奨順、並列可否、リスク見立て、根拠、メリット／デメリットに加え、構成の妥当性の判定結果（分割漏れ・集約漏れの有無と、あれば是正の推奨）を提示してから、オーナーの承認または修正を得る。ただし対象 Issue・対応内容・順序・範囲が既存のオーナー明示指示と一致する場合は、その指示を承認根拠として記録し、同じ着手判断を再質問しない。単一 Issue の明示着手指示も同様とする。未承認の対象や順序・範囲の変更は新たな承認を得るまで処置を始めない。この再質問省略は着手判断に限り、依存検査・未決分割・CP/VD の承認・機械ゲートその他の必須条件は省略しない。

### AC の PR 割り当てと closure 宣言

根拠: 非公開台帳の `.ai/feedback/ledger/FBK-20261110-acは1prで満たし大きいissueは着手時に分割する.toml`。実装 Issue は全 AC を一つの PR で満たす。ベースラインリファクタリングに対する既存の例外は同 FBK の範囲に限り、新たな例外を作らない。tracking Issue は自身の実装 PR を持たず、子 Issue ごとに適用する。

主文脈は①-2で、Issue 本文の AC 節の全 checkbox（チェック済みも含む）を文書順に1から採番し、実装 dispatch 前に次の対応表をチャットへ提示する。1a/1bを経る場合は1b整合レビュー済みのCP案と照合し、owner plan/split承認時に提示する。どの work unit がどの PR に含まれるかを明記する。

| AC 番号・文言 | 割り当て先 work unit（PR） | 今回の PR で満たすか（Yes/No） | No の場合の分割案参照 |
|---|---|---|---|

1 AC を1行とし、既達成 AC は検証根拠を併記して今回の PR の新規達成と混同しない。Yes/No は担当範囲の予定であって合格・AC チェック更新ではない。複数 PR が必要な場合、未割り当て AC や今回の PR で満たせない未達 AC が1件でもある場合は、子 Issue 起票案（title・移す AC・依存）を原案・比較・理由付き推奨とともに提示し、オーナー判断と必要な分割の確定まで実装に着手しない。AI はこの提案を根拠に自分で起票・AC 更新・close 承認を行わない。主文脈は承認済みの対象と内容を確認し、既存の write 境界に従う。

PR 作成担当は作成前に対象 Issue ごとの `Closes #N`（close 承認取得済みの場合のみ）または `Refs #N`（非 closing）と、機械可読の closure 宣言を PR 本文に置く。記法の定義元は [Issue #874 の「closure 宣言の書式（初期案）」](https://github.com/hiratashinnya/review-system/issues/874) を参照する。独自の語彙・書式を追加しない。Refs の理由は PR 本文の説明で次を区別し、併存すれば両方を書く。

- PR が満たさない未達 AC が残る場合: 対象 AC と、承認済み分割先の実在する子 Issue 番号、依存・残りの閉じ方を記録する。分割せずに部分実装を始める許可ではない。
- close 承認が未取得の場合: ②-d に従い `Refs #N` を用い、承認待ちと明記する。全未達 AC を対象とし分割不要なら、その旨を記し、架空の子 Issue や承認記録を作らない。

宣言を理由に AC の合格、close 承認、merge 可否を推定しない。指示資産だけでは遵守や AC 粒度を機械保証できない。

## ② 1 Issue を完結

前の Issue をオーナーが merge し、close を確認してから、①で確認・記録したオーナー明示承認（既存指示を含む）の対象・順序内の次の Issue に限り進む。未承認の Issue を自動選択・着手しない。Priority/Horizon、Ready、blocker 解消、着手ゲートの ALLOW は着手認可の代替ではない（`.ai/guidance/common.md`）。各 Issue は次の順序を崩さない。

### 作成工程（1a/1b/2a）

Claude Code の主文脈は、1a の検証設計を起動する前に [AC の目的適合性点検](../../guidance/issue-ac-review.md) に従い、最新の Issue・関連決定と点検記録を照合する。有効な記録がなければ独立点検と指摘の処置を済ませるまで 1a を起動しない。

全Issueで以下の工程を別コンテキストへdispatchする。軽量経路は分析範囲の縮小に限り、
1a/1b/2aや独立レビューを省略する分岐を作らない。U-1/U-15は省略許可ではない。

| phase（機械値） | 担当 | 入力 | 成果物・次の独立レビュー |
|---|---|---|---|
| investigation | issue-investigator | Issue/snapshot/制約 | InvestigationReport。原因・挙動・影響・既存決定が一意でなければ必須 |
| verification_design | ac-designer | 調査報告または省略根拠 | VD（ST-TD/IT-TD/ST-TC/IT-TC）→ plan-reviewerによる単独レビュー |
| solution_planning | change-planner | 合格済みVD | CPとADR → 別dispatchのplan-reviewerによるVD↔CP整合レビュー |
| test_design | test-writer | owner承認済みCP/VDと単一work unit | UT-TD/UT-TC（Red実コード）→ pr-reviewerによる単独レビュー |
| implementation | issue-implementer | 合格済みTestDesign、plan ID/digest、単一work unit | Green化とdraft PR → 別dispatchのpr-reviewer |

主文脈はinvestigationの起動値と根拠を永続artifactへ記録する。著作者は自分のartifactを直接
commit/pushし、CP/VDをtmp handoffへ転載しない。作業完了receiptはartifact path/digestの短い参照に限る。
`python3 -m issue_envelope check --repo <root>` で木・DAG・schema・traceを確認し、
`issue_envelope.handoff.validate_handoff(data, expected)` で信頼callerのproducer/Issue/run/phase/
入力digest/OID/target/期待出力を照合する。期待値を入力artifactからコピーして通してはならない。
欠落・不一致・stale・STOP・未解消finding・未決owner decision・AC未対応は次phaseへ進めない。
各段の入力snapshotはその段のdispatch時点で固定し、前段成果物を後段で無断更新しない。

1a/1bのPlanReviewではACの機械判定可能性・曖昧さ・測定可能閾値・既存決定との矛盾を
項目ごとに検査する。1a単独→1b整合→ownerによるplan/split/decision承認の順を維持する。
2a合格後に2bが着手する。実装者は新規テストを著作せず、計画外判断なら上流へSTOPする。
主文脈は「AC の PR 割り当てと closure 宣言」の全 AC 対応表・必要な分割案を owner plan/split承認に含め、未割り当てや未確定の分割がある間は実装 dispatch しない。既存の工程順と承認境界は維持する。

1a/1b/2a/2bのreviewは同一Issueのkarteへ連番roundで取り込む。reviewerは対象成果物の編集・pushをせず、
PlanReviewをcommitted envelopeにしない。共通の期待値束縛・申告原本を plan-reviewer に適用する。
karte status の自動配線と将来の run ledger は別途扱う。run/phase/dependency/expected outputの接続契約だけ保持し、
別ledgerを作らない。レビュー後の是正は既存②-c、ownerによるmergeは②-dを適用する。

1a/1b の各レビュー前に主文脈が `python3 -m karte activate --issue <N> --run-id <run> --target-key <target> --snapshot-oid <40桁OID> --input-digest <64桁sha256> --phase <verification_design|solution_planning>` を実行し、出力ヘッダを plan-reviewer に渡す。producer は `plan-reviewer`、artifact_type は `PlanReview` と phase に束縛される。plan-reviewer は `tmp/_handoff/plan-reviewer--<key>.md` の新規ファイルへヘッダと finding を保存し、パスと1行要約を返す。STOP の返却は取り込まず、主文脈が必要な判断または回復へ進む。完成した review は主文脈が `python3 -m karte ingest-reviewer --from <path>` を実行して取り込み、`karte status --issue <N>` と `karte render --issue <N>` で結果を確認する。finding 0 件の場合は最終行 `<!-- plan-review-complete: no-findings -->` を置き、finding や Review Summary を併記しない。前 round の未解消の是正対象 finding の再掲漏れは取り込み済みのまま終了コード 5（未完了）となる。期待値なし、別 Issue・phase・producer・digest・OID は拒否される。取り込みと失敗時の回復は `karte/README.md` を参照する。

### 作者間のbranch継承

`FBK-20261017-工程別worktreeへ同一branchを継承する` に従い、各作者は専用isolated worktreeを使う。
初回1aだけnew-branch、後続1b/2a/2bは前作者自身がcommit/pushした同branchのremote exact OIDをadoptする。
主文脈は前role完了receiptと終了・pushを確認し、既存collect/releaseで回収・解放を完了してから次roleを起動する。
回収receipt bytes、台帳の最新owner、Issue/branch/直前role、remote exact OIDを正規hookで照合する。
直前roleの例外は、上限で止まった同じroleの再dispatchだけである（Codex実行者の上限は下記「Codex 実行者が上限で止まったときの切替」、Claudeのrole自身の上限は下記「Claude の role 自身が上限で止まったときの再投入」）。
dispatch元cwd（検査作業面）は主文脈のセッションcwdで、主文脈のlinked作業面とし、primary checkoutのbranchは切り替えない。
その作業面をfetch後にHEADをそのremote exact OIDへ置いたdetachedにし、binding/approvalはその作業面のtmp配下に置く。
検査はdetachedだけを受理し、対象branch上・別名branch上は入口で拒否する。検査面がdetachedでも、primary checkoutを含む他のworktreeが
対象branchを掴んでいれば拒否する（worktree一覧を取れないときも拒否する）。対象branchを掴むworktreeがあると次作者のadoptは必ず失敗し、
起票済みの失敗作者entryが最新ownerとして残って同branchで継続できなくなるためである。
セッションcwdの移し方と、primaryから起動するread-only Codex経路との行き来はClaude wrapperに従う。
使用中worktree奪取や別branchでの迂回はしない。工程の独立レビュー・owner承認は引き続き必須。
PF固有markerと起動手順はClaude wrapperに従う。native有効化と新profileのlive実測は分けて記録する。

### 実行先、モデル、相談

Claude Codeが主文脈と工程roleを保持し、Codexは `codex_worktree_exec` の実行者として使う。
退役したCodex issue-pipeline/custom agentを復活させず、read-only roleへ書込profileを流用しない。
agyは #606 の解除契約とrole別実測が成立するまで無効とし、利用不能経路を成功扱いしない。
起動gate/profile/入力束縛はPF wrapperと `docs/methods/codex-workspace-binding.md` を適用する。
profileのorigin/main pinは変更せず、未merge profileの拒否を成功dispatchと報告しない。

#### 既定実行者

実行者は role ごとに次表を適用する。
割当ての選定理由・決定経緯は `.ai/rationale/executor-rate-limit-switch-829.md` を参照する。

| ロール | 既定実行者 |
|---|---|
| issue-investigator | Codex |
| ac-designer | Claude 固定 |
| change-planner | Claude 固定 |
| plan-reviewer | Claude 固定 |
| test-writer | Codex |
| issue-implementer | Codex |
| pr-reviewer | Claude 固定 |
| issue-fixer | Codex |
| adviser | Codex |

- **Claude 固定の4 role は Codex 実行者を使わない。** 主文脈は Codex 実行者を指定せず、role も起動しない。
- **Codex 既定の5 role は、主文脈が Codex 実行者を指定して起動する。** 指定の形は role の作業面で分かれ、PF wrapper に従う。
  - 書込 role（test-writer・issue-implementer・issue-fixer）：主文脈が dispatch prompt に Codex 実行者とモデル・推論予算を書き、role が自分の作業面で Codex を起動する。指定の無い dispatch では、role は Codex を起動せず自分で著作・実装・是正する。
  - read-only role（issue-investigator・adviser）：主文脈が read-only の専用入口（下記「read-only の Codex 実行先」）を実行し、その入口が Codex を起動する。この経路では Claude の role サブエージェントを dispatch しない。主文脈が切替またはオーナー判断で Claude の role を dispatch するときは Codex 実行者を指定せず、role は Codex を起動せず自分で調査・回答する。
- **AI が既定を外してよい例外は、Codex 実行者の上限の証拠による切替（下記）だけである。** それ以外の理由で Codex 既定の role を Claude で実行するには、書込・read-only のどちらの経路でもオーナーの明示判断を要する。
- 高リスク信号のある実装も Codex 既定の例外にしない。Codex 側の層を引き上げる。
- read-only の Codex 経路も既定実行者は Codex とする。上限の証拠が無い失敗は切り替えず STOP する。起動 gate の受理や unit の合格を実 dispatch の成功と報告しない。
- adviser は相談の難度を理由に Claude へ切り替えない。adviser の層は最上位固定とし、難しい相談も Codex の最上位で扱う。

#### read-only の Codex 実行先

read-only role の Codex 実行先は主文脈が事前に選び、主文脈が専用入口を実行する。primaryからは
`python3 -m issue_start.readonly_workspace --source <primary絶対path> --approval-file tmp/<approval>.json`
へ通常のexecutor引数（`--role`、`-C <登録済みlinked絶対path>`、binding/prompt/output/model/effort）を渡す。
主文脈が既存の信頼済みlinked作業面を準備し、同一repo/HEADと入力bytesを検証したうえで、
専用入口が同じcwdからCodexを起動する。readonly自身にはprepare、cd、所有台帳、書込、pushを与えない。
新規worktree作成・trust設定・profile更新を自動化せず、D1の未merge profile拒否を維持する。

snapshot後のTD/TC/ADR/2b実装は、主文脈が承認済み差分を正確なrepo相対path→sha256で
binding.expected.source_changesへ渡す（commit済み削除だけnull）。過去の独立review receiptは
artifact digest/contextを凍結保持し、後段のsource変更はtrusted callerの進行承認として別に照合する。
globやdirectory一括許可を使わず、
承認外path・bytes差分・未commitの変更は拒否する。期待値を成果物から無条件生成して承認しない。

#### 層と推論予算

各ロールのモデル層・推論予算は次表の**採用値**を使う。導出元は
`.ai/skills/bloom-model-tier/SKILL.md` の Bloom Lv × 軸2 の閾値表とする。
採用値と導出値の差異も採用値を優先する。選定理由・例外理由・変更経緯は
`.ai/rationale/model-tier-alignment-851.md` を参照する。

| ロール | Bloom Lv／軸2 | 導出値（層／予算） | 採用値（層／予算） |
|---|---|---|---|
| issue-investigator | Lv4／網羅性 | 中位／大 | 中位／大 |
| ac-designer | Lv5／判断 | 最上位／中 | 最上位／中 |
| change-planner | Lv6／判断 | 最上位／大 | 最上位／大 |
| plan-reviewer | Lv5／判断 | 最上位／中 | 最上位／中 |
| test-writer | Lv4／網羅性 | 中位／大 | 中位／大 |
| issue-implementer | Lv3／網羅性 | 中位／中 | 中位／大 |
| pr-reviewer | Lv5／判断 | 最上位／中 | 最上位／大 |
| issue-fixer | Lv4／網羅性 | 中位／大 | 中位／大 |
| adviser | 相談内容ごとに判定 | 該当セルの層／予算 | 最上位／該当セルの予算 |

adviser の層は最上位固定、予算は相談内容ごとに閾値表から算定する。
リスク信号による引上げは採用値を下限とし、層・予算を互いに相殺しない。
Codex から Claude への切替時には、下記の切替規範に従い、
Codex に**実指定した**抽象層・予算を下回らないようにする。

具体ID/予算は `.ai/model-policy.json` と `model_policy/README.md` の既存resolverで解決し、
policy/catalog hash、取得surface/方法/日時、resolved ID、実使用ID、確認結果を追跡する。
共有資産・複数PF・権限/セキュリティ・fail-close・破壊的移行・永続状態・外部サービス・
複数work unit・曖昧AC・既存決定との矛盾・下流手順無効化の信号で層を引き上げる。
最上位を超える要求や必要層欠落はSTOPする。adviser利用を理由に元ロールを降格しない。

#### Codex 実行者が上限で止まったときの切替

委譲先の Codex 実行者がレート制限／セッション上限で止まったときに限り、同じ role の Claude サブエージェントへ切り替えてよい。Claude の role 自身が上限で止まったときは切り替えず、同一構成で再投入する（下記「Claude の role 自身が上限で止まったときの再投入」）。`codex-review` の再投入規定にも適用しない。

- **発動条件**：Codex 実行者が上限到達を示した出力の逐語があること。主文脈がその逐語を切替の記録に残してから切り替える。これは逐語による暫定運用である（オーナー決定・2026-11-16）。上限を示す文字列・終了コードは、初回に実測できた出力をこの節へ追記して定める。
- **証拠が無い失敗は STOP する。** profile pin 拒否、timeout、権限拒否、起動失敗、検査不合格は上限の証拠ではない。遅い・無応答からの推測も証拠にしない。
- **切替の主体は主文脈である。** role は自分で Claude 実行へ切り替えない。
  - 書込 role：role が handoff に `status: stop`、`stop_kind: codex-limit`、証拠の逐語を書いた `stop_reason` を記録して STOP を返す。主文脈が逐語を確かめ、同じ role を Codex 実行者の指定なしで再 dispatch する。handoff は dispatch の marker が `handoff_path` で渡したファイルで、3 role とも同じ3欄を使う。`stop_reason` は `|` の block scalar とし、逐語は字下げした行に置く（様式は `.ai/agents/test-writer.md` と `.ai/agents/issue-implementer.md` の「出力とハンドオフ」）。
  - `stop_kind: codex-limit` は「切替へ進める STOP」を示す欄である。書くのは、Codex 実行者の上限で止まり、引き継ぎ commit を済ませたとき、または未 commit の変更が無かったときだけである。上限で止まっても引き継げなかったとき（範囲外の変更が混じる、範囲に収まると確かめられない）は書かず、逐語は `stop_reason` に残す。
  - 主文脈は、3欄が揃わない回収 receipt に欄を書き足して再 dispatch を通さない。揃わなければオーナーへ打ち上げる。receipt の sha256 は主文脈が marker に渡す値なので、書き足しは機械では止まらない。
  - read-only role：Codex を起動したのは主文脈の専用入口なので、主文脈が出力から逐語を確かめ、同じ role の Claude サブエージェントを dispatch する。
  - 回収・解放から dispatch までの既存契約は、同じ role の再 dispatch にもそのまま適用する。test-writer・issue-implementer の継続検査は通常「最新 owner が直前の工程の role」であることを要求するが、最新 owner が同じ role で、その回収 receipt が上の3欄を持つときに限って通す（`issue_start/executor_limit_receipt.py`）。3欄が揃わない STOP と、Claude 固定の role（change-planner）の `codex-limit` の receipt は、`ISSUE_START_CONTINUATION_INVALID` で拒否される。issue-fixer は継続検査の対象外である。
  - 主文脈は、引き継ぎ commit の後の remote exact OID で `dispatch_target` と `ISSUE_PHASE_BINDING_V1` の `expected_oid` を作り、引き継ぎ commit が変えた path を `binding.expected.source_changes` に path→sha256 で加え（承認外の path は入力束縛が拒否する）、`handoff_path` を新しく採番する。`context_id` も新しい dispatch のものにする（コードは `context_id` の再利用を検査しないので、規律として守る）。`ISSUE_PHASE_PREDECESSOR_V1` には止まった role の entry ID と回収 receipt の sha256 を渡す。
  - 単体テストで確かめたのは継続検査と dispatch parser までで、切替の再 dispatch の完走は未実測である。
- **上限による STOP は、この文書と troubleshooting の「STOP はオーナーへ打ち上げる」規定の例外である。** 対象は書込 role（test-writer・issue-implementer・issue-fixer）の handoff が `stop_kind: codex-limit` を持つ STOP と、read-only role（issue-investigator・adviser）の入口の出力が上限の逐語を示す停止と、下記「Claude の role 自身が上限で止まったときの再投入」の条件を満たした停止である。主文脈はオーナーの判断を待たずに切替の再 dispatch へ進む。オーナーへの報告は切替の事実の通知であり、判断待ちではない。引き継げなかった STOP（範囲外の変更が混じる、確かめられない、上限の証拠が無い）は `stop_kind` を持たず、この例外に当たらないので、通常どおり打ち上げる。
- **未 commit の変更が残ったときは、role が確かめてから引き継ぐ**（オーナー決定・2026-11-16）。対象は書込 role である。
  - role は Codex が残した変更を差分と単体テストで確かめる。依頼範囲に収まると確かめられたら、テストが赤くても commit・push し、handoff に `stop_kind: codex-limit` を書き、上限の逐語、commit、変更 path、テスト結果、残作業を `stop_reason` に記録して STOP を返す。主文脈は切替の再 dispatch へ進み、切替後の Claude role はその commit の続きから行う。
  - この引き継ぎ commit は、各 role の共通契約が定める「全パスを確認してから commit／PR」に対する唯一の例外である。例外になる手順と、issue-fixer の karte の記録は、`.ai/agents/issue-fixer.md`「Codex 実行者の上限による引き継ぎ」と `.ai/agents/issue-implementer.md`「実装契約」に従う。
  - 引き継ぎ commit のコミットメッセージは、本文の末尾に次の2行を置く（オーナー決定・2026-11-16）。`Co-Authored-By` などの末尾行があるときは、その行の並びに置く。
    - `Handover: codex-limit`：Codex 実行者の上限による途中停止の引き継ぎであることを示す。引き継ぎ commit だけに書く。
    - `Tests: red-unfinished`、`Tests: red-intended`、`Tests: green` のどれか1行：commit 時点のテストの状態を示す。`red-unfinished` は未完了のために赤いテストがある、`red-intended` は赤いテストが意図した Red（test-writer の Red テスト）だけである、`green` は全パスである。
    - 未完了の赤と意図した Red が両方あるときは `Tests: red-unfinished` とし、どのテストがどちらかを本文に分けて書く。
  - 引き継ぎではない commit でも、意図した Red を含むもの（test-writer の通常の Red commit）には `Tests: red-intended` を書き、`Handover:` 行は付けない。引き継ぎかどうかは `Handover:` 行の有無で、赤の理由は `Tests:` 行で見分ける。
  - 依頼範囲外の変更が混じっているとき、または範囲に収まると確かめられないときは、role は commit せず、`stop_kind` を書かずに、上限の逐語、変更 path、理由を handoff の `stop_reason` に記録して STOP を返す。この場合、主文脈は切替の再 dispatch をせず、オーナーへ打ち上げる。
  - 未 commit の変更が無いときは、role は handoff に `stop_kind: codex-limit` を書き、逐語を `stop_reason` に記録して STOP を返し、主文脈は切替へ進む。
  - 切替の再 dispatch は、書込3 role とも止まった dispatch と同じ round で行う。round はレビューを挟むごとに進める番号で、レビューを挟まない切替では進めない。`handoff_path` だけ新しく採番する。
- **切替後の層と推論予算は Codex 実行者に指定していたもの以上にする。** 対応は下の表で引く。Claude 側の role 定義がそれを下回るなら、主文脈が dispatch で引き上げる。引き上げられなければ STOP する。主文脈による代行、層の降格、推論予算の引下げはしない。

| 抽象層 | Codex（`.ai/model-policy.json` の tier） | Claude |
|---|---|---|
| 低位 | low | haiku |
| 中位 | mid | sonnet |
| 最上位 | top | opus |

Codex の low と mid は現在同じ系統に解決されるが、対応は抽象層で引く。推論予算は「最小／小／中／大／最大」の同じ段以上とする。Claude は「最大」を `xhigh` へ畳むので、Codex の「最大」には Claude の `xhigh` が対応する。

- **切替時に記録する項目**：切替の理由、上限の証拠（出力の逐語）、切替前の Codex の層・推論予算と切替後の Claude の層・推論予算、作者とレビュー担当が同じモデルファミリになる影響、部分変更の扱い（引き継いだ commit、または打ち上げた理由）。

#### Claude の role 自身が上限で止まったときの再投入

dispatch した Claude のサブエージェント自身がレート制限／セッション上限で止まったときは、実行者を切り替えず、止まる前と同じ構成（モデル・推論予算・`Codex 実行者:` の行の有無）で同じ role を再 dispatch する。降格・推論予算の低下・主文脈による代行をしない点は切替と同じである。

- **発動条件**：止まった dispatch の結果に、上限を示す逐語があること。逐語の無い失敗（timeout・権限拒否・起動失敗など）と推測は証拠にならず、STOP してオーナーへ報告する。
- **継続検査の対象外の role**（ac-designer・issue-fixer と read-only role）は、既存の回収・解放の契約に従って同じ構成で再 dispatch する。
- **継続検査の対象の role**（change-planner・test-writer・issue-implementer）は、止まった role の台帳 entry の状態で、同じ branch での再 dispatch へ進めるかが決まる。
  - **entry が `running` のまま（主な経路）：再 dispatch できないので、オーナーへ打ち上げる。** role が handoff を書く前に上限で止まると、SubagentStop は「自分の handoff が無い停止」を入れ子委譲中の一時停止と見分けられないので、台帳を進めず `running` のまま保留する（`issue_start/subagent_hooks.py`、#423）。停止イベントは再び届かないので、主文脈が `handoff_path` に receipt を書いても entry は `running` から動かず、`collect-worktree` は `WORKTREE_LIVE` で拒否する。troubleshooting の `worktree-forget` → `worktree-release --force-uncollected` で片付けても、entry は `abandoned` で `collected_to` が空になり、継続検査は同じ role の再 dispatch を `ISSUE_START_CONTINUATION_INVALID` で拒否する（`tests/unit/test_claude_limit_running_stall.py` が固定）。レートリミット復帰の watcher の掃引（troubleshooting）が handoff の無い entry を解放した場合も `collected_to` は空で、同じく拒否される。主文脈は receipt を書かず、上限の逐語、entry ID・role・branch・止まった作業ツリーの状態（未 commit の変更・未 push の commit の有無）を添えてオーナーへ打ち上げる。片付けと、新しい branch で作り直すかどうかは troubleshooting「worktree を掴んでいるのは誰か」と同じくオーナー判断である。この詰まりは台帳の状態管理の側の問題で、別 Issue で扱う。
  - **entry が `stopped` か `stale`：次の順で記録を作ってから再 dispatch する。** SubagentStop だけではこの状態に至らない。至るのは、レートリミット復帰の watcher の掃引（troubleshooting）が handoff の無い `running` の entry を解放せずに `stale` で残したときである。作業ツリーが dirty・HEAD が origin に含まれないときは手順1で打ち上げに回り、`git fetch` の失敗で判定不能になった clean な作業ツリーや、回収・解放の失敗で残った entry はこの手順で回収できる（コードを読んだ範囲。経路の内訳と未実測の点は rationale `.ai/rationale/executor-rate-limit-switch-829.md` の暫定決定12）。
    1. 止まった作業ツリーに未 commit の変更が無く、HEAD が remote の branch の OID と一致することを確かめる。解放は作業ツリーを変更ごと消すので、回収の前に確かめる。変更や未 push の commit があれば、主文脈は commit・push を代行せず、記録も書かずにオーナーへ打ち上げる。
    2. entry の `worktree_path` が束縛済みで、作業ツリーの `tmp/_handoff` が symlink でない通常のディレクトリであり、`handoff_path` に role の handoff が無いことを確かめる。handoff があれば書き足さず、それ以外の条件を満たさなければ書かずに、オーナーへ打ち上げる。
    3. 止まった作業ツリーの `handoff_path` に receipt を新しく書く。欄は top-level の `status: stop`、`stop_kind: claude-limit`、`stop_reason`（`|` の block scalar で、dispatch の結果に出た上限の逐語を字下げした行に置く）。
    4. `python3 -m gitgate collect-worktree --entry <entry-id>` で回収・解放する。失敗したらオーナーへ打ち上げる。`--allow-missing-handoff` と `worktree-release --force-uncollected` は使わない（`collected_to` が空になり、継続検査が拒否する）。
    5. 再 dispatch の `ISSUE_PHASE_PREDECESSOR_V1` に、止まった role の entry ID と回収 receipt の sha256 を渡す。`dispatch_target` と `expected_oid` は remote の exact OID で作り、`handoff_path` と `context_id` は新しくする。round は止まった dispatch と同じ値を使う。
- 継続検査は、最新 owner が同じ role で、`released` で、回収 receipt が `status: stop`・`stop_kind: claude-limit`・中身のある block scalar の `stop_reason` を持つときに同じ role を通す（`issue_start/executor_limit_receipt.py`）。読み方は `codex-limit` と同じである。
- `stop_kind` の2値：`codex-limit` は委譲先の Codex 実行者の上限で role が引き継げた STOP（role が書き、切替へ進む）、`claude-limit` は Claude の role 自身の上限で作業ツリーに引き継ぐ変更が無い STOP（主文脈が書き、同じ構成で再 dispatch する）。`claude-limit` には引き継ぎ commit が無いので、`Handover:`／`Tests:` の行は使わない。role が止まる前に自分で push した commit は、remote の OID に含まれ、再 dispatch はそこから続ける。
- `stopped`／`stale` からこの記録を作って回収できたときは、オーナーへ打ち上げる規定の例外で、主文脈は判断を待たずに再 dispatch へ進み、オーナーへは事実を通知する。`running` の詰まりはこの例外に当たらない。台帳 entry には実行者の欄が無いので、継続検査が見分けられる取り違えは Claude 固定の role の `codex-limit` だけである。主文脈は逐語を確かめてから種別を選ぶ。
- テストで確かめたのは、継続検査と dispatch parser の受理・拒否と、`running` から出発した hook→`collect-worktree`→継続検査の拒否までである。`stopped`／`stale` から回収して再 dispatch が完走することは未実測である。

#### agy の振り分け方針

agy へ回す作業の種別は、`.ai/agents/agy-delegate.md`「UC と必読規律」の UC（影響調査、参照・孤児調査、ノード素案、外部調査、スクラッチコード、画像生成、並列）に限る。工程 role の成果物は上の既定実行者が担い、agy を既定実行者にしない。agy の結果は素案であり、検証せずに採用しない。有効化は #606 の解除契約に従い、この方針は有効化の条件を変えない。有効化後に工程内の調査で Codex と agy のどちらを先に使うかは未決である。

#### 相談

相談は構造化要求を主文脈が専用入口へ取り次ぎ、同じ担当roleへ返す。元role/run/phase/work unit、
artifact digest/OID、質問・試行、回数/時間/コスト予算へ束縛し、model/回答/採否/理由/検証を記録する。
新証拠なし、失敗、部分出力、予算到達は成功扱いせず主文脈へ返す。助言では必須レビュー、
STOP、karte escalate、権限拒否、owner承認を迂回できない。

### 3a/3bと運用検証

owner merge後の3aはST-TR/IT-TR/UT-TRを各TD/TCへつなぎ、3bは既存karte診断→fixer→再レビューを使う。
継続観測可能な異常は常設監視と #461 の報告経路、一度限りのlive確認は別verification Issueへ分離する。
実装Issueを実測待ちで滞留させず、実装のclose条件は必要な検証Issueとrelationの記録までとする。
別verification Issueを実装Issueのblocked-byにしない。判定値と根拠はCPへ記録する。

### ②-a 実装

- 実装担当を dispatch する前に、PF の Issue-start 契約（存在する場合）で Issue、repository、branch、base を再束縛する。契約エラーは別経路へ迂回せず fail-close する。
- Issue-start 契約が ALLOW を返した直後、実装担当を dispatch する前に、Project の `Status` を `In progress` にする。BLOCK なら着手せず `In progress` にもしない。`Blocked` を立てるのは同期ツール（`project_status_sync`）に委ねる。
- **`Status` の書き込みは主文脈が行い、実装担当には行わせない**。
- dispatch には Issue 番号、関連ノード、作業スコープなどタスク固有情報だけを渡す。恒常的な共有契約は各 PF の常設設定またはこの共通本文を参照させる。
- 戻り値は変更ファイル、テスト結果、PR（ある場合）、スコープ外指摘を含むハンドオフとする。STOP は主文脈が受けてオーナーへ打ち上げる（上限による STOP は例外で、切替の再 dispatch へ進む＝「Codex 実行者が上限で止まったときの切替」）。**戻り値の絶対パスが読めない場合は、main 作業ツリーの `tmp/_handoff/collected/` 配下の回収済みコピーを確認する**（詳細手順は各 PF の troubleshooting を参照）。
- **実装担当が STOP を返したら、`Status` を `Ready` へ戻してからオーナーへ打ち上げる**。Codex 実行者の上限による STOP で、主文脈が切替の再 dispatch へ進む場合（「Codex 実行者が上限で止まったときの切替」）は、`Status` を変えずに再 dispatch する。引き継げなかった STOP は、通常どおり `Ready` へ戻して打ち上げる。

### 権限外操作の STOP と再開

追跡ファイルの削除・移動、`maintainability_lint baseline` による生成、生成結果の反映・手修正を含む baseline 更新は gated ロールに行わせない。実装・是正担当は対象パス、必要な理由、予定差分、検証方法をハンドオフに記録して STOP し、レビュー担当は必要性を同じ finding の列で報告する。別コマンドや編集ツールによる迂回も禁止する。

主文脈は報告をオーナーへ提示して実行確認を得る。確認済みの対象・差分だけを担当の対象ブランチで実行し、実行結果、実際の差分、検証結果を担当へ引き渡す。担当がその状態を確認してから再開する。確認を得られない場合は STOP を維持し、`check` の許可を baseline 更新の許可と解釈しない。

### ②-b 初回レビュー

- **2bのAC snapshotとReview Summary（#801）**：主文脈は対象Issue本文（ACが子Issueに移っているtracking Issueでは対象の子Issue本文）をレビューdispatch時にGitHubから取得し、UTF-8ファイルとして凍結する。レビューアへそのAC全件（文言・既存チェック状態・順序）と `karte/ac_snapshot.digest` 相当のdigestを渡す。レビューはPR差分だけでなく元IssueのAC全件を審査し、findingが0件でも1件以上でも `## Review Summary` に全AC判定・根拠・関連finding IDと `<!-- review-complete -->` を必ず書く。未充足・未検証のACは `harm: real` findingに関連付ける。非checkboxのACも判定するがチェック付与はしない。オーナー判断前にdeferred/waivedを決定しない。本文仕様は `karte/README.md`「Review Summary」を参照する。


- 初回レビューのモデル層／推論予算はリスク信号で選ぶ。共有資産、広域変更、前例のない判断、権限境界、曖昧な仕様があれば判断ボトルネックとして高い側を選び、根拠を1行残す。具体的な設定キーと写像は各 PF wrapper に置く。
- レビュー担当は各 finding の実害、根拠、期待値、再確認方法を構造化して返す（Claude Code の pr-reviewer は handoff へ書いて本人が取り込む。全文はチャットに返さない。手順は②-c。Codex の外側 wrapper による自動取り込みは機構として残るが、既定では使わない）。構造化 finding は `harm`/`harm_detail`/`severity`/`scope`/`locus`/`summary`/`evidence`/`expected`/`recheck`/`status` をキーとして返す。レビューコメントには AI 対応であることと具体的な変更・根拠を残す。
- **スコープ外の指摘も同じ finding の列に入れる**。別のセクション・チャットでの列挙へ逃がさない。スコープ内外は `scope: in | out` の申告として記録するだけで、`harm` の判定・記録台帳・clean 判定のいずれの免除にもならない。レビュー担当の `scope` は申告であって確定ではなく、これを覆せるのはオーナーだけである。
- **レビュー結果（初回・再レビューとも）は主文脈が当該 PR へ AI 帰属明記で記録する。** 依頼内の通常操作についての確認・報告と権限境界は `.ai/guidance/common.md`「作業分離・判断境界」に従う。
- AC判定付きの2bレビューの受理後は下記「レビュー受理後のAC後退確認」を行ってから分岐する。承認・却下・clean を偽らない。未解消 finding があれば処置ループへ進む。

#### レビュー受理後のAC後退確認

AC判定付きの2b（`implementation`）では、初回・再レビューとも、主文脈は受理後に clean／是正の分岐を選ぶ前に、当該roundの台帳レシートとレビュー原本の `source`・SHA-256を照合する。dispatch時に凍結したAC snapshotの文言・順序・チェック状態と、受理済み `Review Summary` のAC判定を照合する。2a（`test_design`）は構造化findingに従って分岐する。

凍結時点でチェック済みのACが `not_met` または `unverified` なら、主文脈は当該IssueのACチェック更新をすべて止め、既存チェックを維持する。オーナーにはチャットでIssue・round・AC番号と文言・判定根拠・関連findingを示し、更新を停止したことを報告する。cleanの成立は報告の前提にしない。取り込んだレビュー結果・原本・findingの記録は保持し、findingの処置は②-cに従う。オーナーの `deferred` / `waived` でfindingがcleanになっても、そのroundのACチェック更新は停止したままとする。

### ②-c 是正 → 再レビュー

- 是正は初回実装担当ではなく、レビュー指摘を受ける是正担当へ差し戻す。レビュー結果を先に記録し、是正担当は診断してから変更する。
- **レビュー結果を記録するとき、実装担当・是正担当のハンドオフに載った `out_of_scope_findings` も同じ finding の列へ写して記録する**。記録の実行は主文脈が行う（当事者ロールには行わせない）。
- **将来の finding-triager（#691）の分離・実装契約**：実装時には `.ai/skills/review-harm/SKILL.md` の全文をコンテキストへ供給して同一の実害基準を適用する。レビュー原本と triage 判断成果物を別に保持し、処置方針と scope のオーナー権限は変更しない。現時点で triager は未実装である。
- **オーナーが決めた `disposition` と、オーナーが覆した `scope` は、主文脈が台帳へ記録する。主文脈はこれらを決めない。** 手順は次のとおり。
  1a. **2b（`implementation`）のAC凍結（#801、承認④⑤）**：主文脈がレビュー開始前に `gh issue view <元Issue> --json body` 等の信頼済みGitHub APIから本文を取得し、レビュー対象として確定したIssueのUTF-8本文をリポジトリ内の一意なファイルに保存する。手順1の `karte activate` の末尾を `--phase implementation --ac-snapshot-file <ファイル>` とする。これにより `activate` 出力の `AC snapshot: <source> count=... sha256=...` が示すハッシュ付き原本（`tmp/_karte/issue-N-ac-round-R-<Issue本文SHA256>.md`）へ本文が凍結され、AC件数・digestがレビュー期待値へ保存される。主文脈はこの `source`・count・digest・roundをdispatch時に記録し、取り込み後にactive pointerから消えても保持する。レビューアは同一snapshotだけを参照し、`ingest-reviewer` はAC件数・digestとSummaryの一致を確認し不一致なら拒否する。Codexはnetwork無効なので、trusted callerは凍結ファイルからAC全文とdigestを読み込み、レビューpromptに組み込んで `--prompt-file` へ渡す。Codex自身にGitHubへのアクセスやIssue変更権限を付けない。元Issueが非checkbox形式、ACなし、tracking型ならそれぞれ非checkboxの判定のみ／0件／対象子Issueでの処理とする。snapshotの作成元をレビューアの自己申告から補わない。
  1. 各レビューの前（初回ラウンドを含む）に主文脈が `python3 -m karte activate --issue <N> --run-id <run_id> --target-key <target_key> --snapshot-oid <レビュー対象の40桁OID> --input-digest <レビュー入力のsha256> --phase test_design` で進行ポインタを向け、review handoff の共通 envelope（#371）の期待値を記録する。このコマンドは2a用で、2bでは末尾を手順1aの `--phase implementation --ac-snapshot-file <ファイル>` とする。5 つの envelope 引数は両方で同時に指定する。待機を取り消して再dispatchするときは新しい `run_id` を発行する。期待値は取り込み成功で消える1回限りで、残っている間は主文脈の `ingest-review` が拒否される（レビューアの申告原本を迂回させない）。`activate` 自体は申告 scope の原本を作らない（原本はレビューア本人の `ingest-reviewer` が検証を通ったときに作り、以後その Issue は保護モードになる。待ちの間は上記の拒否が round 1 でも迂回を防ぐ）。`run_id` と `target_key` はヘッダへ往復できる値（英数字で始まる 128 文字以内の英数字と `. _ : / @ + # -`）に限り、空白や `-->` を含む値は `activate` が拒否する。出力されるヘッダ行（`<!-- handoff issue=… round=… -->`）を dispatch prompt へそのまま渡す。レビューアを使わず主文脈が取り込む場合は、envelope 引数なしの `activate` で待ちを解除する。レビューア取り込み前の待ち取消なら原本が無く、主文脈の `ingest-review` は従来動作に戻る。レビューアが既に取り込んで原本がある Issue では、待ちを取り消しても原本は消えず保護モード（追記専用）が残る。失敗・未完了時は次の窓を区別する。
      - **台帳の書込み失敗（F-375-22）**：台帳に当該 round が無く（原本だけ残りうる）、ポインタは進まず期待値も残る。
        **同じ handoff で `ingest-reviewer` を再実行する**。台帳の最新 round は進んでいないので同じ round として受理される。
        原本が残った Issue は待ち取消でも保護モードが残りうる。回復手順は `karte/README.md`「台帳の書込みが失敗した窓」。
      - **進行ポインタの書込み失敗（台帳より後）**：台帳に当該 round が入り、ポインタは前 round に残り、期待値も残る。
        **同じ handoff を再取り込みしない**。`--round` 省略は handoff の内容によらず「round は単調増加」で拒否される。
        台帳の最新 round を明示しても、`### new` で台帳に入った未解消 finding と同一の指摘を再発番すれば
        「ID 再発番を検出」で拒否される。既存 ID の再掲だけなら成功しうるが、同じ round の再取り込みは状態遷移を壊しうる。
        主文脈が `python3 -m karte render --issue <N>` で当該 round が台帳に入っていることを確かめ、
        `activate --issue <N>`（次のレビューなら手順1のフェーズ別コマンド。2bでは凍結AC原本も指定）でポインタを台帳の最新 round へ向け直す。
        台帳の finding は変えない。詳細は `karte/README.md`「進行ポインタの書込みが台帳より後に失敗した窓」。
      - **INCOMPLETE（終了コード 5）**：台帳に round は記録済みで期待値も消費済み。**同じ handoff を再取り込みしない**。
        手順 2 のとおり `activate` で期待値を記録し直して再レビューし、次のレビューで未再掲 finding を再掲させる。
  2. Claude Code の `pr-reviewer` は `tmp/_handoff/pr-reviewer--<key>.md` の先頭へ渡されたヘッダ行を一字も変えずに置き、finding 本文を書いて、`python3 -m karte ingest-reviewer --from <path>` を実行する。別 run・古い snapshot・期待値なしの handoff は拒否される。レビューアが申告した是正対象の未解消 finding を再掲しない出力は、台帳へ引き継いだ上で終了コード 5（未完了）で返る。レビューは完了扱いにせず、取り込み済み round をやり直さず、レビューアの出力欠落として次のレビューで再掲させる（Codex wrapper は取り込み失敗（終了コード 2）と区別し、`CODEX_REVIEW_INGEST_INCOMPLETE`（終了コード 5）として「取り込み済み・未完了」を返す。同じ handoff は再取り込みせず、手順 1 の `activate` で期待値を記録し直して再レビューする）。`--issue` は指定せず、`--round` は通常省略する。明示値は台帳の最新 round と同じ場合に限り受け付けられるが、ポインタ書込み失敗時は手順 1 の回復を使う。
  3. `harm: real` の finding についてオーナーの処置方針（`fix-here` / `deferred` / `waived`）を仰ぐ。`deferred` なら行き先 Issue、`waived` なら許可者と理由もオーナーから得る。レビュー担当の `scope` 申告に疑義があるときも、覆すかどうかは同じ場でオーナーに仰ぐ。
  3a. **Issue #523・オーナー判断の捕捉（主文脈のみ）**：AI の推奨と異なる処置順・STOP 応答・merge 判断・`waived`・reviewer 申告 `scope` の覆しが確定したその場で、主文脈が選択肢・AI 推奨・理由・逐語のオーナー判断を保存し、非公開 checkout の `tmp/_feedback/FBK-...toml` から（`REVIEW_SYSTEM_FEEDBACK_ROOT` を設定し、未設定・接続異常なら記録を止める。逐語・出力を公開側へ転載しない） `python3 -m feedback_ledger new-entry --from <draft>` を実行する。実装者・是正者・レビューアに台帳の著作を委譲しない。機械で検出不能な処置順・STOP・merge は契約で捕捉し、機械ゲートを増設しない。実際の発言が無い場合は逐語を創作せずオーナーへ確認する。
  3b. `waived` または検証済み reviewer 申告 `scope` をオーナーが覆した finding は、実在する FBK ID を `override_ref` として `decide --override-ref <FBK-ID>` に渡す。`ingest-review` の同名欄も参照実在検査を通るまで保存されない。`karte status` は未記入・不正参照なら `clean` を返さない。#797 の主文脈由来・出所不明 scope は reviewer 申告とみなさず、reviewer 原本が必要な場合は検証完了まで `clean` にしない。実装者/fixer の正当な `out_of_scope_findings` は reviewer 原本の不足だけで止めない。
  4. 主文脈がその決定を `python3 -m karte decide --finding <ID> --disposition <値> [--deferred-to <Issue> | --waived-by <許可者> --waived-reason <理由>] [--scope in|out] [--override-ref <FBK-ID>]` で記録する。
  5. `harm: none` を `deferred` で申し送るときは、先に `decide` で `deferred_to` を記録し、`handoff-preview` を実行してプレビュー全文（本文・宛先・警告）をチャットでオーナーへ提示し、明示承認を得てから `handoff-post` を実行する。確認トークンは内容の同一性の担保であり、承認の担保ではない。
  6. 記録した決定は台帳に残り、次ラウンドの取り込みは `disposition` 系を上書きしない。オーナーが覆した `scope` も保持され、申告の原本は `tmp/_karte/issue-<N>.declared-scope.jsonl`（追記専用）に残る。レポートの専権キーは finding ブロック内なら空値も無視して警告する。前書きの専権キー行は拒否する。
  - **機構として残る Codex レビュー経路（現行手順ではない）**：pr-reviewer は Claude 固定で、工程の 2a/2b レビューに Codex 実行者を使わない（「既定実行者」）。主文脈はこの経路を選ばない。以下の2項は、wrapper と gate に残っている起動・取り込み機構の動作を記録したものである。
    - 起動：trusted caller が primary checkout から `python3 -m issue_start.readonly_workspace --source <primary> --approval-file tmp/<approval>.json --role pr-reviewer -C <登録済みlinked worktree> --prompt-file tmp/<prompt>.md --output-file tmp/<未作成output>.md --binding-file tmp/<承認済みbinding>.json --model <model> --reasoning-effort <effort>` を実行する。readonly入口が承認・binding・入力を検証して linked worktree から executor を起動する。主文脈は同じ binding の `expected`（issue・run_id・target_key・snapshot_oid）と検証済み `artifact_digest`（`--input-digest`）、phase（TestDesign は `test_design`、ChangePlan は `implementation`）を手順 1 の `activate` へ渡す。wrapper が binding からヘッダを作り、`ingest-reviewer` が主文脈の記録と照合する。これにより D5 の `-C` と executor cwd の一致を保つ。primary から `codex_worktree_exec` を直接起動しない。prompt/output/binding は既存契約に従って用意し、output は新しい一意パスを使う。
    - 取り込み：Codex が正常終了すると executor wrapper が出力ファイルをそのまま読み、primary checkout の進行ポインタから Issue と次 round を決めて handoff を作り、既存 `ingest-reviewer` CLI で検証・取り込みする。Codex 本文から Issue/round を決めず、本文を解析・書換えず、別の LLM にも渡さない。全文は主文脈へ返さず、呼び出し側には `取り込み済み: <path> (issue-N round R)` の1行と警告行だけを返す（判定の要約は含めない）。承認済み binding の `expected.issue` は起動時の進行ポインタと照合し、取り込み直前にも Issue と round を再確認する。Codex 非ゼロ、空出力、ポインタ不在/不一致、ヘッダ不一致、取り込み失敗はすべて run 失敗とする。read-only profile、network 無効、Codex 側の karte 拒否は維持する。一般 PR レビューで承認済み artifact binding を用意する方法は確認できていないため、その場合は起動せず STOP する。
  - 実装・是正担当の `out_of_scope_findings` は主文脈が finding レポートに写し、`python3 -m karte ingest-review --issue <N> --round <最新R> --from <path>` で追記する。申告原本がある Issue では保護モードとなり、主文脈 `ingest-review` は新規 finding の追記専用である。既存 ID の再掲は全件拒否し、未再掲の open finding は引き継いで警告する。専権キーは無視して警告する。主文脈による追加は申告原本に記録しない。 最初の書き手は `karte.scope_origin.first_writers`、レビューア申告は `reviewer_declarations` で区別し、未記録・unknown を reviewer 申告や覆しなしと扱わない（`karte/README.md`「scope の出所」）。最新 round の明示でレビュー round を進めず、次の `ingest-reviewer` は進行ポインタの次 round を使う。ポインタが遅れて省略 round が台帳最新値と一致した場合、主文脈経路は同じ round へ追記する。
  - `decide` / `activate` / `ingest-review` / `handoff-preview` / `handoff-post` / `handoff-recheck` は主文脈専用で、是正当事者ロールは実行できない。Codex 側 gate は `pr-reviewer` に karte verb を許可しない。Codex の取り込みは外側 wrapper が行う。
- **是正担当が `integrate-base-abort` の後に STOP したら**、主文脈は報告をオーナーへ打ち上げたうえで、返された退避 tar から必要な内容を取り出し、是正担当を再 dispatch するときに渡す。主文脈は衝突解消の適用・確定を行わない。詳細の正本は `docs/tools/gitgate-base-integration.md`「中止と回復」で、ここへ複製しない。
- 再レビューは既定のレビュー設定で行う。AC判定付きの2bレビューの受理後は「レビュー受理後のAC後退確認」を行う。ラウンド上限で打ち切らず、実害と無進捗を基準に続行・停止を判定する。
- **clean の条件は「未解消 finding が0件」ではなく「clean を妨げる未解消 finding が0件」**である（次節）。clean ならマージ経路へ進む。残る finding が実害なしだけでも握りつぶさず、起票案＋理由付き推奨を添えてオーナー判断を仰ぐ。

### ②-d オーナーによるマージ → クローズ

- **AC checkboxの事後更新（#801）**：reviewが clean となり、「レビュー受理後のAC後退確認」で更新停止の対象とならない場合に進む。主文脈がカルテの最新roundのレビュー原本 `source` をdigest照合して読み取り、`Review Summary` のAC全件判定を確認する。dispatch時に記録したハッシュ付きAC原本 `source`（`tmp/_karte/issue-N-ac-round-R-<Issue本文SHA256>.md`）を保存時のdigest・roundと照合して読み、レビュー開始時のcheckout `origin` に由来する凍結した **GitHubホストとrepositoryの組**（`.md.repository.json`）を検証し、CLIの `--repository` を照合する。不一致・未束縛の場合はGitHub API呼出し前に停止する。`gh api --hostname <凍結host>` を読取・書込・read-backの全操作で明示し、`GH_HOST` 等の実行環境には更新先ホストを決めさせない。その後GitHubの最新Issue本文と比較し、AC文言・順序・チェック状態にdriftがある場合は書込みせずオーナーへ報告する。driftが無い場合に限り、主文脈は `python3 -m karte.ac_owner_update --issue <N> --round <R> --repository <owner/repo> --snapshot-source <activate出力のsource>` を実行する。この専用入口は受理済み最新roundの原本SHA-256・clean verdict・**受理roundに保存されたAC原本sourceとorigin(host/repository)**・AC digest/件数・凍結原本・live本文を機械照合し、取消済み原本指定と既存チェック済みACの後退は拒否し、`satisfied` の未チェックcheckboxだけをGitHub IssueへPATCHし、read-backで本文全体を照合する。事前確認は `--dry-run` で書込なしに実行できる。**ACチェックの自動更新に直接の `gh issue edit` / `gh api PATCH` を使用しない。**変更対象AC・根拠・read-back結果を事後報告する。レビューア／是正担当はIssue本文を編集しない。未充足・未検証ACは `deferred` / `waived` によりfinding側がcleanでもチェックしない。GitHub APIのread/write間の競合を完全には閉じられないことは既知の限界とする。


- 合流前に主文脈が `python3 -m karte handoff-recheck` を実行し、`invalid` や不一致があれば出力で指摘する。
- review が clean になったら、主文脈は `rtk python3 -m pr_merge_gate report <PR番号> --repository <OWNER/REPO> --merge-method <merge|rebase|squash>` を実行し、fresh blocker report を確認する。report は同一snapshotを再読して安定性を確認するが、merge permit を発行せず、merge API を呼ばない。
- 主文脈は review 判定と report をオーナーへ提示して STOP する。merge はオーナーが GitHub UI 等から手動で行う。AI ロール・主文脈は merge／auto-merge を実行しない。
- report は取得時点の blocker evidence であり、オーナーの手動操作との間の状態変化を防がない。オーナーは結果を確認してから手動 merge を判断する。
- PR の merge は PR をクローズするため、オーナーの merge 判断に先立ち対象 PR と結果を示して確認する。対象と内容が一致する明示指示・承認が既にあれば再質問しない。
- Issue をクローズする前に対象と内容をオーナーへ確認する。`Closes #N` 等による merge 時の自動クローズも同様に事前確認を要し、承認がなければ自動クローズしない参照を使う。対象と内容が一致する明示指示・承認が既にあれば再質問しない。merge 後に Issue が閉じていなければ次へ進まず、オーナーへ確認する。
- PR 作成時は「AC の PR 割り当てと closure 宣言」を適用し、close 承認待ちの Refs と未達 AC が残る Refs を区別する。宣言の変更で close 承認を代替しない。

## スコープ・先送り・矛盾

- 現 PR のスコープを超える対応は別 Issue に切り出し、現 PR に混ぜない。
- 先送り、繰り越し、対応不要は AI が独断で決めない。背景、検討結果、メリット／デメリット、推奨を示してオーナーの明示判断を得る。
- 既存決定と両立しない事実は勝手に解決しない。必要なら Q/FND 等の正式な記録を先に起票し、推奨を添えて停止する。

## 実害の定義とエスカレーション

実害判定前に `.ai/skills/review-harm/SKILL.md` の全文を必ず読み、適用する。取得できない場合は STOP する。

**実害ありの指摘には処置方針（`disposition`）の記録を要求する。** `harm: real` の finding は `scope` の値にかかわらず、次のいずれかが記録されるまで未処置とみなす。

- `fix-here` — 当該 PR で直す。直って `status: resolved` になるまで clean を妨げる。
- `deferred` — 別 Issue へ申し送る。**行き先の Issue（`deferred_to`）を必須**とする。
- `waived` — オーナーが明示的に処置不要を許可する。**許可者と理由（`waived_by` / `waived_reason`）を必須**とする。

**実害ありで処置方針が未決定の finding が1件でも残る間は clean にしない。** 判定は記録台帳の verdict に従う。`deferred` と `waived` は clean を妨げなくなるが、**`status` は `open` のまま残す**。

**clean の解除力は `harm: real` の finding にだけ与える。** `harm: none` の verdict は動かず、検証済み handoff を持つ `deferred` だけが無進捗の計数から外れる。

次の場合は主文脈が STOP してオーナーへ打ち上げる。

- clean を妨げる未解消 finding が残り、それがすべて `harm: none` になった（記録台帳の verdict が `no-harm-only`）。`deferred` / `waived` と決めた `harm: real` の finding はこの判定対象から除外し、打ち上げるときはその finding と処置方針も併せて示す。
- `harm: real` の finding に処置方針（`fix-here` / `deferred` / `waived`）が未決定のまま残っている。処置方針の決定はオーナー判断であり、AI が単独で `waived` を選ばない。
- 記録台帳が無進捗と判定した（clean を妨げる同一 finding が3ラウンド連続で未解消）。`harm: real` の `deferred` / `waived` に加え、`harm: none` の `deferred` は検証済み handoff を持つ場合だけ計数から外れる。`harm: none` の `waived`・未検証・無効の `deferred` は計数する。判定は台帳側に置き、条文からこの条件を再実装しない。
- 診断・記録の類似飽和から転換しても解消できない。
- 是正担当が `status: stop`（矛盾・情報不足）を返した。Codex 実行者の上限による STOP で、主文脈が切替の再 dispatch へ進む場合（「Codex 実行者が上限で止まったときの切替」）はこれに当たらない。範囲外の変更が混じる、または確かめられないために引き継げなかった STOP は、これに当たる。

## karte 判定の報告分担

`karte ingest-review` / `karte ingest-reviewer` / `karte decide` / `karte close-attempt` の実行直後、実行環境が用意する通知機構が
`karte status --json` の判定を **AI の要約を経ずに** オーナーへ届ける契約とする。通知の
実装（発火経路・出力チャネル・検出対象コマンドの範囲）は PF 固有であり、各 PF の wrapper 側で
定める（Claude Code の実装は `.claude/skills/issue-pipeline/SKILL.md`「karte 判定の直接通知
（Claude Code 固有）」）。

- **主文脈はカルテの判定内容（verdict・未解消 finding・escalate 理由等）をチャットで再掲・要約しない。**
- **主文脈がチャットへ出すのは、判断に必要な選択肢と理由付き推奨に限る。**
- カルテの生の状態を確認する必要があるときは `python3 -m karte status --issue <N>` を実行する。手動実行では毎回全件を確認できる。
- 通知本文の内容（verdict の内訳・escalate の根拠等）は各 PF wrapper を参照する。

## 共通指示の配り方

恒常契約（決定点で前提・背景・メリット／デメリット・選択肢・推奨を添える、曖昧は STOP、スコープ外は起票提案）は PF の常設定義から適用する。dispatch prompt は毎回タスク固有情報だけにし、PF 専用の実行機構／権限／起動方式は各 wrapper に置く。重い調査の結果は素案であり、正本への無検証採用や確定著作に使わない。

## 初回レビューのリスク信号

レビューは Bloom Lv5 の評価とする。判断ボトルネック側の信号が1つでも強ければ大きい推論予算、すべて網羅性側なら既定の推論予算とする。

| 信号 | 既定の推論予算寄り（網羅性） | 大きい推論予算寄り（判断） |
|---|---|---|
| ブラストレディアス | 局所（1〜数ファイル） | 共有資産・コーパス横断・多数の参照伝搬 |
| 変更規模 | 小・定型追加 | 構造改変・広域リファクタ |
| パターンの新規性 | 既存パターン踏襲 | 前例なし・新規構造・設計判断 |
| 対象の性質 | プローズ・資産テキスト | 権限境界・グラフ構造・型 |
| 可逆性 | 容易に差し戻せる | 不可逆・広範囲に波及 |
| 仕様の明確さ | 受入基準が一意 | 曖昧・利害 trade-off・解釈の余地 |

迷ったら大きい推論予算側に倒し、選定根拠を1行残す。レート制限やセッション上限を理由に降格しない（Codex 実行者の上限時の切替も層と推論予算を下げない＝「実行先、モデル、相談」）。再レビューは既定の推論予算とし、初回のリスク信号で降格しない。

## done

- 推奨順を依存グラフ＋根拠付きで提示し、構成の妥当性（分割漏れ・集約漏れ）の判定結果も添えて、オーナー承認を得ている。
- 各 Issue が implement→PR→review→owner report→オーナーによる手動 merge→close を1件ずつ完結している。
- 初回レビューのモデル層／推論予算と根拠、レビュー finding、是正・再レビュー結果が記録されている。
- スコープ外対応は別 Issue、先送り・据え置きはオーナー明示判断になっている。
- スコープ外の指摘も finding として同じ列に記録され、実害ありの指摘は処置方針（`fix-here` / `deferred` / `waived`）が決まってから owner report を作成している。
- 主文脈は実装・レビューを代行せず、タスク管理・進捗報告と、オーナー判断の取り次ぎ・記録を担っている（意思決定の主体はオーナーであって主文脈ではない）。
