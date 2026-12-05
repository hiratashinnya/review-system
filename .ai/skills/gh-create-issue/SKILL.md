# GitHub Issue を作成する

すべての説明・質問・報告を日本語で行う。1 Issue を1つの検証可能な成果に保ち、実環境から取得した分類体系へ整合させる。

## 1. 実行境界を確定する

1. Issue、Project、relation の変更が依頼済みの開発作業に含まれ、対象と操作が依頼の範囲に一致するか確認する。明示的な起票依頼に限らず、依頼内の非破壊の通常操作は追加の事前確認なく実行し、事後報告する。ただし Issue のクローズとAC文言の追加・変更・削除は `.ai/guidance/common.md` の事前確認に従う。唯一の例外は、レビューclean後に主文脈がsnapshot照合を経て充足済みACの既存checkboxをチェックする場合で、事後報告とread-back検証を必須とする。範囲に含まれない場合は調査と draft の提示に留める。
2. 対象 repository を remote、会話、GitHub 情報から特定する。推測だけで別 repository を選ばない。
3. repository の適用規約と、そこから参照される Issue 運用規約を読む。AI attribution、言語、権限、スコープ、先送りに関する規約を優先する。
4. 利用可能な GitHub tool で repository、Issue、label、Project を読み書きできるか確認し、不足する機能だけ CLI で補う。権限不足、対象不明、規約矛盾なら fail-close で停止し、対話的な確認手段で必要な判断または権限をユーザーへ具体的に求める。

Issue 作成の明示依頼は、別 repository、追加 Issue、先送り、課金、または既存 Issue の破壊的変更への包括許可ではない。

## 2. live metadata を取得する

作成前に毎回、対象 repository の全 label と、対象 repository に紐づく GitHub Project 候補を実環境から取得する。ユーザーが Project を明示していなければ、候補が1件の時だけ選択する。0件または複数件なら候補と推奨を提示して、Issue または Project への write 前に停止する。ユーザーが Project を明示した場合も、その Project が対象 repository を扱うことを確認する。draft-only では候補を提示するだけで選択・変更しない。

選択した Project の必要な fields/options、`viewerCanUpdate` 相当の update 権限、Issue を同 Project へ手動追加する権限と手段を live で確認する。Project の特定・更新権限・追加手段または必要な fields/options を確認できなければ write 前に停止する。必要な項目は下記の判定表で決める。Project の `Harness` field は使用しないため、その field/options の取得・更新可否は停止条件にしない。Auto-add は公開APIから取得できる workflow の名前と enabled 状態だけを参考情報として確認する。repository/filter の適用条件詳細は公開APIから検証できないため、確認不能を停止条件にしない。label 名、Project number、field ID、option ID、repository ID、Issue ID を記憶や本文例からハードコードしない。

次を取得して名前とIDを対応付ける。

- labels: `area:*`、`type:*`、`concern:*`
- Project fields: `Status`、`Workstream`、`Priority`、`Horizon`、必要な場合のみ `Review date`。`Harness` は取得・更新対象にしない
- relation 候補: parent、sub-issues、blocked-by/blocking

期待する名前が live metadata にない、表記が異なる、同義候補が複数ある場合は勝手に label/option を作らず停止する。差分と推奨案を示し、対話的な確認手段でユーザー判断を得る。Project の `Harness` field はこの確認対象に含めない。

Priority/Horizon の値の承認と live metadata の検証は別の判定である。§5 の予定値を確定した上で、次の表を write 前に適用する。

| 設定対象 | 条件 | live metadata が一致 | live metadata が欠落・不一致 |
|---|---|---|---|
| Priority/Horizon（Deferred 以外） | オーナー指定あり | 指定値を設定 | write 前に停止 |
| Priority/Horizon（Deferred 以外） | オーナー指定なし | AI 推奨値を設定、承認不要 | write 前に停止 |
| Horizon=Deferred / Review date | Deferred を明示承認済み | 承認済み先送り・日付を設定 | write 前に停止 |
| Review date | Deferred 以外かつ日付の明示指定あり | 指定日を設定 | write 前に停止 |
| Review date | Deferred 以外かつ日付の明示指定なし | 設定不要 | 設定不要 |

Deferred の承認または必要な Review date が未確認の場合は §5 に従い write 前に停止する。必要な metadata を検証できない場合は指定値・推奨値を問わず fail-close とし、値の欠落だけでなく検証失敗の理由と回復案を報告する。AI 推奨値自体への承認は求めない。

## 3. open/closed の重複を調べる

open と closed の両方を検索する。タイトルの語句一致だけで判断せず、次を比較する。

- 対象 path、module、Project root
- 症状と root cause
- 目的と acceptance criteria
- parent、sub-issues、related Issue

起票先の判断は**2つの軸**で行う。両軸は独立しており、どちらか一方だけで結論を出さない。

判定対象を**検討材料**と**独立して完了判定できる成果**に分ける。材料の配置は本節の2軸、実行単位の分割は §4 で判定する。根拠は [rationale](../../rationale/gh-create-issue.md) を参照する。

### 軸1：root cause の同一性

同じ成果または root cause を扱う Issue があれば、新規作成を止める。既存 Issue への追記、reopen、sub-issue 化、または別 Issue が妥当かを根拠付きで提案し、ユーザーが新規作成を改めて選んだ場合だけ続行する。

### 軸2：対策検討時の検討材料になるか

root cause が異なっていても、**以下の2条件を両方満たす**既存 Issue があれば、そのIssueへ検討材料を集約する候補とする。

- 対策の選択肢が重なる、または一方の対策選択が他方の設計判断に直接影響する（例：同じロールへ権限を追加する対策を採ると、その権限が及ぶ範囲の是非も同時に決まる）。
- 一方を見ずに他方だけを見て対策を決めると、部分最適な対策になる具体的な経路がある。

軸2 が決めるのは材料の置き場だけである。材料を1つの Issue へ載せたことは、実行を1つにする理由にならない。**集約した材料から複数の成果が出るなら、実行単位は §4 に従って分割し、`type:tracking` ＋ sub-issues へ展開する。**

**歯止め**：同じロール・同じファイルを扱うだけでは集約しない。上記2条件への具体的な適合理由をIssueに記録できる場合だけ軸2で集約する。

集約する場合は、原因が別であることを Issue 本文に明記し（同一視しない）、それぞれの観測が対策の評価軸としてどう効くかも書く。

### 2軸が食い違ったとき

2軸の結果が異なる場合、次の2型を適用する。

- **材料は一体だが、成果は別**（軸2 が集約を指し、成果が複数に割れる）。材料は既存 Issue へ集約し、実行単位は §4 に従って分割するか `type:tracking` ＋ sub-issues へ展開する。
- **root cause は同じだが、成果は別**（軸1 が集約を指し、deploy 単位や完了判定が分かれる）。これも §4 の分割規定が効く場面であり、材料を同じ Issue に置いたまま実行単位だけを分ける。

どちらの型にも当てはめられず、集約と分割のどちらへ倒すかが決まらない境界事例だけ、**AI が独断でどちらかへ倒さない**。両軸それぞれの判定結果と、その根拠、理由付き推奨を添えて、ユーザーに判断を仰ぐ（PR7 の様式＝原案・比較・理由付き推奨を必ず添えて停止する）。ユーザーが選んだ結論に従って続行する。推奨の根拠は [rationale](../../rationale/gh-create-issue.md) を参照する。

両軸が同じ結論を指す場合、軸の衝突を理由に停止する必要はない。ただしそれは手続の免除ではない——軸1 の手続（既存 Issue への追記・reopen・sub-issue 化と新規作成の選択が未決なら根拠付きで提案し、ユーザーの選択を得る）と §1 の write 境界（Issue 作成の明示依頼は既存 Issue の破壊的変更への包括許可ではない）はそのまま適用される。依頼範囲内の対象 Issue に対する非破壊の通常更新は、AC文言変更を除き追加確認を要しない。clean後の充足済みAC checkbox付与だけは `.ai/guidance/common.md` の事後報告例外に従う。

## 4. Issue を単一成果に整形する

1 Issueは完了を客観的に検証できる1成果にする。**分割は成果単位、集約は検討材料単位**で判定する。独立して完了判定できる複数の成果・deploy単位・レビュー単位を含むならdraftを分割する。方式選択中で成果未確定なら材料を集約しておき、複数成果が確定した段階で分割し、必要なら`type:tracking`＋sub-issuesへ展開する。tracking Issue自身に実装成果を混ぜない。判断の背景は[rationale](../../rationale/gh-create-issue.md)を参照する。

新規 draft または既存 Issue の AC 追加・書き換えを提案する担当は、各 AC と全 AC の組合せが1 PR で満たせる粒度かを preview／更新提案前に確認する。満たせない場合は `.ai/skills/issue-pipeline/SKILL.md`「AC の PR 割り当てと closure 宣言」に従い、子 Issue 案（title・移す AC・依存）と原案・比較・理由付き推奨を preview／更新提案に添える。既存 FBK の例外範囲と §1 の write 境界を維持し、既存 Issue の AC 文言の追加・変更・削除は `.ai/guidance/common.md` の事前確認を得るまで実行しない。

起票案または AC 文言の追加・変更・削除案ができたら、主文脈が [AC の目的適合性点検](../../guidance/issue-ac-review.md) に従い別文脈へ点検を依頼し、結果と処置を記録する。点検途中の案を表示する場合は未点検・未処置の状態を明示する。

本文には必ず次を入れる。

1. 冒頭: 使用する実行環境が定める AI attribution 文。
2. 目的・背景
3. 現状と根拠（再現事実、該当 path、ログ、関連URL。未確認を事実として書かない）
4. Scope
5. Out of scope
6. Acceptance criteria（`- [ ]` の検証可能な checkbox）
7. Dependencies / Related issues（なければ `なし`）

`area:harness` の Issue 本文には `## 対象 harness` を設け、対象を文字列で記載する。Project field の設定有無にかかわらず本文を正本とし、field 設定不可を理由に作成・完了を停止しない。

型に応じて次も加える。

- bug: 再現手順、期待結果、実際結果、環境、影響、root cause 仮説
- feature/improvement: 利用者価値、提案挙動、互換性、代替案
- maintenance/upgrade: 対象version、現version、移行・rollback、互換性、security影響
- docs: 読者、対象文書、更新後に可能になる判断/操作
- spike: 解く質問、調査境界、timebox、意思決定となる成果物
- tracking: 子Issue一覧、完了条件、非実装であること

## 5. labels と Project fields を決める

live metadata に存在する namespaced label だけを使う。legacy の `bug`、`documentation`、`enhancement` は使わない。

### Label rules

- `area:*`: 1個以上。影響領域なので複数可。
  - `area:review-system`: review_system 本体
  - `area:doc-system`: doc_system 本体・仕様資産
  - `area:harness`: hooks、agents、skills、CLI 実行基盤
  - `area:mcp`: MCP server/client・integration
  - `area:repository`: repository 共通運用、CI、構成
- `type:*`: 必ずちょうど1個。
  - `type:bug`: 期待済み挙動からの逸脱
  - `type:feature`: 新しい利用者向け能力
  - `type:improvement`: 既存能力の品質・使い勝手改善
  - `type:maintenance`: 動作価値を変えない保守・整理
  - `type:upgrade`: dependency、runtime、format のversion更新
  - `type:docs`: 文書だけで完結する成果
  - `type:spike`: 結論や判断材料を成果とする期限付き調査
  - `type:tracking`: sub-issues の進行を束ねる親
- `concern:*`: 該当時のみ複数可。現在の代表は `concern:security` と `concern:testing`。type の代用にしない。

### Project field rules

- `Workstream`: 主担当を1つだけ選ぶ。複数領域への影響は `area:*` で表す。
- `Status`: 新規は `Inbox`。作成時に `Done` にしない。
- `Priority`: `P0` は即時対応を推奨する重大障害、`P1` はblocker/高影響、`P2` は通常、`P3` は低緊急度。オーナー指定を優先し、未指定なら影響・緊急度に基づく推奨値を設定する。根拠なしに上げない。
- `Horizon`: `Now` は直近の着手推奨、`Next` は次候補、`Later` は時期未確定、`Deferred` は明示的な先送り。オーナー指定を優先し、未指定なら依存・緊急度・既知の計画に基づき `Now` / `Next` / `Later` から推奨値を設定する。時期の根拠が不足する場合は `Later`（時期未確定）とし、先送りを決定した扱いにしない。
- `Deferred`: owner が理由と先送りを明示承認した場合だけ設定し、`Review date` も作成前に確認して必ず設定する。どちらかが未確認なら write 前に停止する。
- `Review date`: Deferred 以外ではオーナーが日付を明示指定した場合に限り設定する。明確な指定は再確認せず、指定が曖昧な場合だけ確認する。指定なしでは設定しない。必要な metadata の検証は §2 に従う。

作成前 preview には、選択 Project、labels、Workstream、Priority、Horizon、Review date、本文の対象 harness、relations の予定値と判断根拠を出す。対象 harness は本文に文字列で記載し、Project field としての設定・確認をしない。Priority/Horizon はオーナー指定か AI 推奨かを区別し、推奨値の確認・承認要求・起票停止をしない（値の承認だけを理由とする停止の禁止。Deferred の確認と §2 の metadata 検証は除く）。管理値はレポート・意思決定支援の評価情報であり、着手認可ではない。着手対象・対応内容・順序の決定は `.ai/guidance/common.md` のオーナー専権に従う。

対象 harness の本文記載には、必要に応じて次の語彙を使う。

- `Claude Code`: Claude Code 固有の hooks、agents、settings、workflow
- `Codex`: Codex 固有の hooks、agents、skills、config
- `GitHub Copilot`: Copilot 固有の skills、prompts、agents、instructions
- `agy`: agy CLI/MCP 固有の連携・認証・委譲
- `Shared`: 複数 harness が共有する契約・同期基盤。該当する個別 harness も併記する
- `Other`: 上記以外の具体的 harness。本文へ harness 名を書く

### Project へ書き込めない実行環境での代替

Project を読み書きする手段が無い場合は **§7 の fail-close で停止する**。停止を報告した上で、
ユーザーが Issue の作成／更新を改めて明示指示した場合だけ Issue 本体を作成し、Project item と
field は変更せず、未設定項目を本文末尾へ記載する。live metadata 未取得、推奨値と Deferred の
オーナー確認、部分成功の報告を含む記載形式は [gh-create-issue の troubleshooting](../../troubleshooting/gh-create-issue.md) に従う。

## 6. relation を設計する

- parent/sub-issue: 成果の包含関係に使う。親の完了が子の完了を表すように構成する。
- blocked-by/blocking: 実行順の依存に使う。「A が終わるまで B を完了できない」なら B を A に blocked-by とする。
- related: 包含でも順序制約でもない参照に使う。

parent と blocker を同義に扱わない。既存 relation を読み、self relation、重複辺、循環を作らない。循環の可能性や向きの曖昧さがあれば relation を設定せず停止する。

## 7. 作成して read-back する

§1 の依頼範囲・対象とその他の判断・権限条件を満たした場合、追加の実行確認を求めず次の順序で行う。

手順 1 の直前に、§4 の [AC の目的適合性点検](../../guidance/issue-ac-review.md) の対象版、結果、処置を確認する。§5 の「Project へ書き込めない実行環境での代替」にも適用する。

1. title/body/labels を指定して Issue を1件作成する。
2. 短時間 poll/read-back し、選択した Project の confirmed Project item として auto-add されたか確認する。
3. 未追加なら選択した同じ Project へ明示追加する。別 Project を推測しない。追加に失敗したら fail-close で停止し、Issue URL、Project 未追加、fields 未設定という部分成功状態と回復案を報告する。Project を扱う手段自体が無い場合は §5 と [troubleshooting](../../troubleshooting/gh-create-issue.md) に従う。
4. Project item を確認できた後、live に解決した field/option ID で `Status=Inbox`、Workstream、§5 の Priority/Horizon（オーナー指定または AI 推奨値）、必要な Review date を設定する。必要な field/option の解決・設定に失敗した場合は後続 write を停止し、成功済みの Issue/Project 操作と未設定項目を read-back して部分成功・回復案を報告する。Project の `Harness` field は設定しない。対象 harness は Issue 本文に記載する。
5. parent/sub-issue と blocked-by/blocking を設定する。
6. Issue と Project item を再取得し、本文、labels、更新した fields、relations が意図どおりか照合する。`Harness` field は照合対象にしない。

作成時に close、`Status=Done`、archive を行わない。一部だけ成功した場合は黙って成功扱いせず、URL、成功項目、失敗項目、回復案を報告する。安全に修正できる範囲は修正後に再読込する。

利用可能な GitHub tool が body を安全に渡せるならその入力を使う。shell 経由では本文をコマンド引数へ埋め込まず、展開されない方法で用意した一時ファイルと `gh issue create --body-file <path>` を使う。`--body`、backtick、`$()`、秘密値を含む shell interpolation を避ける。

## 8. 完了報告を返す

最後に次を日本語で報告する。

- Issue のURLと番号
- title
- labels
- Project 名、Status、Workstream、Priority、Horizon、Review date（Priority/Horizon の根拠とオーナー指定／AI 推奨の別）
- Issue 本文に記載した対象 harness（`area:harness` の場合）
- parent/sub-issues、blocked-by/blocking、related
- 重複調査の主要結果
- 未設定、例外、追加判断が必要な項目

draft-only の場合は「未作成」と明記し、同じ項目の予定値と完成本文を提示する。
