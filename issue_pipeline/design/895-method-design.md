# Issue #895 WU-B 方式比較と設計案

**状態：中間独立レビュー是正後の第6版。採否はOD-Bで判断する。** 方式の比較、責務境界、観測・受理・失敗時の契約を記した。50遷移の最終区分、正式採用、テスト専用NuGet依存、AC3でowner判断を求める全項目、全通過IDの経路traceは未決または未作成である。

## 1. 範囲と根拠

本書は issue_pipeline/change_plan/CP-895.md §1.1、§2 WU-B、§2.2、§3、§4、§5、§6、§9、§10 の入力に基づく方式比較である。判定条件の正本は issue_pipeline/verification_design/VD-895.md。設計文書候補のarchitecture_v0.9.5.md、architecture_v0.9.5_records.md、handoff-895.mdは候補であり、2026-12-28の判断記録が示すとおり設計正本として承認されていない。

遷移規範の参照先は `issue_pipeline/transition/change-lifecycle.json` v0.5.0 である。`replay-cases.json` と `review-cases.md` は説明と未実行の確認ケースであり、規範ではない。総当たり・再生を行う担当は定義と全caseのbindingを照合してから実行する。

既存の比較を作り直さず、次を引用して今回の新しい比較へ接続する。

| 既存比較 | 本版での使い方 |
|---|---|
| tmp/issue-895/pivot-assessment.md §1.1〜1.3 | 現行方式と決定論的オーケストレーターの差、GAPごとの改善見込み、ゲート統合候補を再利用する。改善見込みは当時の分析であり、実装結果として扱わない。 |
| 同 §2.4 | 主文脈からの直接dispatchを減らす4層の候補と、permission rule単独では迂回を閉じない制約を再利用する。 |
| 同 §3.1〜3.3 | 過去findingの分類、品質技術、独立レビュー縮小候補を再利用する。finding件数は同節の定義・限界を併記し、本作業で再集計した値とはしない。 |
| 同 §4.1〜4.2 | 言語とPython資産の比較は参考記録として残す。CPでC#/.NET 10が前提になったため、言語再選定の根拠にはしない。 |
| tmp/issue-895/arch-v095/handoff-895.md §5、architecture_v0.9.5_records.md R1.6・R1.7 | 2つの制約変更案と比較の由来を照合対象にする。候補文書の採用や記載だけを、現行Issueの規範変更とは扱わない。 |
| tmp/issue-895/poc-result.md、premise-docs-survey-20261228.md | PoCで確かめた範囲、文書調査で分かった範囲、未確認事項を分ける。 |

ここでは製品コード、恒常テスト、#893の起動方式、#694の項目6・8、汎用安全検査、roleごとの許可表の個々の行を設計しない。工程遷移と50遷移の初期案はissue_pipeline/transition/を参照し、規則や表を複製しない。

## 2. 構成案と責務

下図は比較対象Cの責務案であり、採用済みの構成図ではない。

~~~mermaid
flowchart LR
  Owner[オーナー] <--> Main[主文脈AI<br/>対話・判断の取り次ぎ]
  Main <--> Skill[Issue-pipeline Skill<br/>薄いCLI入口]
  Skill --> Orch[.NET 10 オーケストレーター<br/>決定論的工程制御]
  Orch --> Runner[実行先アダプター<br/>切り離して起動・当面 claude -p --agent]
  Runner --> Agent[工程エージェント<br/>限定された作業と構造化出力]
  Orch --> Assets[既存CLI資産<br/>gitgate / karte / envelope 等]
  Guard[Guardrail・起動信頼境界<br/>操作許可と実行環境の強制] -.判定を強制.-> Runner
  Owner -->|本人の承認・merge| Orch
~~~

| 主体 | 責務案 | 境界 |
|---|---|---|
| オーナー | 計画、方式、必要な指摘処置、統合等の判断。mergeは本人が行う | 機械の検査や主文脈の要約を本人の判断の代わりにしない |
| 主文脈AI | 会話、選択肢と理由付き推奨の提示、回答の記録先への案内、進捗報告 | 工程エージェントを直接dispatchせず、工程状態や成果受理を推論で決めない |
| Issue-pipeline Skill | CLIの引数、利用者対話、状態表示・再開要求の薄い入口 | 遷移規則、工程判定、証跡受理を重複実装しない |
| .NET 10 オーケストレーター | 遷移定義の読込み、工程の可否判定、切り離したRunの起動・実行管理、成果受理、Receipt、レビュー・是正の反復、停止・再開 | 次の会話は保存済み記録からRunの終了と外部影響を確認して始める。#893が決める起動信頼方式、Guardrailの操作許可、owner-only操作を代替しない |
| 工程エージェント | 割り当てられた著作・レビュー・是正を実施し、契約された出力を返す | 工程を進める権限、本人判断の確定、merge権限を持たない案。会話画面の終了にRunの寿命を結び付けない |
| Guardrail・関連Issue | 実行・ファイル・外部操作の許可、信頼起点、worktreeの安全、PR操作制約を強制 | 工程上の遷移順や完了条件を重複所有しない |

受理条件には、オーケストレーターが起動したRunの識別情報、exit状態、構造化出力の存在・schema適合、必要なhook痕跡を結び付ける案を置く。PoCではStructuredOutputが無いとexit 0 / successでもstructured_output欄が欠け、Agent/claudeのdenyだけではbash -c経由を拒めなかった。従って成功exitだけを受理根拠にせず、permission ruleだけで迂回防止が完成したとも書かない（poc-result.md §(3)(4)、pivot-assessment.md §2.4）。この検査は成果の由来を確かめる工程契約であり、OS sandboxや完全な強制境界の主張ではない。

## 3. 方式の比較

| 案 | 構成 | 利点 | 主な負担・欠点 | 本版での評価 |
|---|---|---|---|---|
| A 現行の分散制御を維持 | 主文脈がagentをdispatchし、issue_start hooks/gates、台帳、receipt、karte等が局所判定 | 既存資産をそのまま使い、新規ランタイムを作らない | 状態と正当性がmarker・台帳・hook副作用・receiptに分散し、再開や手戻りの規則が一元化されない。凍結as-isのRC1〜RC14とコメント事象に対する局所修正が続く | 比較基準。品質向上の主案としては推奨しない |
| B Skill/主文脈中心 | Skillを入口にするが、主文脈AIが工程順を決めてroleを呼ぶ | 実装量が小さく、対話・既存agentとの接続が近い | 同じ入力でもAI判断に依存する部分が残り、直接dispatch、完了判定、receiptの正本が分かれたままになる | 入口としては利用し、制御主体にはしない案を推奨 |
| C 決定論的オーケストレーター | 主文脈と工程agentの間に.NET 10の非対話制御器を置き、当面Claude CLIを実行先にする | 工程状態・遷移判断・Run由来・完了判定・再開の一元化を狙える。50遷移を同じ定義から検査できる | 新しい制御器と永続状態を設計・実装・移行する。CLI版差・hookの有無・長時間run・resume・中断を明示的に扱う必要がある | 初期推奨。WU-F再生・AC17実測の条件を付けてOD-Bに諮る |
| D Claude/Codex共通の汎用基盤を先に作る | 複数実行先を同時に抽象化し、provider-neutralな工程基盤を先行する | 実行先追加時の共通契約が早く得られる可能性 | Codex実機・信号・hook差が未確認で、抽象化の前提が固まっていない。共通化自体の保守・検証負担が先行する | 全面基盤の先行は推奨しない。実行先portの境界だけ設け、Codex対応は実測後に判断 |

比較Cの初期推奨理由は、現在の故障が工程状態・合法遷移・worktree/receipt受渡し・再開にまたがり、既存gate群を個別に直すだけでは正本が分散するためである（issue_pipeline/as-is-pfd-gap.md §§1、4、6、tmp/issue-895/pivot-assessment.md §1.1〜1.3）。ただし成立性は確定していない。PoCの4項目は条件付きまたは複数層の組合せで通過し、resume、上限の機械判別、切り離し停止、Codex、長時間run、--bareの実挙動は未確認である（poc-result.md「未実施と次の候補」）。

## 4. 工程ゲートと操作認可の分担

| 判定 | 所有する候補 | 代表例・境界 |
|---|---|---|
| 工程遷移 | オーケストレーターとissue_pipeline/transition/の単一規範定義 | dispatch可能な工程、受け取った成果の工程条件、停止・再開・差戻し、Receiptと実行の結び付き。工程判定をhook本文やSkillへ複製しない |
| 操作認可・信頼 | Guardrailおよび責務を持つ関連Issue | tool/command/fileの許可、profile pin、D5 cwd、project trust、read-only profile、merge禁止、危険操作、#893のPython起動信頼境界 |
| 境界での受理 | オーケストレーターが契約を照合し、Guardrailが強制結果を提供 | 成果のrun origin、版、cwd/worktree、schema、hook痕跡、終了状態を照合。権限許可だけで工程完了を推定せず、工程上の受理だけで操作を許可しない |

工程ゲートを置く候補箇所は、外部入力からRunを作る前、Run終了後の成果受理、工程完了と次工程への移動、外部操作結果を再確認する境界である。工程の唯一の規則と50遷移自体はissue_pipeline/transition/へ委ねる。

| 異常 | 初期の扱い案 | 残る条件 |
|---|---|---|
| 遷移判定が実行できない、未知状態、定義版不一致 | 次工程へ進めず、停止理由と現在の証跡を保持する | fail-closeは工程進行に対する方針候補。工程gate起動方式の実装詳細は#893へ委ねる |
| Guardrailが拒否、または認可判定が得られない | 操作しない。別経路で同じ操作を通す設計にしない | 汎用の拒否hook/CLIの全条件は本Issueで列挙しない |
| CLIがexit 0だが構造化出力・schema適合・run由来・必須hook証拠が無い | 完了扱いにしない。出力欠落と判定不能を記録する | schema・receiptの物理形式は後続設計・実装で確定 |
| 外部操作後に応答が失われ、実行結果が不明 | 実体を照合してから再送可否を判断し、未確認の再送をしない | GitHub操作の個別認可・再送条件は各関連Issue/後続設計に残る |
| 作業者・制御器が中断またはPCが停止 | Run/Executionの証拠を保持し、再開条件を判定する | AC17の実測結果、使用版、同一作業面でのresume可能性を反映するまで成功経路と断定しない |

### 壊れた工程gateの代替

移行中は、Issue本文Scope 1・7、issue_pipeline/README.md「関連 Issue の決定と安全・信頼境界」、CP-895 §1.1に従い、壊れた工程をgeneral-purposeが元roleの契約で代行できる状態を残す。代行も著作・独立レビュー・是正の文脈分離、owner承認、merge禁止を保持する。新しい工程経路の段階導入で、いつ代行を終えるか、どの経路を通して戻すか、問題時にどう戻すかはWU-Cの実装単位へ引き渡す。

### Runの由来・成果受理・停止と再開の境界契約

工程の順序・状態別条件はtransition/だけが定義する。本節は、その規範へ渡す入力と、方式側が成果を受理するための契約を定める。
参照する唯一の遷移規範は `issue_pipeline/transition/change-lifecycle.json` v0.5.0（`draft-ai-proposal-r3`）である。`replay-cases.json` と `review-cases.md` は説明と未実行の確認ケースであり、規範ではない。定義本文には同じPR内の改訂でずれるhashを置かず、正本のファイル位置と版で参照する。

#### 規則選択値の束縛（G-FACT-BINDING）

`global_guards[*].checks[*].applies_when` / `pass_when`、`transition_rules[*].from` / `when`、`policy_control_contract` の共通要件・acceptance rule が読む全 selector path、および遷移結果に使う動的position target pathは、規範定義の `input_contract.selector_binding_contract.path_catalog` に列挙する。`state`・`position`・`event`、待ち・認可・計画・Run・評価・policy・外部結果の分類値を個別の呼出側フラグで判定しない。各値は、そのpathに指定された正本記録のref・digest・record path・event sequenceを持つbinding entryと一組で渡す。

| 境界 | 担い手と責務 |
|---|---|
| 定義が確かめること | G-FACT-BINDING が、候補guard/ruleのselectorと動的position targetに必要なpathのbindingが一件ずつ存在すること、source kindがcatalogと一致すること、record ref/digest/path/sequenceが欠けないこと、bindingのprojected valueと入力値が一致することを確認する。欠落・重複・不一致・照合不能は `BLOCKED/SELECTOR_INPUT_UNVERIFIABLE`。個別guardは値の由来を再解釈せず、その照合後の値を読む。 |
| 値を集める側が保証すること | 決定論的adapterが永続化状態、認可の原本、承認済み計画、Run receipt、評価結果、policy snapshot、policy-control要求と消費記録、外部操作結果から値を収集する。値をAIの説明・分類・要求パラメーターから作らず、元記録の正当性・digest・鮮度・対象束縛を確認してからbinding entryを作る。 |

`facts.wait.kind` は永続化した WAITING entry、`facts.authorization.kind` は認可原本、`facts.plan.*` は承認済み計画、`facts.control.*` は認証済みpolicy-control要求・有効snapshot・消費記録、`policy_values.*` は選択済みprofileと受理済みpolicy snapshot、`facts.run.*` / `facts.stop.*` / `facts.repair.*` は永続Run・停止・修復記録へ結ぶ。ほかの source family は path catalog の `source_kind` を使う。定義は外部正本を直接読み込めないため、adapterが正本から値を集めた事実そのものはG-FACT-BINDINGの責務にしない。

動的positionは承認済み計画の全位置を順序付き `facts.plan.approved_positions` として束縛し、`facts.plan.next_position`、`facts.evaluation.cause_position`、`facts.integration.return_position`、`facts.owner_decision.return_position` の各target objectを `{phase, work_unit_id, segment}` の完全一致で照合する。collectorはtargetの元記録と同じplan ID・revisionに束縛し、欠落・重複・未所属・計画の同一性を確かめられないtargetを通さない。局所的な前後関係やsegment制約は、このmembershipとは別に遷移定義が検査する。

次のeventを評価するとき、永続state・position・stop latch・counterは前decisionから一度だけ引き継ぐ。それ以外のfactsとpolicy inputは、adapterが各eventで正本から再観測してbindingし直す。値が変わらなければ同じ値を渡せるが、前回のsnapshot自体は状態として再利用しない。

`G-RUN` は新Runの信頼性・隔離・executor contract・Run IDの境界を確かめる。受取不能な出力は成果として受理せず、終端・品質証拠が不足または矛盾する場合も `TR-RUN-OUTPUT-UNRECEIVABLE-*` が `RECOVERY` へ送る。`WAITING/automatic_resume` は `G-RUN` の起動前提と新Run IDの照合後、`TR-WAIT-AUTO-RESUME*` が原因、終端、外部影響、品質、回数を判定する。原因を機械で確かめた停止は、owner確認を挟まずこの条件が満たされれば自動再開できる。不確かな証拠は通知付き `BLOCKED` またはUNKNOWNで止める。

#### 停止成果物の限定修復経路（AC15(2)）

通常の起動は `facts.input.source_bindings_complete=false` で拒否する。失敗原因が修復対象の stop artifact に結び付いた場合だけ、owner認可・修復対象ref/digest・修復対象とoperationの一致・専用receiptがそろえば、同じartifactを直す `repair_stop_artifact` operation のRunをBLOCKEDから開始できる。G-RUNのtrusted/isolation・executor contract、G-AUTH、role、source provenanceは残し、例外は問題のartifactそのものに対する起動前binding条件だけとする。

修復Runの終了はその場で通常工程へ進めずBLOCKEDに戻し、修復後のsource bindingを再照合する。修復完了とowner認可の照合が通った後に限り通常のREADY startへ進む。他のwork unit・operation・次工程の起動を許さない。この限定修復経路は、ownerの明示的なstop requestで立ったstop latchを解除しない。

#### 実行の由来と実行先契約（R-33/R-34）

- **受け取る観測値**
  - 要求ID、Run/attempt ID、Issue、phase、WU、target、role。
  - `facts.run.executor_binding` のexecutor ID・版・mode・contract record ID/digestと、同じ束縛を持つ検証済み版別契約記録。
  - 契約記録の許可操作、hook、出力形、終端信号の証拠。cwd、worktree、branch。
  - 入力snapshot、digest、鮮度、起動結果。
- **受理する条件**
  - オーケストレーターが起動したRunと返された結果が一致する。
  - target、role、worktree、入力digestが起動時の束縛と一致する。
  - executor、版、mode、契約記録ID/digestが照合され、起動前に記録済み版の許可操作と必要なhook・出力形・終端信号を確認できる。
- **受理しないとき**
  - 由来、束縛、鮮度、呼出し契約が証明できなければ成果を受理しない。
  - 外部影響が不明なら、影響を照合するまで同じ操作を再送しない。
  - 強制する起動信頼境界は#893、actor/target/OID bindingは#826等へ渡す。

この契約の規範入力とguard適用条件はtransition/にだけ定義する。本節は方式側がR-33の契約記録をどの値として渡すかを示し、guard条件を再定義しない。

#### 終了と停止確認（R-18/R-29）

- **受け取る観測値**
  - stop requestの発生源と対象scope（Run、Change、全体）。
  - 終端record、exit code、process tree、子processの状態。
  - 最後の外部操作IDと結果、停止要求からの経過時間。
- **受理する条件**
  - 有効なowner stop requestを受けた時点で、`facts.stop.latched=true` を永続状態に残す。RUNNINGなら終了確認までRUNNINGを保ち、stop signalを出す。実行が無い状態では同じ決定でPAUSEDにする。
  - PAUSEDへ移る条件は当該Runの終了確認。外部影響の未照合は再送・再開のguardで扱い、停止要求自体を消さない。
  - 停止要求、実プロセスの終了、外部影響の照合結果を別々に記録し、停止対象scope/targetとRunの結び付きを保つ。
  - stop latchは、PAUSEDからのowner認可済み `resume_requested` だけで解除する。
- **受理しないとき**
  - stop requestだけ、exit codeだけ、出力fileの存在だけでは終了確定としない。
  - 終端recordの欠落・矛盾、子process残留、scope/targetの照合不能はstop latchを維持し、RECOVERYまたはBLOCKEDに留める。
  - RUNNING/RECOVERYで終了未確認のまま届く `run_finished`、評価、automatic resume、quota recovery、conversation start、別のowner decisionは通常規則へ渡さず、stop latchを維持する。新Run・次工程へ進めない。

停止状態の一覧は transition 定義の `stop_latch_contract` と対応する `TR-STOP-*` 規則を正とする。READY・EVALUATING・WAITING・BLOCKED・PAUSEDではRunが無いため即時PAUSED、RUNNINGでは停止要求を保留して終了確認後にPAUSED、RECOVERYでは終了未確認中はRECOVERYのまま停止を保留する。

#### 出力とschema（R-17）

- **受け取る観測値**
  - Run ID、終了確認record、出力を受け取れたか。
  - schema検証結果、output digest、必要hookの観測。
  - 入力snapshotとの束縛とrepair counter。
- **受理する条件**
  - 成功として受理するのは、終了、出力、schema、binding、必要evidenceがすべて一致した場合だけ。
  - 終了を確認して受け取った出力の形・契約が不適合なら、R-17に従ってEVALUATINGの不適合として扱う。
  - 終了確認後に出力objectを受け取れない場合は、別の自動再試行候補として判定する。
- **受理しないとき**
  - 終了または出力受領が不明・欠落なら、成功にもshape不適合にも分類しない。
  - 終了不明ならRECOVERYへ送り、再試行しない。
  - 自動再試行は原因が識別され、外部影響がないと確認され、有限上限内の場合だけ行う。回数に加算してownerへ報告する。

#### quota・自動再開（G-B1）

- **受け取る観測値**
  - executor、版、mode、terminal event、status/type/reset、usage snapshot、hook。
  - 停止原因、Run終了確認、外部影響の照合結果、retry count。
  - 再開時のmodel tierとreasoning budget。
- **受理する条件**
  - 停止原因を同じRunの終端へ結び付け、機械的に確認できる。
  - Runの終了を確認し、外部影響なしまたは照合済みを確認する。
  - 自動再開上限内で、model tierとreasoning budgetを下げない。
  - 新profileの自動再開対象である原因に限り、定期起動は設けない。
- **受理しないとき**
  - 原因不明、通常のrate-limit retryと利用上限の混同、外部影響不明はUNKNOWNとして自動再開しない。
  - 上限到達時はownerへ通知してBLOCKEDで待つ。

#### 無人の指摘処置（R-13/R-23）

- **受け取る観測値**
  - finding ID、severity、承認範囲内外、plan変更の要否、認可参照。
  - 是正Runの終了、必須機械再検査の完了、completed attempt count、same-cause streak。
  - 処置結果とowner通知record。
- **受理する条件**
  - 対象はminor以下、承認範囲内、plan変更なし、有効な認可ありに限る。
  - 各処置と再検査をownerへ毎回報告する。
  - 一回のcompleted attemptは、認可済み是正Runの終了と同じattemptに束縛した必須機械再検査の完了の組とする。
  - 同じfinding/checkが解消しない場合だけsame-cause streakを増やす。解決時はstreakを戻す。
- **受理しないとき**
  - major以上、範囲外、plan変更、認可不一致は自動処置せずowner判断へ渡す。
  - no-attempt中断、base更新、owner指示、未完了の検査は完了attemptに数えない。
  - counter不明または上限到達時はownerへ通知してBLOCKEDにする。

#### Receipt、handoff、評価証拠の再開利用（R-20/R-24）

- **受け取る観測値**
  - Run/attempt ID、phase/target、executor/version、input digest、worktree/branch。
  - stop/effect結果、handoff commit OID、次Runのstarting commit OID、approved target OID、range proof、新Run identity。
  - output digest、評価・test・review結果IDとdigest、必須review slice、immutable target digest、terminal evidence。
- **受理する条件**
  - receiptを永続化し、後から再読できる。
  - `starting_commit_oid == handoff_commit_oid`、approved targetとの完全一致、承認範囲内、新Run identityの全てを確認する。
  - 評価結果を再利用する場合、同じimmutable target digestで、必要な全sliceと終端証拠がそろっている。
  - 受理済み成果と未確定の外部副作用を区別する。
- **受理しないとき**
  - OID不一致、範囲外、Run identity不明なら、別commitからの再開・受理を拒否する。
  - 結果ID/digest、target digest、terminal evidenceの欠落・不一致は評価結果を無効にし、同じtargetで証拠を取り直す。
  - 対象の同一性か終了が不明ならblockする。保存形式と原子性は後続設計へ渡す。

#### 未知Runと新規writeの分離（R-27）

- **受け取る観測値**
  - `unknown_run_exists`、未知Run ID、由来と終端証跡。
  - `unknown_run_work_area_disjoint`、`unknown_run_branch_disjoint`、`unknown_run_operation_disjoint`。
  - executor終端記録、worktree実体照合、外部operationのread-back。
- **受理する条件**
  - 未知Runが無いと確認する。
  - 未知Runがある場合、各Runについてwork area、branch、external operationの3つ全てが別と証跡付きで確認できる。
- **受理しないとき**
  - 存在や分離の値がunknown/null、いずれかがfalse、証拠欠落・矛盾なら新しいwriteを拒否してrecoveryへ送る。
  - 証拠の生成とread-backは#893/worktree adapter等が担う。遷移条件はtransition定義が所有する。

#### active Change容量（R-15/R-21）

- **受け取る観測値**
  - start要求、Issue/Change ID、unfinished Change count。
  - wait-resolverのidentity、対象、依存、待機対象、解消証跡。
  - fault repair Changeの認可参照。
- **受理する条件**
  - active unfinished Changeは1件までとする。
  - 上限時の例外は、承認済み計画上のwait-resolverが現在blockingしている正確なtargetを解くと確認できる場合に限る。
  - 故障認可はR-31と同じapproval referenceへ結ぶ。
- **受理しないとき**
  - count、resolver、対象、依存がunknown/不一致、循環、取消・後送りで待ちが成立不能なら、新しいstartを受理しない。
  - 故障を理由に別の容量例外を作らない。値1とwait-resolver例外はowner既決であり、OD-Bで聞き直さない。

#### 承認と故障時の代行、復旧後の照合（R-31）

- **受け取る観測値**
  - owner決定の参照、故障ID、対象、許可操作、代替手段、終了条件、approval reference。
  - 既存FBK-20261208代行Runの結果、後続Run receipt、関連修復Change ID、消費回数。
  - 照合結果、照合主体のrole/Run ID、比較元の参照/digest。
- **受理する条件**
  - 既存代行Runの結果は、同じapproval reference、故障、対象、代替、終了条件とともに後続Run receiptへ残す。
  - gate回復後のread-only照合担当は、実行者と権限を分けて元記録、receipt、Run結果を照合する。
  - 全一致なら照合digest/role/Run IDを同じapproval referenceへ束ね、既存receiptに追記して記録する。
  - transition inputでは`facts.authorization.status=valid`と一致した故障IDを渡す。
  - target、alternative、end conditionが一致し、consumption countが0、end condition未達であることをそれぞれ渡す。
  - gateが一致結果を受け入れた後だけ、オーケストレーターは次の自動writeを許す。
- **受理しないとき**
  - 欠落、不一致、範囲外、既消費、照合不能はunknown/invalidのまま渡し、追加writeを拒否する。
  - 照合結果をtransition inputで表せない場合は、実装前に型付きinput/guardを定義へ追加する。ローカル判定で迂回しない。
  - 照合担当自身は承認、dispatch、writeを行わない。
  - owner identityを機械で証明できるとは主張しない。

#### 外部操作、merge、配備受入（R-26/R-32）

- **受け取る観測値**
  - operation ID、対象と前後OID、応答、read-back。
  - ownerによるmerge、統合後検証、deployment要求と受入結果。
- **受理する条件**
  - 外部操作結果を同じ要求へ結び付けてread-backする。
  - owner merge後に統合後検証を行い、必要な配備が指定された場合は受入まで確認する。
  - 統合後の不適合は別の是正Changeへ渡す。
- **受理しないとき**
  - 応答が消えた場合は成功と推定せず、外部実体を照合する。
  - AI/オーケストレーターはmergeしない。
  - 未決の是正Change受入条件や複数欠陥の束ね方がある場合は先へ進めない。

#### policyの部分停止、再有効化、全面rollback（R-29）

- **受け取る観測値**
  - control request/operation ID、認可済みentrypointとscope。
  - 現在/要求/実測active-policy snapshot digest、boundary IDとread-back。
  - in-flight Change/Run/operation、stop/effect receipt、再開対象と元の承認reference。
  - rollback先profile/value snapshot、旧手順ID/version、deployment target/result、受入判定。
- **受理する条件**
  - 部分停止と再有効化は同じ認可済みentrypointを通す。
  - 指定boundaryでactive-policy snapshotを読み戻して効果を確認する。
  - 再開では元の承認referenceとscopeが一致し、in-flightの終了と副作用が分類済みである。
  - rollback先の旧手順と値を実在snapshotで特定し、対象と効果をread-backする。
  - 初回deployには直前の正常版がないため、受入失敗を確認した場合は旧手順へ全体rollbackする。
- **受理しないとき**
  - 効果、scope、in-flight状態、承認、旧手順/値がunknown/欠落なら、新規writeや推測rollbackをしない。
  - receiptを保持してrecoveryへ送る。control-plane、rollback保存・read-back・idempotencyは後続設計へ渡す。

受理結果の`next_policy_profile_id`と`next_policy_snapshot`は組として後続の通常評価へ引き渡す。通常評価はそのsnapshotを本番policy入力として読み、テスト専用の`policy_overrides`とは別に扱う。境界確認や具体的な値解決はchange-lifecycle.jsonの規範に従う。

2026-12-24のowner decisionは次のように引き継ぐ。停止原因を機械で確かめられ、Run終了と外部影響なし/照合済みがそろう場合は自動再開の候補とする。再開回数には有限の上限を置き、model tierとreasoning budgetを下げず、定期起動は設けない。基盤故障時は故障1件につき一度の認可とし、故障・対象・代替手段・終了条件に束縛する。新工程へ移るまで既存のFBK-20261208代行は維持する。これらは既決事項で、数値だけをOD-Bへ渡す。記録先は `tmp/issue-895/owner-decision-refs.md` と `tmp/issue-895/owner-decisions-20261228.md` である。本人性の機械的な証明は未提供である。

## 5. 既存Python資産と移行の候補

CPで新設オーケストレーターはC#/.NET 10と固定されている。ここでは言語の再選定を行わず、資産ごとに再利用、入口の付け替え、置換えを分ける。

| 資産 | 役割の候補 | 初期方針案 | 確認・制約 |
|---|---|---|---|
| issue_start | dispatch、継続検査、receipt、hook連携 | 工程の合法性と実行管理は新制御器へ移す候補。安全・起動信頼の層は所有Issueの条件に従って残す | 個々のhookを一括削除しない。置換え済みの判定と外部副作用の有無を後続で照合 |
| gitgate / worktree_ledger | branch/worktree作成、引継ぎ、回収・解放、台帳 | CLI境界で段階再利用する候補 | 使用中worktreeを奪わず、collect/releaseを迂回しない。自動削除を制御器へ移す場合も個別に再評価 |
| karte | review finding、処置、再検証 | findingの原本・意味を維持し、構造化入力へ接続する候補 | workflow状態とfinding台帳を二重の正本にしない。是正当事者によるingest禁止を保持 |
| issue_envelope | artifact型、DAG、AC、digest、handoff | 既存schema/検査を当面利用し、C#との境界契約を評価する候補 | .NET側で同じルールを別実装する場合、互換テストと正本を決める |
| adr | 設計判断と参照検査 | 維持。設計理由の記録専用 | 工程・承認・計画変更をADRへ移さない（adr/README.md「記録境界」、CP-895 §10） |
| maintainability_lint / defect_metrics / harness_trace | 品質検査・指標・参照索引 | C#対象の検査能力、データ境界を評価して拡張または新規構成を後続で選ぶ | Pythonだけを検査して緑になる状態を合格にしない。既存指標の定義と#368の計測不足を保つ |

初期候補は「既存PythonのCLIを境界として残し、工程制御の中核だけをC#へ置く」選択的移行である。全資産をC#へ一括移植すると、確立済みのschema/ledger/worktree機能を再実装する費用と同時移行リスクが増える。全てをPython subprocessのまま残す案は既存資産を活かせる一方、工程制御の型・静的検査の利点が新しい層に届かない。どのCLIを残すか、置換えるかは対応表と実装設計で確定し、WU-Bでは実装単位を先取りしない。

### 段階移行の選択肢

| 案 | 移行順 | 利点 | 負担/危険 |
|---|---|---|---|
| M1 一括切替 | transition定義、制御器、runner、receipt、全資産の入口を一度に置換 | 併存期間が短く、最終形が単純 | 新旧差の切り分けが難しく、失敗時に全工程を元へ戻す必要がある |
| M2 縦切りで段階導入 | ①transition定義とoffline verifierを固定。②.NET制御器・runner・Run/Receiptを用意し、worktree引継ぎ/回収と停止・再開を含む最小の代表経路を旧経路と並行確認。③条件を満たした工程入口から順に移し、役割出力と既存CLIの契約を照合。④実装後検証・運用確認の後に重複する工程gateを個別に外す。⑤Codex adapterはAC17の観測と利用要件がそろってから判断 | 変更原因を限定でき、代行経路を切替条件まで残せる。最もリスクを分割しやすい | 併存中の二重運用、旧新間の受渡しと戻し手順を維持する費用 |
| M3 runnerだけ先に置換 | Claude/Codex起動をCLI化し、遷移と完了判断は主文脈・現行gateに残す | 起動PoCを早く製品化できる | 制御の正本が移らず、案Aの根本問題に直接効かない |

初期推奨はM2。順序は、故障した工程を修復・再開できる縦切りを優先し、単に正常系の起動だけを置換えて代行を早く終了しない案である。各段階の具体的なIssue、AC、検証単位、切替判定、代行へ戻る条件はOD-B・WU-F結果後にWU-Cが確定する。M2は候補であり、ここで切替承認を与えない。

R-29の後続controller/deployment/rollback設計は、制御入口の認可境界、boundary read-back、in-flight Changeの処置とreceipt保持、旧rollback手順・旧値の参照可能なsnapshot、外部effect確認、再送の冪等性を担当する。設計凍結の条件は、failure classごとのfallback条件と対象値の出所が明示され、unknown時にwriteを止める観測契約をtransition規範へ一意に接続できること。初回deploymentで受入失敗した場合に旧手順へ全体rollbackする要件を含め、本番前にrollback経路を実証できるcontroller/deployment設計へ引き渡す。部分停止/再開やrollbackの遷移順は本書へ複製しない。

R-31の後続control-plane設計は、実行roleと分離されたread-only authorization reconciler/audit path、既存receiptへの追記形式・digest・照合主体の記録、transition inputへの型付き受け渡しを定める。凍結条件は、照合器にwrite/承認発行権限がないこと、元記録/receipt/Run結果の一致・不一致・欠落を再現できること、transition gateの受理結果だけが次の自動writeを許すことを独立検査で確認すること。owner本人性の機械証明や新しい承認/台帳は追加しない。

## 6. 品質保証の候補

既存の品質比較はpivot-assessment.md §3.1〜3.3を使う。同節はtmp/_karte/issue-*.md 33件（#309〜#685）から372 finding、うちharm=real 307件を数えたとし、欠陥類型はsummaryとharm_detailのキーワードで最初に当たる類型へ1件ずつ配した一次分類（精度が低い）と明記する。D/B/C/G/Eの合計116件を機械化候補とする見込みは過去分析の推定で、現在の母集団や今回の効果実測ではない。#368の主指標0.06は当時の53 PR・派生3件の記録であり、dispatch/時間/token overheadは計測未実装とされる。これらを再測定したとは主張しない。

| 技術 | 狙う対象 | 比較案と費用 | 初期推奨・限界 |
|---|---|---|---|
| C# nullable、コンパイラ警告、静的analyzer、工程状態の型 | 欠落値、戻り値、許可状態、依存境界の誤り | 新設中核へ初めから入れる費用は低〜中。抑止やbaselineの管理が別途要る | 採用候補。型だけで本人判断・意味上の妥当性は証明できない |
| 契約/schema検査 | role出力、receipt、handoff、遷移定義と説明用生成物 | 共通schemaを一つ保つなら中。二言語に検査を重複させると保守費が増える | 採用候補。exit 0だけでは受理しない |
| model-based / 有限状態全数検査 | 正規定義の全条件、禁止遷移、不変条件 | 遷移空間の有限化と検査入力の維持が必要 | AC14〜16/AC9の主候補。検査はissue_pipeline/transitionの同じ定義を読む |
| fault injection | timeout、CLI異常終了、壊れたJSON、外部停止、worktree消失、再開 | runnerを差し替える試験境界が要る。試験範囲の整備は中 | 採用候補。実機観測を代用しない |
| property-based testing | パス、引数、schema周辺、境界値 | 自前生成器は低依存だが保守が要る。第三者packageはdev依存の判断が必要 | 解析・境界値に絞る候補。NuGet採否はOD-B |
| mutation testing | 遷移条件や拒否条件の検出力 | 全体に適用すると遅く費用も高い | 中核ルールへ限定し、導入時期を後続Issueで判断 |
| 独立AIレビュー | 意味、脅威境界、未知の相互作用、設計と要求の整合 | 人の確認回数・反復コストは残る | 省略しない。観点の重複削減や統合は比較候補に留め、採用しない |

機械検査へ移した観点をAIレビューでも同じ機械チェックとして反復する必要は減らせるが、独立レビュー自体の省略や複数工程の統合は現行Scopeの制約を緩める可能性がある。比較の記載だけに留め、代替証拠と品質影響の判断はOD-B/後続のowner判断へ送る。レビュー著作者と是正著作者の分離、owner承認、PR mergeの手動実施はこの案でも維持する。

AC9の代表経路候補はtmp/issue-895/arch-v095/handoff-895.mdにあるWF-01〜WF-31を母集合として使い、全50遷移のうちownerが「通す」としたものを回帰、禁止としたものを負例へ一件ずつ割り当てる。設計制約8項目の負例も同じ品質計画へ含める。対象外とownerが認めた遷移は理由・根拠参照を残して製品テストを置かず、認められない場合は区分確定までAC9未達とする。個別のテスト単位、実装順、最終テスト割当はWU-C/WU-Dで確定する。

### 6.1 原則確認とripple conclusionの証拠契約（R-30/R-34）

各必須原則・波及確認について、確認する役割は固定snapshot/version、対象集合、検索語または照合方法、結果（該当一覧または0件）、判断理由、作成者のrole/Run IDを一つの結論recordへ渡す。独立reviewerは受領した記録の版・対象集合・抜けの有無を照合し、著作者の自己申告だけでcompleteにしない。対象文書・node・関連Issueが無い場合も、対象集合と0件の根拠を記録する。どのstageでどのroleが各欄を埋めるか、移行時のrun bindingと保存形式はWU-Cと後続設計で確定し、欠落した確認を空欄で通さない。transition側はこの記録の完全性を観測入力として扱い、本書に状態遷移を複製しない。

## 7. 既知不具合の母集合とコメント追記

基準母集合はissue_pipeline/README.md「固定した母集合」およびissue_pipeline/as-is-pfd-gap.md §§3、4、6である。N1〜N9、B-1〜B-3、F/Fa/R/Sの50遷移、RC1〜RC14、G1〜G22、D/Lを引き継ぎ、内容を再記述しない。次の7コメントは同じ母集合へ加える。コメントスナップショットにGitHub URLは含まれないため、確認していないURLは補わず、ローカル出典と日時を記す。

| ID | 判明日・出典 | 事象・設計で受け持つ期待 |
|---|---|---|
| C895-1 | 2026-12-19。tmp/issue-895/issue-895-comments-20261219-23.md 2026-12-19T03:43:27Z | 起動口自身が作ったpycを自分の検査で拒否し、roleの回復コマンドもgateで拒否される。起動口が自身を妨げず、停止後に承認された回復経路へ戻れること。工程進行の事象。 |
| C895-2 | 2026-12-20。上記 2026-12-20T00:57:12Z | 修復対象のstop artifactが修復起動前検査に含まれ、同じexecutorで自分をreadyへ戻せない。対象修復の入口が対象状態だけを理由に閉じないこと。工程進行の事象。 |
| C895-3 | 2026-12-22。上記 2026-12-22T13:18:14Z | 1つのコメント内の5件：issue-fixerの契約コマンドに未対応の--roundがある、代行2a後の2bが台帳要求で再dispatch拒否、issue-implementerの入力束縛が文書にない、issue-fixer後のworktreeがrunningのままで回収できない、大規模PRを一つの全文審査に収められない。手順/入力契約、継続、回収出口、審査分割を別々の期待として再生する。 |
| C895-4 | 2026-12-22。上記 2026-12-22T14:37:38Z | 計画どおり残るfindingと並行是正中のfindingがstallとして数えられ、進行中の是正を誤停止する。反復評価が計画上の残存と並行作業を空回りと誤認しないこと。 |
| C895-5 | 2026-12-22。上記 2026-12-22T15:02:22Z | 外部停止で中断したAttemptを再開しただけで同種Attempt飽和に達する。外部停止からの再開を同一の失敗反復として数えない条件を持つこと。 |
| C895-6 | 2026-12-22。上記 2026-12-22T23:22:54Z | ctx_*にcwdを自動補完した入力がroleの権限判定と衝突し、利用可能とされた索引操作が拒否された。同コメントはF-607-123のstall誤検知も報告する。契約入力の由来と、同じ事象を形を変えて直している最中の検知を分ける。 |
| C895-7 | 2026-12-23。上記 2026-12-23T23:05:39Z | feedback_ledger記録のaffected_assets先を後から削除/改名すると、main上の記録を訂正できず検査が恒久失敗する。記録時の実在確認と、後日の参照先変更を両立する契約を再生する。 |

CP-895 §1.3の分類を保つ。C895-1、2、3b、3d、3e、4、5は工程進行に関わる。C895-3a/3c、C895-6、C895-7は道具・入力・台帳契約であり、遷移規則に埋め込まず、同じ再生表で受持ち契約と期待結果を記録する。再生入力・実結果はWU-Fの成果であり、本書は再生済みと主張しない。

### CMT-07の台帳参照寿命

`affected_assets` の参照先は台帳entryを作成・更新する時点で存在確認する。entryがmainへ記録された後の参照先削除・改名だけで履歴全体の検査を恒久失敗にせず、過去entryを壊さない訂正・移行経路を用意する。具体的な検査方式は未決であり、書込時だけの存在確認とGit履歴にある参照先を許容する案をownerへ諮る。CMT-07のpersistence replayはこの結果契約を照合する。

## 8. 意図的設計・安全境界との関係

### 8.1 Issue本文 §3 の項目

| 既存項目 | 本設計案との関係 |
|---|---|
| FBK-20261017 工程別worktree・前進時の同一branch継承 | 維持。runnerとExecutionの紐付けは同じworktree/branchを使う前提で設計する。 |
| #829 上限出力を伴うSTOPだけ同一roleをowner再判断なしで再dispatch | 新工程では機械が原因を確認できた停止まで拡大するowner決定を適用する。終了・外部影響なしの確認、有限回数、model/reasoning設定維持を条件とする。 |
| #859 AC9 台帳最小化、生存判定にlockを使わない | 維持。状態ファイルを増やす場合も、冗長台帳やlock/PIDを既定にしない。 |
| #354 / #559 (i) 残留中のreviewerが古い作業面を掴まない | 維持。reviewerの作業対象を束縛し、残留中の古い作業面を対象にさせない。 |
| #354 / #559 (ii) branch不明のdispatchで残留を確認する | 維持。unmanaged/general-purpose等で対象branchを特定できない時は、無関係と証明できない残留を無視しない。全dispatchの一律拒否には戻さない。 |
| #662 AC3 released・回収済み前の継承拒否 | 維持。回収・releaseの既存順序を迂回しない。 |
| #858 Issue木変更はAC2の変更前後記録と実反映を通す | 維持。本書で子Issue木を変更しない。 |
| #426 adopt-branchのlocal ref tip不一致拒否 | defense-in-depthとして維持する前提。ただし一次根拠の照合は未了で、READMEも未確認と記す。根拠を照合済みとはしない。 |
| #517 write/read-only roleからTask/Agentを出さない | 維持。工程制御移管でroleの権限を広げない。 |
| 承認外source差分・未追跡sourceの拒否 | 維持。緩和案は採らない。 |
| 是正当事者のkarte ingest禁止 | 維持。レビュー原本の作成・評価・是正を別文脈にする。 |
| FBK-20261110 1 PRでACを満たし、大きいIssueは着手時に分割 | 維持。新方式導入のために既存のAC/PR境界を変更しない。 |
| FBK-20261208 壊れたgateの代行 | 移行中は現行代行を維持する。恒久の新工程は故障1件につき一度のowner認可とする。 |
| FBK-20261208-issue-pipelineは全面再設計してから直す | 維持。個別Issueを再設計完了前に先行修正する方針へ戻さない。 |
| FBK-20261209-関連issueは再設計に沿うよう改訂統合する | 維持。関連Issueの改訂・統廃合案はAC10と後続のowner承認に従う。 |

本版では既存の意図的設計を覆す提案は0件である。G-B1は既存#829の運用を移行中に置換せず、新工程に適用する範囲を決めたowner判断であり、G-B2も移行中のFBK-20261208代行を保ったまま恒久工程の認可条件を定めたowner判断である。いずれも既存根拠を否定する提案としては扱わない。

### 8.2 Scope「設計の制約」全項目

| 制約 | 維持する条件 | この案での置き場所 |
|---|---|---|
| profile pin（D1） | 固定profileと実行条件の束縛を解除しない | runner起動前の認可境界。詳細はGuardrail側 |
| D5 cwd一致 | 要求/Runのcwdと対象worktreeの不一致を通さない | Runner adapterとartifact/run受理の束縛 |
| project trust | untrusted worktreeのproject allow設定を有効な許可根拠にしない | 実行前のGuardrail、CLI明示設定の評価 |
| read-only profile | 読み取りroleに書込み権限を付与しない | Guardrail/tool profile。許可表の各行は本Issueで決めない |
| merge禁止 | AI/オーケストレーターがmergeを実行しない | 外部操作権限境界。owner本人が手動実行 |
| 独立レビューとowner承認の省略禁止 | 機械化を理由にレビューまたは承認を無くさない | workflow contract / review handoff |
| 使用中worktreeの奪取禁止 | live worktreeを新runが取得・削除しない | gitgate/worktree adapterの契約 |
| collect/release迂回禁止 | 回収・解放の既存規則を飛ばさない | gitgate境界。候補移行中も適用 |

### 8.3 関連Issueで所有する安全・信頼境界

工程の順序、受け渡し、完了責務は#895が扱い、権限・改ざん防止の強制は対応するIssueが所有するというOD-Aを維持する。既知の分担は次のとおり。

| 項目 | 本設計案との関係 | 根拠・確認の限界 |
|---|---|---|
| #893 hook/CLI起動のPython信頼境界 | #893が起動方式を決め、本設計はその方式を前提にする。工程gateが判定に届かない場合の進行方針は#895で扱う | Issue本文Scope 3、issue_pipeline/README.md「関連Issueの決定と安全・信頼境界」。起動方式自体は未選定 |
| #694 項目4・5・7、項目10の起動方法 | #893の実装/起動責務へ渡す | Issue本文Scope 3。#694の個別変更はここで提案しない |
| #694 項目6・8 | #694側に残し、本設計で先取りしない | Issue本文Scope 3の明示的な範囲分担 |
| #694 項目10の工程gate異常方針 | #895で比較し、実装要求として#893へ渡す候補 | Issue本文Scope 3。最終方針はOD-B後 |
| #694 項目11のworktree隔離検査 | 検査判定は本設計に従う。role許可表の各行は#694に残す | Issue本文Scope 3。許可行を本書で決めない |
| #803 W1/W2作業面隔離、E2のWrite制限hook依存 | #895の工程gateと#893の起動境界に合わせて動く責務として扱う。hook許可の実装は決めない | Issue本文Scope 3、issue_pipeline/README.md OD-A。P2の投稿経路は目的確認が必要 |
| #857/#784 reviewer・triager原本binding | 認可/改ざん防止と工程の受理/差戻しを分け、binding強制の詳細は所有Issueへ残す | Issue本文Scope 3、README OD-A。どちらに#895で決める実項目が属するかはWU-Cの現行本文抽出後に確定 |
| #826 actor/target/OID binding | 強制は#826側、工程上どの操作で照合するかは#895側候補 | Issue本文Scope 3、README OD-A。目的の確認待ち |
| #873 分割条件と次phase dispatch | 次工程接続の条件を本設計へ対応させる | Issue本文Scope 3。#873側の実装詳細は先取りしない |
| #310 是正ループ継続/停止、取り込み未完了 | 工程の継続・停止の判断を本設計へ対応させる | Issue本文Scope 3。遷移の具体規則はtransition/へ委ねる |

AC3の全owner判断母集団と元記録参照の一覧はWU-Cで関連Issue現行本文から再作成する必要がある。上表は既知の境界であり、現行本文を全件監査した完了表ではない。

本版では関連Issueのowner決定を覆す提案も0件であり、AC5-4の覆し件数は全体で0件とする。G-B1/G-B2は既存決定の覆しではなく新工程への適用範囲を定めた判断である。関連Issueの現行本文から作る完全な母集合と判断参照はWU-Cで補い、2bRで確認する。

## 9. 候補文書の穴と未解決範囲

これは候補文書の既存指摘と本設計で残る照合不足である。候補三文書自体は変更しない。CP §2 WU-Hに従い、公開用写しの修正は後段で指摘ID別に扱う。

| ID | 出典・穴 | 設計への影響 / 次の扱い |
|---|---|---|
| W-01 | tmp/issue-895/arch-v095/r11-inspection.md §4：移行中の参照版変更で結論を求める範囲が過大に読める | 版だけの変化と意味変更の判定を分ける説明を、WU-Hで候補文書へ反映する |
| W-02 | 同 §4：影響結論をいつ独立レビューへ渡すかが工程段階と合わない | レビューまとまりの出口と受け渡し順をWU-Hで明記する |
| W-03 | 同 §4：記録型の参照と全型の割当、通過側の筋書きが不足 | 記録型を含む範囲と正規通過筋書きをWU-Hで扱う |
| W-04 | 同 §4：ノードを持たないharness Changeに適用する入力・差戻し規則が不足 | ノード有無で規則を分ける必要を明記し、WU-Hへ渡す |
| W-05 | 同 §4：cross-cutting check対象に自身の計画/検証記録やdocsが含まれる条件が曖昧 | どの差分を対象にするかの境界をWU-Hで補う |
| W-06 | 同 §4：行ごとの結論をいつ、どのRun/主体が書くか不足 | 設計書に責務と記録時点を追加する候補 |
| W-07 | 同 §4：見送った配備の再要求に対応する場面・契機・筋書きが不足 | 運用入口の相互参照をWU-Hで補う |
| W-08 | 同 §4：closeの条件に必要時の配備受入が読み取れない | 条件を相互照合してWU-Hで修正する |
| W-09 | 同 §4：設計・検証を書くroleが基本原則の適用対象一覧から欠ける | role一覧と検査欄をWU-Hで一致させる |
| W-10 | 同 §4：起動入口のcomponent mappingが図表に欠ける | 構成表をWU-Hで補う |
| W-11 | 同 §4：決定事項と設計案を同じ確度で表記 | owner決定とAI設計案の出典/状態を分ける |
| G-B1（解決済み） | 2026-12-24のowner decision recordは、機械で原因を確認できた停止に限る自動再開、終了と外部影響の確認、有限上限、品質設定の維持、定期起動なしを決めている | §4に適用済み。数値だけをOD-Bへ渡す。原則を聞き直さない |
| G-B2（解決済み） | 2026-12-24のowner decision recordは、故障1件につき一度の認可と、移行中の既存代行維持を決めている | §4に適用済み。故障・対象・代替・終了条件への束縛を維持する。本人性の機械証明は未提供。OD-Bで聞き直さない |
| OBS-1 | PoCのresume、Claude非対話上限の終端、Codex実上限、PC停止、長時間runは未確認。一方、会話を閉じた後の動きは2.1.358で別条件の4ケースを各1回観測した | §11に結果と限界を記す。会話を閉じた後の設計は「オーケストレーターが切り離して起動し、次の会話は終了確認から始める」。PC停止と実上限の未達は維持する |
| G-B3 | C#/.NET 10からPython既存CLIを呼ぶときのschema/version/exit契約と、どの資産を置換えるかが実装前 | ここではCLI adapter案まで。module/port/protocol/persistenceの凍結セットと単位割当は後続設計・WU-Cへ |
| G-B4 | #426の一次owner根拠はREADMEが未確認と明示 | defense-in-depthを変更せず、照合済みとは記載しない |
| G-B5 | AC3の関連Issue owner判断母集団は、2b時点の現行本文から列挙する必要がある | 本書の既知境界だけを完全な一覧とみなさず、WU-C/2bRへ渡す |

## 10. OD-Bへ渡す判断案

下表は選択肢・利害・推奨であり、決定の記録ではない。OD-BはWU-Fの初回再生結果と一緒に扱う。

| 判断 | 選択肢 | 利害 | 理由付き推奨 |
|---|---|---|---|
| 新方式の正式採否 | A. Cの決定論的.NET 10制御器を、条件付きで段階移行する。B. 方式は採るが、実測/受理条件を満たすまで範囲を絞る。C. 現行分散制御を続け、局所是正を優先する | Aは単一状態と機械検証の道筋を得るが移行負担がある。Bは不確実性を隔離するが併存期間が延びる。Cは新規制御器を避けるが分散した状態・再開問題が残る | Aを推奨し、PoC未確認事項を入口条件にする。ユーザー価値とACに対し構造で効く一方、実測未了を既成事実にしない。最終採否はowner |
| 自動再開とrepairの上限/reset | A. 原因ごと1回、repair/recheckも1回後にowner判断。B. 自動再開2回、無人修正と再検査の共通上限4回。C. 別の有限値とcounter reset単位を選ぶ | Aは反復と副作用リスクを抑えるが、誤った一時停止や複数回の修正でowner確認が増える。Bは過去の記録に多い範囲を許容するが、追加実行の影響範囲が広がる。Cは実運用に合わせられるが、reset条件の検証が要る。 | Bを推奨候補とする。利用上限に当たった47実行のうち4件は2つの別枠に当たっており、自動再開2回の案を支える。カルテの修正記録では、指摘単位の再試行は4回以内、カード単位のAttemptも28件中22件が4回以内だった。根拠は直接の実行カウンターではないため、正式値とreset条件はowner判断に残す。 |
| 停止効果・機械待ちdeadline | A. stop effectと外部待ちを別々の有限値にする。B. 終端/回復信号まで待つ。C. 両方を同じ値にする | Aは異常検出が速い一方、測定範囲が短いと偽timeoutを招く。Bは偽timeoutを避ける一方、待ちが延びる。Cは設定が簡単だが異なる故障を混ぜる。 | Aを推奨候補とする。値はWU-Gのsleep観測だけでは一般化できないため、数値根拠が揃うまでproduction条件にしない。 |
| 50遷移の最終区分 | A. WU-F結果を添えて全IDをowner判断。B. 根拠・期待が同じIDをグループでowner判断。C. AI案を採る | Aは判断量が増えるが全IDの根拠を保つ。Bは負担を減らすが各IDの期待との照合が要る。Cは速いがowner決定を欠く。 | Aを基本に同一根拠のIDのみBで束ねる。WU-F初回結果を添え、未承認対象外を残さない。 |
| AC3 owner判断の母集合 | A. WU-B1の既知項目だけを聞く。B. WU-Cが関連Issueの現行本文から母集合を固定し、#895所有分を聞く | Aは早いが、owner要求項目の欠けや誤移管を見逃し得る。Bは確認工程が増えるが、対象・決定箇所・元記録を照合できる。 | Bを推奨する。関連Issueが所有する権限・改ざん防止判断は#895へ持ち込まず、担当Issueと境界を示す。 |
| テスト専用NuGet | A. test-only依存を許可。B. NuGet無しの自前console/test harness | Aは標準のtest runner・property/mutation toolを使えて保守を減らす可能性、依存更新・restoreが増える。Bは依存を抑えるが独自runner維持と機能差がある | Aをtest project内に限定して推奨。製品実行時依存にはしない。明示採否はowner |
| Codex等の対応 | A. 先に汎用providerを実装。B. runner portだけ切り、Claudeで縦切りし、Codexは実測後 | Aは早期共通化できるが未確認差を抽象化に焼き込む。Bは初期範囲を保つが後でadapterが要る | Bを推奨。Codex同等確認はAC17で行うが、実測を汎用基盤の先行開発に結び付けない |

### 数値上限の候補（設計案のみ）

次の値はOD-Bへ出す設計候補であり、owner決定ではない。transition定義の `policy_values.profiles.current/new.change_limits` は未決値をnullに保つ。値を決めるまでは、本番の該当規則を有効にしない。候補は新profileに適用する案であり、current profileの設定変更を提案しない。

#### `automatic_resume_attempt_limit`

- **候補値**：一つの有効な停止反復で自動再開を2回まで。
- **理由**：利用上限に当たった役割の実行47件では、別々の上限枠に1回当たったものが43件、2枠に当たったものが4件だった。1回では後者を覆わずowner待ちになるため、観測された最大の2回を候補にする。これは利用上限停止の過去記録であり、新しい遷移の実行カウンターを直接計測した値ではない。
- **上限に達した場合**：transition定義の判定に従いownerへ通知してBLOCKEDで待つ。counterは有効な自動再開を累積し、正常出力と評価passの後だけ0へ戻す。
- **候補が低すぎる/高すぎる場合**：低すぎると一時的な停止でもowner確認が増える。高すぎると同じRunを繰り返す回数と副作用確認の負担が増える。
- **数え方**：同一Changeの永続counter `facts.stop.automatic_resume_retry_count` を使い、適格な自動新Run意図ごとに一度増やす。正常な出力と評価passの後だけ0へ戻す。定義の `counter_binding` が定める契約に合わせる。

#### `unattended_fix_and_mechanical_recheck_limit`

- **候補値**：`completed_attempt_count`、`total_return_count`、`same_cause_streak`の各比較に同じ上限4回を適用する案とする。
- **数え方と実績**：カルテ31件について、番号付き`Attempt`記録1件をカード単位の1回と数えた。28件に計110件あり、カードごとの回数は1回:9件、2回:5件、3回:4件、4回:4件、6回:2件、7回:2件、12回:1件、25回:1件だった（3件に番号付き記録なし）。1件のAttemptが複数指摘を扱う場合も、カード単位では1回と数える。指摘単位では、同じカルテ内の各指摘に結び付いた異なるAttempt番号を数え、Attempt記録に結び付く207件の分布は1回:189件、2回:13件、3回:1件、4回:4件だった。
- **理由**：カード単位では22/28件が4回以内で、指摘単位の過去記録は全て4回以内だった。4回を、同じcauseの連続を含む共有上限の候補にする。上限を低くすると4回を超える大きな修正でowner確認が早まり、高くすると同じ原因の反復や累積修正の影響が増える。
- **根拠の限界**：カルテはminor限定の無人処置を記録したものではなく、`Attempt`は実行時の認可済み是正Runと必須機械再検査の完了対を証明しない。受取不能出力の自動retry数や、同一target/finding/checkの実行時カウンター分布も復元できない。4回はこれらの実行時カウンターを直接測った値ではない。
- **数え方**：`completed_attempt_count`は認可済み是正Runと必須機械再検査が完了した組を数え、`total_return_count`はその組と重複しない「出力を受け取れない場合の自動再試行」を合算する。同じfinding/checkが解消しない連続数は別に`same_cause_streak`で判定する。`completed_attempt_count`は`total_return_count`に含まれる部分数である。
- **数えないもの**：no-attempt中断、base更新、owner指示、未完了の機械検査だけではcompleted correction/recheck pairに数えない。
- **上限に達した場合**：ownerへ通知してBLOCKEDで待つ。
- **候補が低すぎる/高すぎる場合**：低すぎると出力受取不能や軽微な指摘でもowner確認が増える。高すぎると出力再試行と範囲内修正の合計回数が増える。

#### `stop_effect_deadline_seconds`

- **候補値**：5秒。
- **理由**：短いsleepの観測ではClaude CodeのSIGTERM/SIGINTが0.87〜0.97秒、Codex CLIのSIGTERM/SIGINTが各0.67秒だったため、5秒を初期候補とする。ただし対象は軽いsleepだけで、長い実行や書込み中の停止時間は測っていない。
- **期限を過ぎた場合**：プロセス終了と外部影響を確認できなければRECOVERYへ送る。停止要求だけでPAUSEDにせず、新しいRunも始めない。期限後に停止を確認した場合もRECOVERYで影響を照合する。
- **候補が短すぎる/長すぎる場合**：短すぎると遅れて終わる正常なRunをRECOVERYへ誤分類する。長すぎると未終了Runを長く待ち、回復確認が遅れる。

#### `mechanical_result_wait_deadline_seconds`

- **候補値**：2,700秒（45分）。
- **理由**：`tests.yml`の直近100回の作成から完了までの時間は、中央値487秒、95パーセンタイル1,087秒、最大1,484秒だった。45分はこの最大の約1.8倍を確保する。これは同workflowの直近100回に限る実績であり、全CI構成の所要時間を表さない。
- **期限を過ぎた場合**：結果を合格扱いせず、同じ操作を繰り返さずにownerへ通知してBLOCKEDで待つ。外部影響の照合中なら再送しない。
- **候補が短すぎる/長すぎる場合**：短すぎると遅い検査を未完了としてownerへ戻す。長すぎると判定不能のまま待つ時間が延びる。

## 11. 残る確認と引渡し

### AC17の8前提：分類、根拠、状態

観測環境はWSL2、Claude Code 2.1.358、Codex CLI 0.180.0。実機観測の記録は `tmp/issue-895/2b-wug-observations-r1.md`、上限の文書/ソース調査は `tmp/issue-895/2b-wug-limits-r1.md` にある。ここではPRから読めない記録の要点と限界をまとめる。会話本文、session ID、account情報は含めない。

| 前提 | 分類と根拠 | 観測・設計との対応 | 状態 |
|---|---|---|---|
| 1C Claude上限 | 公式文書と記録調査。Claude Code 2.1.358の非対話runを8回行い、8回とも `rate_limit_event` のstatusは `allowed` だった。別の対話CLI履歴では2.1.296〜2.1.337の実停止116件を特定し、全件に `usage_limit_reached`、429/rate_limit、rejected、rate limit typeとreset時刻があった。WU-G limits-r1のH6旧結論はobservations-r1のこの116件で訂正済み。 | 通常run中の `allowed` は上限停止の証拠ではない。2.1.358の `claude -p` が本物の上限時に出すterminal event/result/exitは未確認。 | 部分。実上限の終端判別は未達。 |
| 1X Codex上限 | Codex CLI 0.180.0のsourceを読取調査。利用上限と一時rate limitは内部で別分類だが、`codex exec --json` の `turn.failed`/`error` にはtyped分類がなくmessageだけ。調べた履歴から採用できる実上限停止記録は得ていない。 | exit 1は中断でも起きる。message文言はsource由来の候補であり、実停止出力として固定しない。 | 部分。実上限message/terminal/hookは未確認。 |
| 2 PC停止・再起動 | 実機試験対象。Claude Code 2.1.358、WSLの停止と再開を1回（2026-12-29）。 | boot識別子（`/proc/sys/kernel/random/boot_id`）が変わり、OSの起動時刻は実行の開始時刻より後になった。前の実行のprocessは残らなかった。実行の開始時にboot識別子を記録しておけば、再起動の有無を判定できる。 | 一部確認。対象の実行は再起動の前に`result`を返していたため、途中で切れた出力の形は未観測。出力の形に頼らず、boot識別子の変化と終端の記録の欠落で判定し、外部影響の照合へ送る。Windows自体の再起動は試していない。 |
| 3 会話を閉じた後の継続 | 実機試験対象。試験用の対話を使い、毎秒時刻を書くだけのprocessで4通りを各1回確認した。 | `run_in_background`で`/exit`した場合は停止/背後へ移す/待機の選択が表示され、選択するまでは会話も処理も続いた。画面を閉じた場合はSIGTERMを受けて1秒以内に停止した。`setsid`で切り離したRunは`/exit`後も画面を閉じた後も続いた。次の会話は `conversation_started` を契機にRun終了と外部影響を確認し、不明ならRECOVERYへ送る。 | 観測あり・範囲限定。Windowsの全ウィンドウ終了と「背後へ移す」選択後は未確認。 |
| 4 二重起動防止 | 設計で自前に防ぐ。 | Claude session資料は同じsessionを同時に2つのterminal/`claude -p`で再開すると共有transcriptに影響し得ると説明するが、自動拒否機構は示していない。オーケストレーター側のsingle-writerと重複要求拒否を候補とする。 | 設計候補。具体方式と実行証拠は後続設計/実装待ち。 |
| 5 別folderからの再開 | 公式文書参照。 | Claudeの公式資料は別directoryからのconversation再開と、session ID検索の条件を説明する。Codexの参照元は要約で、元資料の説明を引用せず、resume時のoriginal folder/permissionsとoverride optionを記録している。handoff commitと次Run starting commitの一致、承認target/rangeを受理条件にする。 | 文書根拠を記載。Codex資料は要約として扱い、実機試験はしていない。 |
| 6 切り離し起動・停止時間 | 実機試験対象。Claude Code 2.1.358、Codex CLI 0.180.0、短い`sleep`中にsignalを送った。 | Claude SIGTERM 3回は0.87〜0.97秒/exit143/resultなし/子なし。SIGINT 3回は約0.87秒/exit0でもerror result/子なし。SIGKILLは3回試し有効2回で0.01〜0.03秒/exit -9/resultなし/子残留。CodexはSIGTERM/SIGINT各1回で0.67秒/exit1/`turn.completed`なし/子なし、SIGKILL 1回でexit -9/`turn.completed`なし/子残留。 | 観測あり・範囲限定。長時間、書込み中、agent実行中へ一般化しない。 |
| 7 Codex同等確認 | 実機試験対象の一部。Codex CLI 0.180.0。 | schema出力とlast-message fileが動作し、中断時のfileは空だった。試行回数は観測記録に記載がない。hookとroleごとの道具制限は未確認。 | 部分。file存在だけでは完了証拠にならない。 |
| 8 GitHub統合先条件 | 公式文書参照。 | 保護branch、ruleset、merge queue、plan資料を参照した。strict checksではbranchをbaseに合わせる条件がある。plan資料にはprivate repoの保護branch機能の説明があるが、public/freeの全条件は明記されていない。 | 文書根拠を記載。repository設定の実機確認はしていない。 |

AC17の前提数は8件で、1番だけをClaude(1C)とCodex(1X)に分けて記す。実機対象は1、2、3、6、7。2は未実施、3と6は限られた条件で観測、1と7は部分確認であり、実上限判別とCodexのhook/role同等性は未達のままにする。

### 公式文書の参照

下表は公式文書のURLと節を示す。出典一覧で `[要約]` とされたものは要約の範囲を越えて引用せず、原文の逐語引用として扱わない。

| 前提 | 公式文書と節 | 設計上の読み方 |
|---|---|---|
| 1C | [Claude Code headless](https://code.claude.com/docs/en/headless)：Get structured output、Handle API retries、Basic usage。 [Environment variables](https://code.claude.com/docs/en/env-vars)：変数の表。 [Errors](https://code.claude.com/docs/en/errors)：Tune retry behavior、Automatic retries。 [Hooks](https://code.claude.com/docs/en/hooks)：Hook lifecycle、Matcher patterns。 | 文書はerror/retry/usage limitに関する欄とretry設定を説明するが、未設定watchdogでの非対話上限終端とexit codeは確定しない。 |
| 1X | [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)（出典一覧では `[要約]`）。 | event型の一覧は要約に基づく。実上限の印やexit codeを文書根拠として断定しない。 |
| 4 | [Claude Code sessions](https://code.claude.com/docs/en/sessions)：Branch a session。 | 同じsessionを同時に再開する場合のtranscript注意はあるが、オーケストレーターのsingle-writer機構は設計側に残る。 |
| 5 | [Claude Code headless](https://code.claude.com/docs/en/headless)：Continue conversations。 [Claude Code sessions](https://code.claude.com/docs/en/sessions)：Resume by session ID or name。 [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)（出典一覧では `[要約]`）。 | providerごとの作業folder条件を読み、session名だけでなくhandoff/starting commitと対象digestを束縛する。 |
| 6 | [Claude Code headless](https://code.claude.com/docs/en/headless)：Stop a run with SIGTERM、Background tasks at exit。 | SIGTERM時のresult/exitとbackground taskの扱いを参照する。実測結果は短いsleep条件に限る。 |
| 7 | [Codex developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)：codex exec。 [Codex hooks](https://learn.chatgpt.com/docs/hooks)（出典一覧では `[要約]`）。 [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)（出典一覧では `[要約]`）。 | output schema、last-message fileとhook/role設定の文書範囲を分ける。要約資料から詳細挙動を引用しない。 |
| 8 | [Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)：Require status checks before merging、About branch protection rules。 [Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)：Require status checks to pass before merging。 [Merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)：Managing a merge queue。 [GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)：Individual plans。 | 統合先条件を設定する場合の公式説明を記録する。無料公開repoでの全利用条件と実repoの設定状態は、この調査だけでは確定しない。 |

### 成立性PoCの要点

PoCはClaude Code 2.1.339で`claude -p`を4回実行した。Haiku、短いrun（6〜8 turns）、project settingsを使い、permission bypass optionは使っていない。Codex、長時間agentic run、resume、実上限、切り離し停止は対象外だった。

| 観点 | 条件と結果 | 限界・設計への反映 |
|---|---|---|
| 役割とtools | 外部agent定義で起動した役割のmodel/tools制限が効いた。Write toolを持たない役割ではWriteが使えなかった。 | 短いClaude runだけ。役割ごとの最終permission表は後続設計。 |
| hook | project settingsのSessionStart/PreToolUse hookが起動し、denyが効いた。 | 未trusted worktreeではproject allowが無視された。`--bare`でhookが外れる挙動と他のbypassは未確認。 |
| structured output | role toolsにStructuredOutputを含む場合はschema outputが出た。含めない場合はexit 0/successでもstructured_output欄が無かった。 | 起動設定と出力欄/schemaを受理時に照合する。 |
| 主文脈からのdispatch拒否 | Agent roleと直接Claude起動はdenyされたが、`bash -c`経由はClaude permission ruleだけでは通った。 | 既存command gate等とRun provenanceの併用が必要。permission ruleだけを完全な強制境界と見なさない。 |

PoCは主要4項目を条件付き、または複数層の組合せで通した結果であり、新方式全体の成立を証明しない。特に構造化出力の有無、hook痕跡、起動由来の受理条件を維持する。

### 後続への引渡し

- 50遷移のAI案と根拠は `issue_pipeline/transition/` にある。WU-F初回再生後に、AI案をowner決定と混同せずOD-Bへ渡す。
- 「通す」全IDの経路traceと最終区分は、OD-B後のWU-I/WU-Cで作る。AC3のowner判断母集合も関連Issue現行本文からWU-Cが固定する。
- 全遷移回帰、禁止遷移とAC6制約の負例、検証単位と実装順の割当はWU-C/WU-D/WU-I/WU-Jの後続成果であり、本書は実施済みと主張しない。
- WSLの停止と再開は1回だけ確かめた。実行の途中で切れた出力は未観測である。課金や外部書込みを伴う実機確認は行っていない。
- `claude -p`は、長い処理を背後に回し、その処理が終わる前に`result`（`success`）を返すことがある（同日に1回観測。`result`の後もprocessは残っていた）。`result`だけで作業の完了や実行の終了としない。
- この版の著作者による読み合わせは独立レビューではない。次の独立レビューは別の実行文脈で行う。候補3文書はこのWU-Bで編集しない。

