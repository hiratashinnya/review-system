# Issue #895 方式設計案

**状態：設計案。方式と定義の正式採否はオーナー判断待ち。** 16工程の正本は `issue_pipeline/transition/change-lifecycle.json` 1.0.0（第19版と中身は同じ）である。この文書は規則の正本ではない。コード実装をAIに代わって行う仕組みは対象外。配備は当面手動とし、自動化は後続の判断・作業にする。

## 1. 目的と範囲

対象は、変更Issueを受けてから完了するまでの進行を、定義に沿って一貫して管理する方式である。対象物は工程の開始・終了記録、版の対応、承認待ち、停止と再開、機械検査と独立評価の記録である。コード実装そのものは担当AIが行う。工程14の配備は当面AIが手動で行い、自動化は後続で扱う。

mainへ取り込む成果物があるIssueは、変更不要の工程も根拠を記録して16工程を通る。開始時に取り込む成果物がない調査だけのIssueは対象外。進行中に取り込む変更がなくなった場合は別AIが確認し、オーナーが「取り込みなしで終了」を認めたときだけ通常の完了と区別して終える。

本案は工程を進めるプログラムの責任、AI・機械・オーナーの分担、安全境界、既存Python資産との接続を示す。transition定義の個々の条件や例外規則はここへ写さない。

## 2. 構成と責任

進行プログラムは、現在の工程とその根拠を記録し、定義が許す次の工程・待ち・確認を提示する。成果物の意味をAIの代わりに判断せず、コードを変更せず、配備・mergeを実行しない。AIは割り当てられた成果物の作成、独立レビューまたは配備受入を行う。機械検査は版・必須欄・対象範囲・検査結果など、判定できる事実を照合する。オーナーは開始・計画を承認し、mergeし、定義だけでは決められない選択を判断する。

| 工程 | 定義 `roles` | 役割の仕事 |
|---:|---|---|
| 1 目的・範囲・受入条件 | `machine`, `author_ai`, `independent_review_ai` | 著作AIが案を作り、機械が形式・対応を確かめ、別AIが独立点検する |
| 2 着手の承認 | `machine`, `owner` | オーナーが承認し、機械が対象と承認記録を確かめる |
| 3 仕様 | `author_ai`, `machine`, `independent_review_ai` | 著作AI、機械、独立レビューAIがそれぞれ作成・形式検査・評価を担う |
| 4 仕様の確かめ方 | `author_ai`, `machine`, `independent_review_ai` | 著作AI、機械、独立レビューAIがそれぞれ作成・形式検査・評価を担う |
| 5 構造化分析 | `author_ai`, `machine`, `independent_review_ai` | 著作AI、機械、独立レビューAIがそれぞれ作成・形式検査・評価を担う |
| 6 アーキテクチャ設計 | `author_ai`, `machine`, `independent_review_ai` | 著作AI、機械、独立レビューAIがそれぞれ作成・形式検査・評価を担う |
| 7 実現計画 | `author_ai`, `machine`, `independent_review_ai` | 著作AI、機械、独立レビューAIがそれぞれ作成・形式検査・評価を担う |
| 8 計画の承認 | `machine`, `owner` | オーナーが計画を承認し、機械が対象版を確かめる |
| 9 テストを作る（作業単位ごと） | `author_ai`, `machine`, `independent_review_ai` | 各作業単位のテスト手段を作成し、機械検査と独立評価を受ける |
| 10 実装（作業単位ごと） | `implementation_ai`, `machine` | 実装AIが作業し、機械が必須検査を行う |
| 11 全体検証とレビュー | `machine`, `independent_review_ai`, `finding_disposition_authority` | 機械が全必須検査を照合し、独立レビューAIが候補を評価し、指摘処置の決定者が各指摘の処置を決める |
| 12 merge | `machine`, `owner` | オーナーがmergeし、機械が実行者・対象版・結果を照合する |
| 13 統合後の検証 | `machine`, `independent_review_ai_if_needed` | 機械が検査し、定義上必要な場合は独立レビューAIが評価する |
| 14 配備 | `conversational_ai`, `machine` | 対話AIが当面手動で配備し、機械が記録と対象版を照合する |
| 15 配備の受入 | `independent_acceptance_ai`, `machine` | 配備実施者とは別の受入AIが評価し、機械が受入記録を照合する |
| 16 完了 | `machine` | 機械が必要記録・受入証拠・残件を照合して完了を記録する |

工程11の定義上の役割に実装AIは含まれない。実装AIは工程10の担当であり、工程11では機械、独立レビューAI、指摘処置の決定者が受け持つ。作業単位ごとに繰り返すのは工程9と10で、各単位の記録を分ける。工程13の統合後検証と工程15の配備受入も別々の評価・記録として扱う。具体的な開始・出口条件、例外の行き先、数値上限は定義ファイルだけを参照する。

## 3. 方式の比較

| 同じ比較軸 | 現行方式：AIが進行も担当 | 今回の案：表を読みプログラムが進行 | 既存ワークフロー基盤 |
|---|---|---|---|
| 得られるもの | 追加開発がなく、会話で柔軟に判断できる | 工程・記録・待ちの状態を一か所に置き、同じ入力を同じ定義で再判定しやすい | 実行履歴、待ち、再試行、通知などの共通機能を利用できる |
| 弱点 | 会話をまたぐと状態が散り、工程抜けや二重操作を機械で防ぎにくい | 定義と実装のずれ、版管理、移行中の二重運用を管理する必要がある | AIの意味判断や独立レビューは別に設計が必要。工程固有の承認・版束縛は追加実装になる |
| 費用 | 初期開発は小さいが、確認・復旧に人の時間がかかる | 新しい制御器、検査、記録、移行を作る費用が大きい。基盤ライセンス料は本案では前提にしない | 接続と保守が必要。利用料金・無料枠・追加費用は製品選定前で未確認 |
| 主な危険 | 文脈の欠落、抜け、承認の取り違え、操作の重複 | 誤った定義・実装が正しく見えること、未知の外部結果を誤判定すること | ベンダー仕様・権限・可用性への依存、基盤上の設定ミス、移行困難 |

**推奨は表を読み進行するプログラム。** 16工程を必ず通し、版ごとの記録と人の承認を保つ必要に対し、会話だけの進行より検査可能な境界を作りやすい。既存基盤の採用は製品・料金・権限の調査がなく、現時点では推さない。推奨は採用決定ではない。正式採否はオーナーが比較と再生根拠を見て判断する。

## 4. 定義の正本

規範となる定義は **issue_pipeline/transition/change-lifecycle.json** だけとする。説明文書は **issue_pipeline/transition/change-lifecycle.md** とし、JSONの内容を別の規則表として複製しない。本設計は責務と実装要求を記す文書であり、工程条件のもう一つの正本にはしない。

現行の正本 `change-lifecycle.json` は1.0.0で、第19版と中身は同じであり、オーナーの採否待ちである。**tmp/issue-895/steps-draft.json** 第19版、**step-conditions.md**、**step-exceptions.md** は照合材料として扱い、規範として並立させない。プログラムと検査器は同一のJSON版を読む。

### 実装者向けの読み方

| 定義のまとまり | 読むときに見るもの |
|---|---|
| `steps` | 16工程ごとの開始条件、役割、入出力成果物、合格条件、記録、戻り先 |
| `common_rules` | 全工程に共通する順序、合格の前提、版の照合と再開位置 |
| `waits` | 人・検査・資源などの待ち状態と、再開に使う条件 |
| `stop_causes` | 停止の原因区分と、後続処理を選ぶための情報 |
| `operations` | Issue・PR・配備など外部操作の種類と承認の結び付き |
| `results` | 実行や外部操作の結果区分と、その後の判定に渡す情報 |
| `execution_rules` | 工程横断の実行・再試行・中断・再開の扱い |
| `limits` | 回数・時間などの上限値と、未設定値の扱い |

プログラムへの入力は、定義の版、現在の進行状態、検査済みのイベント記録である。出力は、規則に一致した次の状態・工程または待ち・停止・外部操作の扱いと、その判断根拠になる。呼出し方式、保存先、応答の外部API形式はこの定義だけでは決まらず、実装設計で定める。ここでは規則本文を複製しない。

## 5. 定義を動かすプログラムへの要求

再生資料の分類がoutsideである事例は、工程遷移表が直接所有しないという意味であり、要件自体を捨てる意味ではない。以下を実行基盤・接続アダプター・定義検査の責任へ渡す。IDは **step-replay.json**、**step-replay-wf1.json**〜**wf3.json**、**step-replay-wf-rejudge.json** の出典IDである。

| まとめた要求 | 対応するoutside ID |
|---|---|
| 助言者の呼出しと役割分担、stacked作業のbase PR・初回branch作成 | Fa, F1b |
| branch/worktreeの所有・adopt・残留検査、回収、base統合中断の復元、同じbranchでの再開 | S5, S12, S13, S14, S17, S18 |
| handoff先の解決・書込み失敗、worktree解放と証拠保存の両立 | R14, S15 |
| 生存中の担当を再開するSendMessageのmatcher・場所binding、削除後の誤起動防止 | S8, S9 |
| wrapperが作った検査済みcacheの扱い、CLI commandと引数の整合 | CMT-01, CMT-03a |
| 同一dispatch内の複数Run、source snapshot変更の承認、起動先と入力版のbinding | S16 |
| 実装入力の型・artifact・計画・テスト設計の版とdigestのbinding | CMT-03c |
| 既存資料の再利用方針と余分な成果物の抑制 | WF-01-k |
| Cloud投影の取得不能・鮮度の表示 | WF-10-a, WF-10-b |
| 直接dispatch・状態変更の権限、本人確認、正規Runと成果物の来歴確認 | WF-11-a, WF-14-a, WF-14-c |
| 複数Changeの同時進行、容量上限、修復のまとめ方、依存循環とdeadlock解消 | wf21-cross-change-isolation-and-cap, wf25-repair-allowed-at-open-change-cap, wf25-one-repair-covers-all-defects, wf25-no-deadlock-for-other-changes, wf30-deadlock-break-capacity, R-03-multiple-changes-in-one-run-model |
| 会話外の承認イベント取得と、再開時に止まっている項目をまとめて見せる通知 | wf22-external-approval-event, wf22-stopped-items-on-conversation-open |
| 提供元全体へ適用する利用上限の冷却時間 | wf29-provider-global-cooldown |
| 配備対象とAI指示の組み合わせの互換性・版検査 | wf23-unverified-code-prompt-pair |
| 制御プログラム自体の部分停止、再有効化、rollback | wf28-partial-stop-and-control-rollback |
| 待ち依存の循環検査、単一の定義を使う検査器、全状態探索、条件重複検査、変異検査、再生、出典・版の追跡 | IV-12-check-wait-exits-and-cycles, R-01-single-versioned-definition-and-pure-decision, R-02a-exhaustive-state-space-check, R-02b-mutation-tests-for-guard-omissions, R-03-requires-cycle-registration, R-04-check-condition-priority, R-05-replay-wf-and-50-transitions-deterministically, R-06-source-and-version-traceability |

この表の配属先は、アーキテクチャ・安全境界・検査計画で確定する。定義外の項目を遷移条件へ押し込まず、担当決定までは未割当として追跡する。既存50事例、WF事例の最終分類・最終再生結果は、この設計書だけでは確定しない。

### 信号の読み取りと実行の境界

実機の観測（§8）から、次もプログラムへの要求とする。どれも工程の順序や行き先は変えない。

| 要求 | なければ起きること |
|---|---|
| 実行先と版ごとに、「どの信号の組がそろえば、どの停止原因か」の判定表を1つ持つ。組がそろわなければ原因不明とする。版が変わったら、確かめ直すまでその版の判定を使わない | 終了コード1だけで利用上限と決め、誤って待つか、誤ってやり直す |
| 止める信号を送るときは、誰が何のために止めたか（本人の要求、時間の上限）を先に記録する | 自分で止めた実行を、原因不明や PC の停止と取り違える |
| 原因不明やログイン切れで知らせるときは、読み取った信号をそのまま添える | 本人が何を直せばよいか分からない |
| 工程の Run は、会話から切り離して起動する。会話機能の背後実行を使わない | 会話の画面を閉じると、作業が途中で止まる |
| Run の開始条件の確認と、Run の登録（作業場所・branch・外部操作の範囲）を、途中に割り込めない一つの操作にする。残った登録は、前の Run の終了を確かめてから外す | ほぼ同時の2つの起動が、どちらも「動いている Run はない」と見て通る |
| Run に、作業場所・branch・対象の commit を結び付け、再開のときに照合する。違えば止めて知らせる | 別の作業場所へ、保存した続きを当てはめる |
| 作業場所を `/tmp` の下に置かない。作業の受け渡しにも `/tmp` を使わない。使うなら書ける範囲から外す | Codex の通常の設定では、作業フォルダの外でも `/tmp` は書けるので、ほかの Run のファイルを変えられる |
| 終了は、結果の行、イベント、子プロセスの有無を合わせて確かめる。出力ファイルがあること、成功の応答が来たことだけで終わったとしない | 背後の処理が動いているうちに、次の工程を始める |

## 6. Python資産の扱い

オーケストレーターをC#/.NET 10にする判断は、2026-12-13のオーナー回答として **tmp/issue-895/HANDOFF-main.md** に記録されている。既存Pythonを一括移植せず、工程進行の正本と専門機能を分ける。

| Python資産 | 方針 | 新方式での位置づけ |
|---|---|---|
| issue_start | 進行責務を置き換える | 新制御器へ工程選択・記録・再開を移す。既存の起動・安全検査は代替確認まで残し、移行確認後に重複する進行判定を止める |
| gitgate / worktree_ledger | 継続利用候補 | branch、worktree、回収の既存機能を接続する。制御器が独自に削除・奪取しない |
| karte | 継続 | 指摘の原本と処置履歴を保つ。進行状態と二重の指摘台帳を作らない |
| issue_envelope | 継続・境界調整 | artifact、依存、受入条件、版・digestの既存契約を使う。C#とのschema/API境界と正本は詳細設計で確定 |
| adr | 継続 | 設計判断の記録に限定し、工程状態や承認台帳には使わない |
| maintainability_lint / defect_metrics / harness_trace | 継続・拡張候補 | 品質・指標・参照の証拠として使い、C#側の検査を加える。Pythonだけが緑でも全体合格とはしない |
| 旧工程gate・重複する進行状態 | 新制御器へ切替後に停止 | 移行済みの入口から重複判定を外す。新旧併存中に旧gateを先に消さない |

実装順と具体的なCLI、schema変換、保存形式はこの文書で決めない。正本の移行と各入口の切替条件を実装設計でそろえてから段階移行する。現時点の採用・置換完了を意味しない。

## 7. 安全と既存設計の境界

- 工程2の着手承認、工程8の計画承認、判断不能な指摘・例外の処置はオーナーが行う。承認は対象の版と結び付け、AIの自己申告だけで本人の操作と見なさない。
- mergeを実行できるのはオーナー本人だけ。プログラムとAIはmergeしない。プログラムは候補・実行者・結果を照合する。
- 配備はmerge承認の範囲で当面AIが手動実行し、工程15で別のAIが確認する。配備の自動化は後続の判断・作業にする。
- 各AIには工程に必要な最小権限だけを与える。秘密情報を成果物、会話、再生データ、ログへ書かず、必要な実行時だけ保護された保管先から参照する。実装方式は後続設計で定める。
- 外部操作は送信前の記録、実行後の読み戻しと結果照合を要する。結果不明なら実体を照合し、適用済みか確かめずに再送しない。Issue・PR・配備への操作権限は操作ごとに分離する。
- GitHubのbranch protection等は追加の境界として利用できるが、実際の設定状態は別に確認する。外部の権限設定を確認済みと仮定しない。

### 7.1 維持する既存決定

| 既存決定 | 今回の設計での扱い |
|---|---|
| FBK-20261017 工程別worktreeと前進時の同一branch継承 | Runと工程記録を同じworktree・branchへ結び付ける。 |
| #829 上限出力を伴う停止だけ同じ役割を再dispatch | 2027-01-01 のオーナー決定で広げる。終了と外部影響を確かめ、原因が定義の `stop_causes` で自動の再試行を認めたものなら、同じ工程で2回まで（時間切れは別に1回）やり直す。model/reasoning の設定は下げない。原因不明は再試行せず本人に知らせる。 |
| #859 AC9 台帳最小化、生存判定にlockを使わない | 冗長な状態台帳やlock/PIDを既定で増やさない。 |
| #354 / #559 残留reviewerを古い作業面へ送らない | reviewerの対象を固定し、残留中の古い作業面を使わせない。 |
| #354 / #559 branch不明時の残留確認 | 対象branchが不明なら、無関係と確認できない残留を無視しない。一方、全dispatchを一律拒否する方式へ戻さない。 |
| #662 released・回収済み前の継承拒否 | 回収・releaseの順序を迂回しない。 |
| #858 Issue木変更の前後記録と実反映 | Issue木の変更は既存記録と実反映の手順に従う。本設計で子Issueを変更しない。 |
| #426 adopt-branchのlocal ref tip不一致拒否 | 多重の守りとして維持する。根拠はオーナーの方針（Issue #426 のコメント、2026-08-24：作業場所の解放時に直すことを優先し、両立するなら adopt 側も変える）、`.ai/rationale/gitgate-adopt.md` の stage 4、merge 済みの PR #432（2027-01-02 照合）。最終案そのものへの承認の文は見つかっていない。 |
| #517 write/read-only roleからTask/Agentを出さない | 工程制御の移管を理由にrole権限を広げない。 |
| 承認外source差分・未追跡sourceの拒否 | 緩和しない。 |
| 是正当事者のkarte ingest禁止 | 原本の作成・評価と是正を同じ文脈にしない。 |
| FBK-20261110 1 PRでACを満たし、大きいIssueは着手時に分割 | 新方式の導入を理由にACとPRの境界を変えない。 |
| FBK-20261208 壊れたgateの代行 | 移行中は現行代行を保つ。恒久方式の故障対応は一件ごとに一度のオーナー認可を要する。 |
| FBK-20261208 issue-pipelineは全面再設計後に直す | 再設計の前に個別Issueを先行修正する方針へ戻さない。 |
| FBK-20261209 関連Issueを再設計に合わせて改訂・統合 | AC10と後続のオーナー承認に従う。 |

これらの既存決定を覆す提案はない。機械が原因を確認した停止への再開範囲と、移行中の代行を残した恒久工程の認可は、新しい工程への適用範囲を定める決定であり、既存根拠の撤回ではない。

### 7.2 解除しない設計制約

| 制約 | 保つ条件 | 主な実装境界 |
|---|---|---|
| 固定profileと実行条件の束縛 | profile pinを緩めない。 | runner起動前の認可 |
| cwd一致 | 要求・Runのcwdと対象worktreeを一致させる。 | runner adapterとartifact/Run受理 |
| project trust | untrusted worktreeのproject allow設定を許可根拠にしない。 | 実行前のGuardrailとCLI設定評価 |
| read-only profile | 読み取りroleへ書込み権限を与えない。 | Guardrail/tool profile。本Issueで個別許可行を決めない。 |
| merge禁止 | AIとオーケストレーターはmergeしない。 | 外部操作の権限境界。オーナー本人が実行 |
| 独立レビューとオーナー承認 | 機械化を理由に省略しない。 | workflow contractとreview handoff |
| 使用中worktreeの奪取禁止 | 実行中のworktreeを別Runが取得・削除しない。 | gitgate/worktree adapter |
| collect/release迂回禁止 | 回収・解放の既存手順を飛ばさない。 | gitgate境界。移行中も適用 |

### 7.3 関連Issueとの担当境界

工程の順序・受渡し・完了責務は#895、認可・真正性・改ざん防止の機械強制は所有Issueが担う。次の担当境界は**architecture_v0.9.6.md §8.10のowner決定（2026-12-24）**で決まっている。

| 対象 | #895が決める工程契約 | 関連Issueが担う安全強制・実装 | 状態 |
|---|---|---|---|
| #893 hook/CLIのPython信頼境界 | 工程gate異常時の処置。起動不一致を合格にしない | Python起動root、`-P`、版guardなど起動方式 | 起動方式は#893の設計対象 |
| #694 item 1–3 | 工程継続・latest owner・同一branch・作業面の契約 | 移管されたgate/author continuationの実装は#662 | 移管済み |
| #694 item 4/5/7、item10 startup | gate結果・工程のfailure/wait条件 | hook/CLI起動とPython import trustは#893 | 移管済み |
| #694 item 6/8/9、item11(a)(b)(e)(f)(g) | 工程判断やRun bindingを変える場合の適合制約 | Codex hook root、quote、文書一覧、環境摩擦の残件は#694 | #694が保持 |
| #694 item10 gate failure | 異常時にALLOWを出さず、工程stateを偽らないpolicy | policyに従う起動/回復adapterは#893候補。issue分割は案 | 通さずに止め、復旧を確かめてから続ける。定義の `infrastructure_failure` に従う |
| #694 item11(c)/(d) | 残留worktree guardの対象・終了証拠 | 同一のresidue/liveness pathは#559。別経路なら#694に残す | #559観測との一致条件を#694 ACへ記録 |
| #803 pr-reviewer権限分離 | review原本の受理、投稿主体・時点、隔離作業面handoff | 投稿経路、隔離、最小Write権限、異常時拒否 | 境界は 2026-12-24、投稿方式（プログラムが全文を転送）は 2027-01-02 に決定 |
| #857 上位工程の指摘自動確定 | 正規review原本・dispositionの受渡し、停止/再開 | 原本真正性・target binding、承認済policyの自動確定。許可範囲は拡張しない | 2026-12-24に決定 |
| #826 branch operation/start binding | 着手・work-surface handoff・再開・統合のstate transition | verb authorization、actor/target/OID束縛、拒否 | 2026-12-24に決定 |
| #784 finding-triager提案mode | 原本受理→独立triage→提案/判断待ち、failure return | 原本保護、別Run/old version拒否、独立性、suggest-only、無断更新拒否 | 2026-12-24に決定 |
| #875 handoff recovery | 工程ごとの完了証跡・後工程の開始条件・failure state | handoff回収とcollect/release adapter | 機構は実装裁量、条件はP1/P2 |
| #868 resume worktree | location/branch/commitをRunにbindし不一致を拒否 | worktree保持・再生成・回復のadapter | 記録した commit から作り直し、新しいRunで始める。照合できなければ止める |
| #810 reviewer handoff | step 11の評価・finding recordと対象版binding | path guard、reviewer handoff/retry、Write排他 | 検査した場所だけに書く。出し直しは新しい試行として追記する |
| #793 review envelope | step 11の評価結果とfinding処置を要求 | canonical envelope/report grammarとparser | 書式と ID の規則は1か所に置き、合わなければ起動前に拒否する |
| #885 stacked entry | step 1/2のworkflow recordとstart gate接点 | stacked branch/base_pr/base_oidの入口binding | 最初の版では積まない（2027-01-02 決定）。#885 は残して後で検討 |
| #663 ST/IT-TC | step 9 test-means作成とindependent review、step 10 implementation | 既存role名へのmapping | mapping detailは実装で決めてよい |
| #714 SubagentStop | 終了照合前に後工程へ進めないwait/stop条件 | receipt/hold hookと実行基盤の回収処理 | 機構は実装裁量、終端条件はJSON |
| #409/#896 ledger | 工程recordとRun identityの必要項目を定義 | AgentRun lifecycle/close gate (#409) とworktree ledger (#896)の永続所有 | 実行の状態は #409、#896 は dispatch と agent_id の対応だけ |
| #426 local ref tip mismatch | 同一branchでの安全なresumeでもlocal-ref拒否を通す | worktree解放時のref cleanupを優先し、両立時にadopt側変更 | 根拠はIssueコメント 2026-08-24、stage 4、PR #432を2027-01-02照合 |

2026-12-24の決定では、#803/#857/#826/#784の工程境界は確認済みである。旧版の「目的確認待ち」を残さない。各方式の根拠と、採らなかった案は [対応表](895-resolution-map.md) §2.2 と §6 に置く。

## 8. 実機観測と公式資料

以下は **tmp/issue-895/2b-wug-observations-r1.md** と旧設計のPoC記録を読み直した要約である。ここで再実験はしていない。各前提について、観測できたこと、設計に効くこと、未確認の範囲を分ける。

| 前提 | 分かったこと | 設計に効くこと | まだのこと |
|---|---|---|---|
| 1. 利用上限の見分け（Claude / Codex） | Claude Code 2.1.358の非対話実行8回はすべて `rate_limit_event` の `status=allowed` で、出力に利用率と戻る時刻があった。別の対話CLI記録では実際の上限停止116件を確認した。Codex CLI 0.180.0の記録ファイルには利用率と戻る時刻があるが、調べた1,863記録に実際の上限停止はなかった。 | 上限の状態と戻る時刻は実行中にも読める。Claudeは出力、Codexは記録ファイルから読む。終端結果はこれらの観測と照合し、終了コードだけで上限・成功を判定しない。 | Claude非対話実行が本物の上限に達した際の終端出力、Codexで本物の上限に達した際の文言・分類値。 |
| 2. PC停止・再起動 | 2026-12-29に `wsl --shutdown` を1回実行。起動識別子が変わり、前のprocessは残らなかった。別の試行ではClaudeが背後の `sleep 900` 完了前に `result=success` を返し、約2秒後もprocessが動いていた。 | 成功の応答と背後の処理終了は別の事実として扱う。再起動検出と、実行終了・外部影響の照合を行う。 | 実行途中で切れた出力の形、Windows自体の再起動。観測した再起動は実行開始から約23分後で、対象Runは先に結果を返していた。 |
| 3. 会話を閉じた後の継続 | 試験用processで4通りを各1回確認。会話機能の背後実行は画面を閉じると停止し、`setsid` で切り離したprocessは会話を閉じても続いた。終了時に停止・背後へ移す・待つ選択が出る場合もあった。 | 継続が必要なRunはオーケストレーターが切り離して起動する。次の会話ではRunの終了と外部影響を確認してから進める。 | Windowsの全ウィンドウ終了、「背後へ移す」を選んだ後、各条件の反復。 |
| 4. 二重起動防止 | 記録・資料から、同じ実行を同時に再開させない仕組みがオーケストレーターにあるとは確認できない。 | 二重起動拒否と一つの書込み主体の管理は自前で設ける。 | 具体方式、競合時の動作、実装・実行証拠。 |
| 5. 別folderからの再開 | Claude公式資料はsession IDやtranscript pathによる再開を説明するが、別folderからの実機再開は試していない。Codexのfolder条件は旧版記録の資料要約にあり、今回実機確認していない。 | handoff時と再開時のcommit、承認済み対象、変更範囲を照合する。 | Codexの元資料に基づく詳細、Claude/Codex両方の別folder再開条件と実機結果。 |
| 6. 切り離し起動と停止 | 短い`sleep`中の観測ではClaude Code 2.1.358のSIGTERMは約0.9秒・終了コード143・結果行なし、SIGINTは約0.9秒・終了コード0でもerror resultだった。Codex CLI 0.180.0はSIGTERM/SIGINT各1回で約0.7秒・終了コード1。SIGKILL後は両方で子processが残った。 | 終了コードだけで正常終了としない。強制終了後は子processと外部影響を照合する。 | 長時間、書込み中、agent実行中での停止。Codexは通常signal各1回のみ。 |
| 7. Codex出力の同等確認 | `--output-schema` と `-o` は動作した。中断時にも `-o` のファイルが空で作られた。通常終了時は `turn.completed` が出た。hook は非対話の実行でも動き、66実行で115件の命令を実際に差し止めた。`-s read-only` は書込みを拒み、`-s workspace-write` は作業フォルダの外を拒んだが、`/tmp` の中は書けた（2027-01-02、各1回）。 | 出力ファイルの存在を完了証拠にしない。イベントと内容を確認する。書ける範囲は `/tmp` も含めて決める。 | 信頼していない hook の扱い、役割ごとに道具の名前で制限できるか。 |
| 8. GitHub統合先条件 | GitHubの保護branch公式ページを今回開き、public repositoryのGitHub Freeで保護branchを使えること、required status checksを設定できることを確認した。 | 保護設定を追加境界として使えるが、設計だけでリポジトリ設定済みとはみなさない。 | このrepositoryの実設定。rulesets・merge queue・プラン説明の詳細は旧版記録からの引継ぎのみ。 |

旧版の成立性PoCでは、Claude Code 2.1.339の短い実行4回でrole別tools、hookのdeny、構造化出力を確認した。直接起動を拒否してもbash経由で迂回できた例がある。Claudeの短いrunに限るため、Codex同等性、長いRun、resume、全hook・権限境界を証明したものではない。

次の表は、8前提を証拠の種類で分け、現行定義にある受け口を名前で示す。低レベルのOS・CLI信号に対応する専用の `fact_catalog` 項目はない。信号を工程実行の終了・原因へ結び付ける部分は設計案であり、定義JSONを変更したものではない。信号をどう読み取るかはプログラムへの要求とし、§5 の「信号の読み取りと実行の境界」にまとめる。どの信号も、決められなければ「原因不明」として止めて知らせる行き先が定義にある。表に出てくる `2b-wug-…` は、リポジトリに入れていない観測の作業記録である。

### 8前提の区分と対応

| 前提 | 区分 | 根拠（文書・URL、または観測版・日付） | 現行定義の受け口（JSONに実在する名前） |
|---|---|---|---|
| 1. Claude / Codex の利用上限 | 実機で確かめる | `2b-wug-observations-r1.md`・`2b-wug-limits-r1.md`（Claude Code 2.1.358、Codex CLI 0.180.0、2026-12-29）。[Claude Code: Run programmatically](https://code.claude.com/docs/en/headless)、[Codex: Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) | event: `run_finished`。fact: 専用項目なし。stop_causes: `usage_limit`、`unknown_execution_failure_cause`。waits: `usage_limit_recovery_time`、`owner_action`。execution_rules: `stop_cause_observed` → `confirm_and_lookup_stop_cause` |
| 2. PC停止・再起動 | 実機で確かめる | `2b-wug-observations-r1.md`（WSL2、2026-12-29、再起動1回。ただし対象Runは先に結果を返した） | event: `run_finished`、`run_termination_verified`。fact: 専用項目なし。stop_causes: `computer_interruption`、`unknown_execution_failure_cause`。waits: `run_termination_reconciliation`、`retry_trigger`、`owner_action`。execution_rules: `run_finished` → `evaluate_current_step`、`run_termination_verified` → `pause_after_termination_preserving_state` |
| 3. 会話を閉じた後の継続 | 実機で確かめる | `2b-wug-observations-r1.md`（Claude Code 2.1.358、2026-12-29、4通りを各1回） | event: `run_finished`、`run_termination_verified`。fact: 専用項目なし。stop_causes: `computer_interruption`、`unknown_execution_failure_cause`。waits: `run_termination_reconciliation`、`retry_trigger`、`owner_action`。execution_rules: `conversation_started` → `reconcile_running_run_then_recheck_all_waits`。会話を閉じるevent型はない |
| 4. 二重起動防止 | 設計で自前に防ぐ | [Claude Code: Manage sessions](https://code.claude.com/docs/en/sessions)（調査記録2026-12-29）。同じsessionの同時再開は記録を混ぜうる | event: `run_finished`。fact: 排他・lock専用項目なし。stop_causes: 該当なし。wait: `run_termination_reconciliation`。execution_rules: `step_start_check_completed` → `start_step_or_enter_owner_wait`（未解決Runについて作業場所・branch・外部操作がすべて別だと機械が証明できない場合は開始を保留）、`conversation_started` → `reconcile_running_run_then_recheck_all_waits` |
| 5. 別folderからの再開 | 文書で決まる | [Claude Code: Run programmatically](https://code.claude.com/docs/en/headless)、[Claude Code: Manage sessions](https://code.claude.com/docs/en/sessions)、[Codex: Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)（出典記録2026-12-29） | event: folder条件を持つ型なし。fact: cwd・folder・session対応の項目なし。stop_causes: 該当なし。wait: `run_termination_reconciliation`。execution_rules: `owner_resume_requested` → `resume_reconciliation_or_saved_position` |
| 6. 切り離し起動と停止 | 実機で確かめる | [Claude Code: Run programmatically](https://code.claude.com/docs/en/headless)（停止の説明）。`2b-wug-observations-r1.md`（Claude Code 2.1.358、Codex CLI 0.180.0、2026-12-29） | event: `run_finished`、`run_termination_verified`。fact: signal・exit code専用項目なし。stop_causes: `computer_interruption`、`unknown_execution_failure_cause`。waits: `run_termination_reconciliation`、`retry_trigger`、`owner_action`。execution_rules: `run_finished` → `evaluate_current_step`、`stop_cause_observed` → `confirm_and_lookup_stop_cause` |
| 7. Codex出力・hook・役割別制限 | 実機で確かめる | `2b-wug-observations-r1.md`（Codex CLI 0.180.0、2026-12-29、追記2027-01-02）。[Codex: developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)、[Codex: hooks](https://learn.chatgpt.com/docs/hooks)、[Codex: subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) | event: `run_finished`、`exception_observed`。fact: hook・role専用項目なし。stop_causes: `malformed_output`、`permission_denied`、`unknown_execution_failure_cause`。waits: `run_termination_reconciliation`、`retry_trigger`、`owner_action`。execution_rules: `run_finished`、`stop_cause_observed` |
| 8. GitHub統合先の条件 | 文書で決まる | [GitHub: Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)、[GitHub: Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)、[GitHub: Merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)、[GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)（出典記録2026-12-29） | events: `integration_target_advanced_before_merge`、`integration_target_advanced_after_merge`、`owner_merge_committed`。facts: `s11_candidate_is_current`、`s12_start_merge_target_identified`。wait: `owner_merge`。execution_rules: `integration_target_advanced` → `invalidate_only_step11_pass`、`owner_merge_committed` → `record_owner_merge_and_advance` |

### 観測した信号と分岐

「原因が確かめられた」は、終了コードや単独の出力欄だけでは真にしない。下表の複数信号を同一Runへ結び、プロセス終了と外部影響を確認してから `run_finished` / `stop_cause_observed` に進める案である。定義は「確かめた原因」を受け取って行き先を決めるだけで、信号の組から原因を決める条件は持たない。CLI の版ごとに変わるので、工程の定義と分けてプログラムの側に置く。分岐の「ある」は、この読み取りの結果を受ける行き先が定義にあるという意味である。

| 信号 | 実行先・版・観測回数 | 読み取り案（event / fact） | 定義の行き先 | 分岐 |
|---|---|---|---|---|
| `rate_limit_event.status=allowed`。同じ出力に `overageStatus=rejected` もある | Claude Code 2.1.358、8/8回 | これは利用上限停止ではない。`overageStatus` の拒否だけも原因にしない。factなし。終端eventにしない | Runが続く間は現位置を維持。後で実行が止まった場合だけ終了照合 | ある（継続扱い）。上限の分岐には使わない |
| `apiError=usage_limit_reached`、`error=rate_limit` / 429、同じ記録の `rate_limit_info.status=rejected`・`rateLimitType`・`resetsAt` | Claude Code 2.1.296〜2.1.337の対話CLI履歴、116件。2.1.358の `-p` では未観測 | この組と同一Runの終端失敗・終了確認がそろった場合だけ `usage_limit` とする案。factなし。`run_finished` 後に原因を確定 | `usage_limit_recovery_time`。通常の同工程再試行上限到達時は `owner_action` | ある（行き先あり）。信号の組の条件は §5 |
| Codexの `token_count.rate_limits`（使用率・reset・`rate_limit_reached_type` 等） | Codex CLI 0.180.0、履歴1,863件中、直近40ファイルの1,824行を調査。上限停止なし、使用率最大83% | 使用率・resetは実行中の状態情報であり停止原因ではない。factなし | 停止していない限り現位置。停止後に他の終端信号と照合 | ある（未停止は続行）。上限到達の判定材料としては未検証 |
| Codex `turn.failed.error.message` の利用上限の文言（`hit your usage limit` など）と exit 1 | Codex CLI 0.180.0 のソース調査。動かしているプログラムにも同じ文言と版番号があることを確認（2027-01-02、読み取りだけ）。本物の上限は0回 | `turn.failed` とソースにある利用上限の文言が同じ Run にそろい、プロセスも終わっていれば `usage_limit` とする案。文言だけ、exit 1 だけなら原因不明。版が変わったら文言を確かめ直す | `usage_limit_recovery_time`。組が欠ければ `unknown_execution_failure_cause` → `owner_action` | ある。本物の出力は未確認 |
| Codex `error` event のUsageLimitReached系文言候補。ただし `turn.failed` なし | Codex CLI 0.180.0 source調査、実機回数なし | retry中のerror eventもあり得るため終端とみなさない。Run中なら待つ。終了したのにterminal eventがなければ原因不明。factなし | 実行中・終了不明は `run_termination_reconciliation`。終了確認後も対応がなければ `unknown_execution_failure_cause` → `owner_action` | ある（一般の不明原因経路）。上限確定分岐はない |
| `error=server_error` とHTTP 500 | Claude Code の対話の履歴（版・件数は記録なし） | 同じ Run の失敗の終わり方と、プロセスの終了がそろえば `temporary_execution_failure` とする案。error 欄だけでは確定しない。工程を動かすプログラム自身の故障（`infrastructure_failure`）とは分ける | `retry_trigger`（5分空けて、同じ工程で2回まで）。上限に達したら `owner_action` | ある（原因を確かめた後） |
| `error=authentication_failed` | Claude Code の対話の履歴（版・件数は記録なし） | 専用の停止原因はない。推定で新しい分類を足さず、読み取った信号を知らせに載せる | `unknown_execution_failure_cause` → `owner_action`。本人がログインし直して「解決した」と答えると、同じ位置から続く | ある（止めて知らせる経路） |
| SIGTERM、exit 143、`result` 行なし | Claude Code 2.1.358、3回、0.87〜0.97秒 | 誰が止めたかで分ける。本人の停止要求なら要求として扱い、時間の上限でプログラムが止めたなら `execution_time_limit_reached`、起動識別子が変わっていれば `computer_interruption`。どれの記録もなければ原因不明。exit 143 だけで決めない | 順に、`request:stop`、`retry_trigger`（時間切れは1回まで）、`retry_trigger`、`owner_action`。終了が未確認なら `run_termination_reconciliation` | ある |
| SIGINT、exit 0、`is_error=true`、`terminal_reason=aborted_tools` | Claude Code 2.1.358、3回、約0.87秒 | exit 0 でも成功にしない。止めた者の分け方は SIGTERM と同じ | SIGTERM と同じ | ある |
| SIGKILL、exit -9、親process終了後も子processが残る | Claude Code 2.1.358は有効2/3回、Codex CLI 0.180.0は1回 | 子processが残る間はRun終了にしない。`run_finished`を確定せず、process有無と外部影響を照合 | `run_termination_reconciliation` の `still_running_or_unknown` → 同wait。未解決なら `owner_action` | ある |
| Codex SIGTERM / SIGINT、exit 1、`turn.completed` なし | Codex CLI 0.180.0、各1回、約0.67秒 | 止めた者の分け方は Claude の SIGTERM と同じ。exit 1 と `turn.completed` の欠落だけでは原因不明 | Claude の SIGTERM と同じ | ある |
| `boot_id` が前後で変わる | WSL2、2026-12-29、1回。対象Runは再起動前に終了済み | 起動ID差だけではRun中断としない。再起動前の実行中記録、終端receiptなし、再起動後のprocess不存在がそろえば `computer_interruption` とする案。factなし | `conversation_started` → `run_termination_reconciliation`。組がそろわない場合はunknown扱い | ある（再開時照合）。信号の組の条件は §5 |
| `result=success` の後も背後のprocessが残る | Claude Code 2.1.358、1回（結果約2秒後にも稼働） | `result`だけで `run_finished` としない。子processが動く間は実行終了未確認。factなし | `run_termination_reconciliation` の `still_running_or_unknown` → 同wait | ある |
| 会話機能の背後実行で `/exit`。閉じる前に停止・背後移動・待機の選択が出る | Claude Code 2.1.358、1回。選ぶまで会話は閉じず、処理も続く | 工程の Run は会話機能の背後実行では起動せず、切り離して起動する（§5）。この選択は工程の Run には出ない | 対象外。会話側で動かした処理は工程の記録に使わない | 要らない（起動の仕方で避ける） |
| 会話機能の背後実行を画面ごと閉じるとSIGTERMで停止 | Claude Code 2.1.358、1回、1秒以内 | 上と同じ理由で、工程の Run には当てはまらない。誤って会話機能で起動されたものは正規の Run として受け入れない | 正規の Run が同じ終わり方をした場合は、SIGTERM の行に従う | ある |
| `setsid` で切り離したRunは `/exit` 後も画面を閉じた後も継続 | Claude Code 2.1.358、各1回 | 新会話開始時に稼働中記録を検出し、`conversation_started` による照合へ。factなし | 稼働中なら `run_termination_reconciliation` の同wait。終端確認後に保存位置へ戻る | ある（次回会話での照合）。会話close自体のeventはない |
| 中断後に `-o` の空ファイルが作られた | Codex CLI 0.180.0。回数の記録なし | ファイルの存在・空であることを成功や形式不良と決めない。`turn.completed`・終端出力・signalを合わせる。factなし | interruptionを確認したら `computer_interruption` → `retry_trigger`。正常完了なのに必須出力が空なら `malformed_output` → `retry_trigger`。決められなければ `unknown_execution_failure_cause` → `owner_action` | ある（一般分岐）。空ファイルの扱いは §5 |
| Codex PreToolUse hookによる `Command blocked ...` | Codex CLI 0.180.0、非対話66実行中115件（50実行） | 明示denyが同じRunにあり、それが終端原因なら `permission_denied`。deny後もRunが正常終了したなら停止原因ではない。factなし | terminal failureなら `owner_action`（自動再試行なし）。実行継続中は現位置 | ある（原因として確認された場合）。hook deny専用factはない |
| PreToolUse開始後の完了行なし | Codex CLI 0.180.0、17件（6実行）、理由不明 | 開始と完了の欠落だけではhook失敗・Run失敗と決めない。process状態を照合。factなし | 稼働・終了不明なら `run_termination_reconciliation`。終了後も原因不明なら `unknown_execution_failure_cause` → `owner_action` | ある（unknown fallback）。hook固有の説明分岐はない |

Codex hookの実行自体は上記66実行で確認済みだが、未信頼hookの挙動と役割ごとの許可表は未確認である。Codexの正常完了で観測された `thread.started`、`turn.started`、`item.*`、`turn.completed` の並びは、完了eventと終了状態の照合に使う。`turn.completed` の欠落だけでは原因を決めず、上記の停止signal・process終了と同じRunへ結び付ける。

### 公式資料の確認範囲

| 本稿作成時に実際に開いたページ | 確認した範囲 |
|---|---|
| [Claude Code: Run programmatically](https://code.claude.com/docs/en/headless) | 非対話実行、構造化出力、停止・背景処理の説明 |
| [Claude Code: Manage sessions](https://code.claude.com/docs/en/sessions) | session再開、sessionとproject directory、記録の扱い |
| [Codex: Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) | `codex exec`、JSONL event、schema出力、sandbox |
| [GitHub: Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) | public/freeでの利用条件、required status checksなど |

次は前の版の出典記録だけを引き継いだ。今回の執筆時にページ本文は開いていない。

- Claude Code: [Environment variables](https://code.claude.com/docs/en/env-vars)、[Errors](https://code.claude.com/docs/en/errors)、[Hooks](https://code.claude.com/docs/en/hooks)
- Codex: [developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)、[hooks](https://learn.chatgpt.com/docs/hooks)、[subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- GitHub: [Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)、[Merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)、[GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)

## 9. 品質保証候補・既知不具合・判断待ち

### 9.1 プログラム作成時の検査候補

以下は実装・検査設計時に使う候補であり、実装済み・採用決定済みという意味ではない。

| 検査の種類 | 確かめるもの |
|---|---|
| nullable・型・コンパイラ警告・静的解析 | 欠落値、戻り値、状態・権限境界の誤り |
| schema・契約検査 | 定義、イベント、工程記録、handoffの形と必須欄 |
| 有限状態・不変条件検査 | 正規定義の条件、禁止遷移、工程飛ばし、終了条件 |
| fault injection | timeout、CLI異常終了、壊れた出力、外部停止、worktree消失、再開 |
| property-based検査 | パス、入力境界、schema値の組合せ |
| mutation検査 | 遷移条件・拒否条件を外したとき、検査が失敗するか |
| 独立AIレビュー | 要求との整合、意味、脅威境界、検査で扱えない相互作用 |
| 結論recordの完全性検査 | snapshot、対象集合、照合方法、結果、理由、作成者・Runを記録し、独立評価者が抜けを照合できるか |

### 9.2 既知不具合の母集合とコメント

母集合の正本は `issue_pipeline/README.md`「固定した母集合」と `issue_pipeline/as-is-pfd-gap.md` §§3、4、6。N1〜N9、B-1〜B-3、F/Fa/R/Sの50遷移、RC1〜RC14、G1〜G22、D/Lをここで再掲しない。追加コメントの元記録は `tmp/issue-895/issue-895-comments-20261219-23.md`。GitHub URLは `issue_pipeline/transition/review-cases.md` のコメント表を参照する。

| コメント | 期待する扱い | 受け持ち |
|---|---|---|
| C895-1 起動口が自分で作った検証済みcacheを拒否する | 工程定義にはpyc provenanceやcache pruneの規則がない。自己生成cacheを拒否しない入口の扱いを決める。 | プログラムへの要求 |
| C895-2 stop済みartifactを直すRunが起動前検査で拒否される | 工程9の開始条件は工程8の有効な承認と次の作業単位を要求し、工程9自身の過去成果物の合格は要求しない。 | 定義で防ぐ |
| C895-3a `--round` が契約にない | command syntaxは工程順序や合否ではなくrunner／CLI interfaceの契約である。 | プログラムへの要求 |
| C895-3b 直前role receiptが欠けている | 工程10は同じ作業単位の工程9合格を要求し、記録が欠ける場合は合格にせず理由を示して `owner_action` で止める。 | 定義で防ぐ |
| C895-3c 実装入力の型・artifact・計画・テスト設計の版が結び付かない | 工程定義は工程版と作業単位の入力を要求するが、runner envelopeのartifact／digest field schemaは定めない。 | プログラムへの要求 |
| C895-3d 終端receiptとledger更新・collectが不整合 | 終了未確認の間は工程評価へ進まず `run_termination_reconciliation` で止める。終端receipt、ledger更新、collectの修正はstate ledger／collect protocol側に分ける。 | 定義で防ぐ（終了未確認時の待ち）。別Issue（ledger／collectの担当は未確認） |
| C895-3e 大規模PRを一つの全文審査に収められない | 分割評価でも全範囲と範囲をまたぐ点が評価で覆われるまで、工程11を合格にしない。 | 定義で防ぐ |
| C895-4 計画上あとで直すfindingを修正stall回数に含める | 計画上の残件は修正対象に選んだ指摘の修正回数と分ける。 | 定義で防ぐ |
| C895-5 外部中断だけのAttemptを完了修正や上限到達に含める | 外部中断は修正完了回数に数えず、AI再試行回数とは分ける。 | 定義で防ぐ |
| C895-6 cwd契約の衝突と、形の変わるfindingのstall誤検知 | findingを同じ指摘IDへ結び付けて数える規則は定義で扱う。cwd・context取得・検索toolの契約は定義外なので、接続側で扱う。 | 定義で防ぐ（指摘の数え方）。プログラムへの要求（cwd／tool契約） |
| C895-7 保存済み `affected_assets` の参照先が削除・改名され、必須検査が止まる | 必須CIがpendingの間は機械結果待ちとし、結果到着後に工程13を評価する。pending自体は不合格や差戻しとして数えない。保存後の参照先削除・改名に対する永続性検査は定義外である。 | 定義で防ぐ（pending結果の扱い）。別Issue（参照先の永続性、担当は未確認） |

### 9.3 オーナー決定と判断待ち

| 日付 | オーナー判断 |
|---|---|
| 2026-12-31 | 変更Issueは16工程を順に通し、「変更不要」も根拠を残す。工程を飛ばさず、工程ごとに別の記録を持つ。 |
| 2026-12-31 | 仕様・検証設計・構造化分析・アーキテクチャ・実現計画は工程ごとに別AIレビューを受ける。工程9も作業単位ごとに独立評価する。 |
| 2026-12-31 | 配備は当面AIが手動で行い、別AIが受入を確認する。merge承認は配備を行う承認を含む。自動化は後続で扱う。 |
| 2026-12-31 | 開始時点で取り込む成果物がないIssueは16工程の対象外。途中でなくなった場合は別AIが確認し、オーナーに「取り込みなしで終了」を尋ねる。 |
| 2026-12-31 | 中断時は工程記録を順に見て、合格記録がない最初の工程から再開する。統合後検証と配備受入の評価を混ぜない。 |
| 2027-01-01 | 配備失敗は前版へ戻して確認する。一時障害なら再配備、内容の不具合なら別Issueで直して元Issueは工程13から確認する。戻しを確かめられない場合は停止して知らせる。 |
| 2027-01-01 | merge後に中止するときは、影響を示して変更を残すか取り除くか本人に尋ねる。取り除く場合は別Issueで処置する。 |
| 2027-01-01 | 中断の再試行、実行時間切れ後の終了・外部影響確認と一度の再試行、機械結果待ち、停止要求が効かない場合の強制終了と未確認時の通知、自動修正上限後の本人判断と数え直しを決定。詳しい条件・数値は定義JSONに置く。 |

判断待ちは、方式の正式採否、50事例の最終分類と再生、テスト専用NuGetの可否、定義外項目の担当Issue、Python資産とのschema・保存境界、未確認実機項目を実施するかである。旧版にあった数値上限は案であって決定ではないため採用せず、第19版定義とオーナー記録を参照する。

## 10. 要件書との食い違い5点

食い違いの原本は **tmp/issue-895/arch-v095/architecture_v0.9.5.md**（P07、§8.1.2、§8.2、§8.5.1、§8.6、IV-10）である。5点の整理は **tmp/issue-895/HANDOFF-main.md** にある。要件書はこの作業では変更せず、後続で改訂する。

| # | 要件書の記載 | 今回のオーナー決定 | 食い違いと次の処置 |
|---:|---|---|---|
| 1 | P07と§8.1.2末尾で工程を適用外にできる | 対象Issueは全16工程を通す | 例外対象の意味を明確化し、要件書を後で直す |
| 2 | §8.1.2は独立レビューを4つのまとまりにする | 工程3〜7をそれぞれ別のAIが評価する | まとまり数の記載を工程単位に合わせる |
| 3 | §8.2・§8.5.1はmerge後の必要配備を自動で含める | 当面は手動配備。AIが配備し、別AIが受入確認する | 工程12・14・15の責務を分け、要件書を改訂する |
| 4 | §8.6は配備失敗後にrollbackし、是正を待つ | 一時障害と内容不具合で復帰先を分け、rollback未確認なら停止する | 原因別の戻り先と確認責任を追記する |
| 5 | IV-10は出力形式の不備を不適合として扱う | 出力形式の不備は実行停止と同じ自動再試行枠で扱う | 判定区分を定義JSONと照合し、要件書を後で更新する |

節番号は資料の版によって位置が変わる可能性がある。改訂時は原本本文で該当箇所を再確認し、設計書だけで矛盾を解消した扱いにしない。

### 要件書に残る穴 W-01〜W-11

次の11件は、上の5つの食い違いとは別に、旧版で挙げた候補文書の記載漏れである。今回の工程定義や決定で前提が変わった項目も、その変化と残件を併記する。候補文書自体はこの作業では変更しない。

| ID | 旧版で指摘した穴 | 今回変わった前提と残ること |
|---|---|---|
| W-01 | 移行中に参照版だけが変わったとき、どこまで結論を出し直すかが広く読める。 | 継続。版の変化と意味内容の変化を分ける説明は候補文書にない。 |
| W-02 | 影響範囲の結論をいつ独立レビューへ渡すかが工程段階に合わない。 | 工程3〜7を分けて評価する前提になった。結論の記録時点と受け渡し順は引き続き照合が必要。 |
| W-03 | 記録型の参照、全型の割当、正常に通る筋書きが不足。 | 定義第19版には工程記録とartifactの型・版情報がある。候補文書での全型割当と正常経路の説明まで揃ったかは未確認。 |
| W-04 | nodeを持たないharness Changeに適用する入力・差戻し規則が不足。 | 開始時点で取り込む成果物がないIssueは対象外という決定が加わった。nodeがないが成果物を持つ対象の扱いは未確認。 |
| W-05 | cross-cutting check対象に自身の計画・検証記録やdocsを含める条件が曖昧。 | 継続。対象差分の境界を定義と候補文書で照合していない。 |
| W-06 | 行ごとの結論をいつ、どのRun・主体が記録するかが不足。 | 定義の工程記録に行結論用の欄がある。すべての行の記録時点・担当・Run bindingが定まったかは未確認。 |
| W-07 | 見送った配備を再要求する場面・契機・経路が不足。 | 工程14の配備と工程15の受入を分け、配備は当面手動とした。保留・見送り後の再要求契機は未確認。 |
| W-08 | close条件に必要な配備受入が読み取れない。 | 工程15の受入と工程16の完了を別に置いた。要件書のclose条件がこの順序・証拠を明記したかは未確認。 |
| W-09 | 設計・検証を書くroleが基本原則の適用対象から抜けている。 | `roles` は工程ごとに列挙された。原則の適用対象一覧とそのroleの照合は未確認。 |
| W-10 | 起動入口のcomponent mappingが図表にない。 | 本稿の構成・責任表には役割と工程があるが、候補アーキテクチャ文書の図表が更新されたかは未確認。 |
| W-11 | オーナー決定と設計案を同じ確度で記載している。 | 本稿では決定と判断待ちを分けた。候補文書側の出典・確度表記は未修正。 |

