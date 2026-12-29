# Change lifecycle定義の読み方と確認入力

この文書と `replay-cases.json` は、唯一の規範 `change-lifecycle.json` を説明し、検査入力・期待結果を与える非規範資料である。状態、条件、優先順位、policy値の適用順、decision形をここで再定義しない。規範定義の正本は `change-lifecycle.json` だけ。

## 読み方・合成規則

1. `change-lifecycle.json` の保存バイト列（末尾LFを含む）をSHA-256し、入力 `definition_binding` のID・version・digestと一致させる。別の定義または違うバイト列は評価しない。
2. 入力は `definition_binding`、`policy_profile_id`、本番policyの`policy_snapshot`、`policy_overrides`、`policy_overrides_test_only`、`state`、`position`、`event`、`facts` を持つ。`replay-cases.json` の `set` は絶対RFC 6901 JSON PointerからJSON値への割当であり、指した値をobjectも含めて丸ごと置換する。親caseの後にvariant/subcaseを適用し、重なるpointerはvariant側が置換する。同一set内の重複・親子pointer、target不在はfixture不正。remove/add/appendはなく、明示nullは欠落と区別する。欠落pathは未観測であり、nullは定義済みcondition languageに従って判定する。
3. 外部から評価を起動できるのは `event.trigger` の `conversation_started`、`owner_response`、`run_finished`、`quota_recovered` の4種だけ。`event.kind` はその契機内で受け取った観測種別。`wait_deadline_observed` は許可契機で観測された経過値であり、timerの起動ではない。 許可外trigger/subeventはpolicy-control branchへ入らず、G-INPUT/INVALID_INPUTのlifecycle envelopeを返す。
4. 定義は外部サービス、時計、CLI、Git、GitHub、DB、AIを呼ばない。呼出側が時刻、状態、応答、外部効果をsnapshotとして渡す。失敗した観測、期限切れ、unknownをpassや適用外へ変換しない。
5. `policy_profile_id` はprofileを選び、受理済み`policy_snapshot`は後続の通常評価へ渡す本番policy入力である。`policy_overrides` は検査専用差分としてだけ使い、`policy_overrides_test_only=true` として本番値・owner承認と分離する。profile値がnull/根拠待ちなら、本番で当該値が要る規則は `BLOCKED/POLICY_VALUE_UNAVAILABLE`。検査用の小さい有限値をowner値として書かない。
6. 条件は三値論理。pathの欠落・解決不能はUNKNOWN。明示nullは `is_null` がTRUE、`is_not_null` がFALSEで、通常の `eq` / `ne` におけるnullはUNKNOWN。`all` はFALSEが1つでもあればFALSE、それ以外にUNKNOWNがあればUNKNOWN。`any` はTRUEがあればTRUE、それ以外にUNKNOWNがあればUNKNOWN。`not UNKNOWN` はUNKNOWN。型違いは `BLOCKED/INVALID_INPUT`。
7. stateとevent kindが一致する全規則を評価し、TRUEの中から最小priorityを選ぶ。候補のうち選択候補より高順位または同順位にUNKNOWNがあればBLOCKED。同じ最小priorityでTRUEが複数ならAMBIGUOUS_RULE。配列順で決めない。TRUEがなく候補UNKNOWNがあればBLOCKED。全候補FALSEのときだけfallbackを使う。global guardはJSONの `selection_semantics.global_guard_order` の先頭失敗を返す。
8. `position=same` は現位置。`next_in_approved_sequence` は `facts.plan.next_position` そのまま。`facts.evaluation.cause_position`、`facts.integration.return_position`、`facts.owner_decision.return_position` は `position_resolution.approved_position_membership` に従い、同一の承認済み計画にある位置と完全一致する場合だけ使う。欠落・不正・計画外・重複なら止める。
9. decisionの `intent` は操作の宣言であり、操作実行ではない。Run開始、投稿、merge、配備、記録保存などの機構は別設計と実装が受け持つ。同じevent sequenceの冪等保存は呼出側の実装責務。
10. 終了が確認され、結果objectを受け取れない場合と、受け取ったobjectがschema検査に落ちた場合を分ける。自動retryの全経路（WAITING再開、RECOVERYからのeffect-absent retry、受取不能output retry）は、termination=confirmed、termination evidenceとreceipt terminal stateのRun一致、model tier非低下、reasoning budget非低下をすべて観測値で要求する。false/null/unknown/missingはBLOCKEDまたはRECOVERYで止め、retry intentとcounter deltaを返さない。受取不能output retryはno external effect、未上限も確認し、差戻しtotalへ一度数える。受け取ったが形/契約が不適合な出力はR-17/IV-10に従いEVALUATINGへ送り、不適合として処置する。終了不明はRECOVERY。
11. 基盤故障代行は、故障ID・対象・代替手段・終了条件が一致した一回限りの承認を観測する。既存のFBK-20261208代行は、新工程へ移るまで変更しない。
12. 読み取りだけで structural validation を行うことと、状態経路を再生・合格させることは別である。本版の著作者は検査器を作成せず、WF、コメント、50 IDを再生したとは主張しない。
13. lifecycle decisionの完全な戻り形は唯一の規範JSON `selection_semantics.decision_shape` と同ファイルの `decision_output_contract` が定める。fixtureの各lifecycle decisionはbinding、event sequence、rule/fallback/guard、state、解決済position、wait_kind、counter_updates、intent、owner通知要件、reasonを全て明記する。通知要件は出力値であり、評価器は通知を送らない。fixture内のcase配列順は表示用で、ケース間に状態を引き継がない。`replay-cases.json` の `case_schema` が機械的な合成契約を定める。
14. 許可triggerのpolicy-control caseは同じ規範JSONの `policy_control_contract.decision_shape` に従うenvelopeを使い、lifecycle state/position、intent、counterを変えない。4許可triggerをfixtureで各1件以上覆う。許可外triggerの `PC-UNSUPPORTED-TRIGGER` はcontrol envelopeを使わず、先行するG-INPUT/INVALID_INPUTのlifecycle envelopeを期待する。合成は `input_defaults` に `policy_control_defaults`、case `set` の順で適用する。
15. counterの正本path、delta/resetの意味、永続化担当は `change-lifecycle.json` の `counter_binding` だけが定める。`facts.stop.automatic_resume_retry_count` と `counter_updates.automatic_resume_retry_count` は同じChange state counterであり、正deltaは一度だけ加算、明示0はreset、key欠落は据え置き。`facts.repair.completed_attempt_count` と `facts.repair.total_return_count` は呼出側が完了した修正Run+機械再検査の証拠から更新して次のsnapshotへ渡す。受取不能retryのdecisionはtotalを1増やし、完了pairはcompletedとtotalを各1増やす。no-attempt/外部中断は0。WF-02、WF-05、WF-18/19、CMT-04/05がこのcounter境界を確認する入力・期待の案である。Run identityは`facts.run.current_run_id`/`previous_run_id`のcaller snapshotで比較し、`bound_operation_id`とは別に扱う。

## 既決値と未決値

| 項目 | 第3版の扱い | 根拠・状態 |
|---|---|---|
| 上限停止の自動再開 | 原因が機械で確かめられ、終了と外部効果が無い/照合済みなら新profileの1a・1b・2・3・4は自動候補。原因不明の5はownerへ。品質を下げない | owner-decision-refs.md、owner-decisions-20261228.md。PCと現行CLI信号の実測限界は別記 |
| 出力の形 | 受取不能と、受取後のschema/契約不適合を分ける。後者は不適合、前者は限定された自動retry候補で回数に数える | R-17・IV-10と§8.3 row 4は両立。矛盾扱いを撤回 |
| 軽微な指摘 | `minor` まで・範囲内・計画変更なし・有効認可ありだけを自動修正候補にし、各回を報告。major以上はownerへ | owner決定。数える回数の上限は未決 |
| 未完了Change | 1件。特定の待ちを解くChangeだけは例外 | R-21。`requires`循環、対象の取消/後送りは別条件で止める |
| close / 配備 | merge承認に含まれる。統合後検証と必要な配備受入が合格した後に進める。配備省略を指定でき、後で要求する入口も扱う | owner決定。後日要求の同一/新Change境界は未決 |
| 故障時代行 | 故障1件に一度。対象・代替・終了条件を結ぶ。新工程の恒久値であり、移行中の既存代行は変えない | owner-decision-refs.md |
| 起動契機 | 会話開始、本人の回答、実行終了、利用上限回復のみ | 定期起動なし |
| まだ決まらない数値 | 自動再開回数、無人修正＋機械再検査回数、停止要求の効力期限、機械結果待ち期限 | definition `known_incompleteness` Q-01a〜d。OD-Bで選択肢・推奨を提示。test-onlyは2等の小値 |

## 確認点

各 ID の内容は初版で後段担当が使う検査観点。JSON の `invariant_checks` は IV・rule への機械的な対応だけを持つ。

| ID | 守る不変条件 | 要件・設計上の誤りとの対応 | 確認入力と期待結果 | 主な受け持ち |
|---|---|---|---|---|
| CHK-01 | 統合要求の直前に候補が現在の統合先を含む | IV-01、R7 付録Aの事前取り込み漏れ | `base.current=false` で merge 要求を出さない。S8再検証へ戻る | `TR-EVAL-S9-READY-FOR-MERGE`, `TR-WAIT-BASE-ADVANCED` |
| CHK-02 | 統合済み Change は旧 PR に差し戻さない | IV-01/02、R7の統合後経路不足 | 統合後不合格を post-integration で入力し、旧 S0–S8 へ戻らず別是正 Change を待つ | `TR-EVAL-FAIL-POST-INTEGRATION*` |
| CHK-03 | 認可なし・対象違い・古い認可で副作用を起こさない | IV-03、R-02の権限・範囲要件 | 3つの認可フィールドをそれぞれ false/null にし、書込 intent が出ない | `G-AUTH`, start/resume/cancel rules |
| CHK-04 | 修正・取消・再開は有効な決定の範囲内 | IV-03、R-02 | action/target がずれた決定では継続せず BLOCKED | `G-AUTH`, `TR-PAUSE-RESUME`, `TR-BLOCKED-OWNER-RESOLVED` |
| CHK-05 | 差戻し先・回数の更新を原因と承認に結び付ける | IV-03/04 | 未承認 disposition、範囲変更、対象外原因は自動差戻ししない | `TR-EVAL-FAIL-IN-SCOPE`, `TR-EVAL-FAIL-OUT-OF-SCOPE` |
| CHK-06 | 差戻し回数には不適合だけを数える | IV-04、R-02 | base移動、再取込み、owner指示、外部停止だけでは `facts.repair.completed_attempt_count` / `facts.repair.total_return_count` を増やさない。完了pairだけ両方に一度反映 | `counter_binding`, `accounting`, `TR-WAIT-BASE-ADVANCED`, correction rules |
| CHK-07 | 自動再開・自動差戻し/修正は有限 | IV-05、R-02、R-23 | `facts.stop.automatic_resume_retry_count` と同名のdelta/reset出力を同じstate counterへ適用。全自動retry pathはRun終端/証跡/receipt identityとtier/reasoning budget両方を要求し、不足時はretry intentなし。受取不能retryはtotal returnも加算し、上限到達でBLOCKED | `G-RUN`, `counter_binding`, `TR-STOP-LIMIT-REACHED`, `TR-RUN-OUTPUT-UNRECEIVABLE-*`, `TR-RECOVERY-LIMIT-REACHED`, `TR-EVAL-REPAIR-LIMIT-REACHED` |
| CHK-08 | 上限到達を owner に通知してから止まる | IV-05 | 上限到達を入力し、通知 outcome と BLOCKED を記録。暗黙ループなし | 各 `*_LIMIT_REACHED` rule、`accounting.owner_notification` |
| CHK-09 | 終了確認済みの形不正出力は不適合 | IV-06/10、WF-02 | confirmed termination + `output_schema_valid=false` は EVALUATING の不適合入力へ。unknown termination と混同しない | `TR-RUN-FINISHED-MALFORMED` |
| CHK-10 | 本体とその検証設計を同じ Run 文脈で書かない | R-02 名指し誤り 1 | writer lineage が同一または前 Run 文脈の継承なら合格扱いしない | `facts.run.writer_separation_valid`, `TR-EVAL-PASS-NEXT` |
| CHK-11 | AC の独立点検を省略しない | R-02 名指し誤り 2 | required AC review が missing/failed/unknown なら次工程・merge要求へ進めない | `facts.evaluation.ac_review_status`, pass rules |
| CHK-12 | 原則レビューの項目ごとの結論をすべて持つ | R-02 名指し誤り 3、IV-06 | 1項目でも結論欠落なら complete=false/unknown とし pass を拒む | `facts.evaluation.principle_conclusions_complete` |
| CHK-13 | 波及確認の項目ごとの結論をすべて持つ | R-02 名指し誤り 4、IV-06 | 結論欠落があれば next position / merge request を返さない | `facts.evaluation.ripple_conclusions_complete` |
| CHK-14 | 製品ノードの意味変更を hash/version 更新だけで偽装しない | R-02 名指し誤り 5、IV-06 | semantic validation が false/null の差分は pass にしない。参照版だけ変わる例も独立入力 | `facts.evaluation.product_node_change_valid` |
| CHK-15 | 未実行・不明・必須レビュー欠落を合格にしない。工程を飛ばさない | IV-06、R-02 | required checks/review/target digest/approved next position をそれぞれ欠落・失敗で試す | `TR-EVAL-PASS-NEXT`, `TR-EVAL-S9-READY-FOR-MERGE`, fallback |
| CHK-16 | 実行台帳の健全性と終了不明 Run を新しい書込から分離する | IV-07 | execution ledger statusがclean以外ならdispatchを止める。cleanの場合も未終了Runがあり3分離proofのいずれかが欠ければ新規write intentを出さない | `G-UNKNOWN-RUN`, `TR-RUN-TERMINATION-UNKNOWN` |
| CHK-17 | 外部副作用が不明なら照合前に再送しない | IV-08 | effect unknown/applied/absent と operation ID 一致・不一致を組み合わせ、unknown は再送なし | `G-EFFECT`, `TR-RECOVERY-*`, `TR-WAIT-MERGE-UNKNOWN` |
| CHK-18 | 実行先回復待ちは Change 横断で共有し、待ちを解く Change は上限例外 | IV-09 | shared executor unavailable なら別 Change も待つ。`is_wait_resolver=true` は Change数上限だけを越えて開始可 | `facts.runtime.shared_executor_available`, `TR-READY-*` |
| CHK-19 | 有効な停止要求を永続化し、終了確認前にPAUSEDとしない | IV-11 | 完了・取消以外の各状態で停止要求を受け、非実行状態は即時PAUSED、RUNNING/RECOVERYは終了確認までlatchを維持する。target不明はfail-closed。 | `stop_latch_contract`, `TR-STOP-*` |
| CHK-20 | 待ちは成立／不成立を区別し、期限超過を知らせる | IV-12 | satisfied は READY、impossible/期限到達は BLOCKED。観測欠落は UNKNOWN | `TR-WAIT-CONDITION-*`, `TR-WAIT-DEADLINE-EXCEEDED` |
| CHK-21 | 完了した Change の次の Change は別の承認済み入口から選ぶ。循環待ちにしない | IV-12、R7の通常完了後に次Runがない穴 | dependency pending は WAITING、impossible は BLOCKED。次 position は approved sequence の値だけ | `TR-READY-WAIT-DEPENDENCY`, `TR-READY-DEPENDENCY-IMPOSSIBLE`, `position_resolution` |


| ID | 守る確認 | 入力と期待結果 | 要件・不変条件 |
|---|---|---|---|
| CHK-22 | 引継ぎcommitは新Runの出発点だけ | `handover.status=valid`ならstarting commit一致・承認範囲内・new Runの3証拠が必要。途中commit単体では合格しない | R-20 / IV-06 |
| CHK-23 | 待ちresolverとrequires輪 | resolverは今待たれている正確なtargetを解く場合だけChange上限を超える。cycleはBLOCKED、後送り/取消で成立不能のwaitもBLOCKED | R-21 / IV-12 |
| CHK-24 | 取込み結果を不適合と混同しない | clean/conflict/failed/cancelled/unknownを別入力にする。conflictは承認位置とレビューへ戻り、失敗・中止は止める、unknown効果は再送せずRECOVERY。修正回数は増えない | R-22 / IV-01/04/08 |
| CHK-25 | 繰返し計数 | unreceivable出力retryと完了修正Run+機械再検査を各一回total returnへ加える。同一finding/checkが残ったときだけ同原因連続数を加える。計画上残るfinding・外部中断/no-attemptは増やさない | R-23 / IV-05 |
| CHK-26 | 終了済み証拠を保全 | 同じtarget digestで完了済みのレビュー/検査結果は再利用候補。targetが変わる・証拠snapshot不完全なら再利用しない | R-24 / IV-06 |
| CHK-27 | 現行・新値・一部pauseを同じ式で評価 | current quota/current transient/new transient/new transient-pauseは同じWF-18由来のcause inputを使い、case labelとprofile値/期待ruleを一致させる。pause/reenableの受理結果はprofile IDと本番policy snapshotの組で次の通常評価へ渡す。minor/close/deployも同じ規範で値だけを差替え、test-only overrideを本番認可にしない | R-25/R-29 / `POL-CURRENT-QUOTA`, `POL-CURRENT-TRANSIENT`, `POL-NEW-TRANSIENT`, `POL-NEW-TRANSIENT-PAUSED`, `PC-PAUSE-PATH`, `PC-REENABLE-PATH` |
| CHK-28 | reject/close/post-merge finding | 計画/PR rejectは承認済みreturn positionへのowner指示差戻しで修正回数に含めない。未merge closeはowner意図を確認。post-merge不足は旧PRへ戻さず一つの別是正Change | R-26 / IV-02/03 |
| CHK-29 | 未終了Runの分離証明 | 未終了Runがあるとき、作業面・branch・外部操作の三つ全てが別と証明できる場合だけ新しい書込を許す | R-27 / IV-07 |
| CHK-30 | 部分停止・再有効化・全体rollback | 4許可triggerをcontrol fixtureで各1件以上覆い、valid-triggerのunknown/stale/duplicate/contradictoryはpolicy envelopeでfail-closed。pause/reenableの受理値を次の通常評価へ渡す連続ケースを置く。unsupported trigger/subeventはbranch到達前にG-INPUT/INVALID_INPUTのlifecycle envelopeへ送る。実際のconfig変更・即時process stopは別設計/実装 | R-29 / `PC-PAUSE-PATH`, `PC-REENABLE-PATH`, `PC-WHOLE-ROLLBACK`, `PC-CONTROL-*`, `PC-UNSUPPORTED-TRIGGER`, `POL-NEW-TRANSIENT`, `POL-NEW-TRANSIENT-PAUSED` |
| CHK-31 | 故障時承認は一回・狭いscope | 故障ID、対象、代替、終了条件、消費回数を照合し、scope変更/別故障/終了後には再利用しない。capacity上限の待ち解除例外は別条件で確認 | R-31 / IV-03 |
| CHK-32 | merge後close/deployment acceptance | merge後の検証前配備なし。必要配備はその受入後だけclose。省略と後日要求を区別し、後日要求のChange identityはowner決定待ち | R-32 / IV-02/03 |
| CHK-33 | version-bound runner evidence | executor・CLI版・modeを版別契約記録のID/digestへ束縛し、許可操作、hook、出力形、終端信号の証拠を起動前に照合する。正常run中に見た `rate_limit_event` や終了コード/出力ファイルだけをquota/成功の証拠にしない | R-33 |
| CHK-34 | 入力freshness / interface contract | stale source、command typo、欠落receipt/plan/TestDesign binding、run/receipt状態不一致をpassにしない。詳細なadapter/runner処置はこの規範に埋め込まない | R-01/R-24/R-33 |
| CHK-35 | selector値を元記録へ一括束縛 | 全guardの適用/通過条件、全transition rule、policy-control共通要件/acceptance ruleのselector pathにbindingを要求する。WAITING entryのwait kind、認可原本のkind、承認済み計画、policy snapshot/要求・消費記録等との食い違い・照合不能は規則選択前に止める。値は決定論的collectorが作り、AIが分類しない | `G-FACT-BINDING`, `input_contract.selector_binding_contract` |
| CHK-36 | 停止latch後のイベントを通さない | stop request後のRun完了は評価へ送らずPAUSEDへ移す。evaluation、automatic resume、quota recovery、conversation start、別のowner decisionはlatchを保ち、owner認可済みresumeだけが解除する。2段以上のfixtureを確認する | `stop_latch_contract`, `TR-STOP-LATCH-*`, WF-28 sequences |
| CHK-37 | stop artifactを直すRunだけを限定して開始 | 通常起動は不正artifactで拒否する。同じartifactに束縛したowner認可済みrepair operationだけを起動し、修復Run完了後も通常工程を進めず再照合を要求する | CMT-02 repair path, `TR-BLOCKED-STOP-ARTIFACT-REPAIR-START` |

## 既存50遷移の AI 案

`通す` は規範の全guardを満たす入力に対する候補、`禁止` は当該の直接遷移を許さない案、`対象外` はこのChange lifecycleが状態遷移として決めない案。いずれもowner未承認のAI案。as-isの記述と根拠は `issue_pipeline/as-is-pfd-gap.md` §3.1–3.3 を参照。後段の50 ID別表に、旧経路の詰まりと提案案の成立理由を記す。加えて`replay-cases.json`の各proposalにcase/variant/subcase/base-variantのexact pointer selector、出力projection、proposal-fit rationaleを結ぶ。expectedは案であって再生済みではない。

| ID | AI案 | 根拠・受け持つ設計 | 平文説明 |
|---|---|---|---|
| F0 | 通す | S0 read-only入口、CHK-03/15 | 調査は範囲内の読取りとして始められる。製品変更は認可後まで始めない。 |
| Fa | 対象外 | 任意 adviser、read-only。工程 state は変えない | 相談そのものは Change の進捗ではない。相談結果を採るなら通常の入力として評価する。 |
| F1 | 通す | `TR-READY-START`, CHK-03/18 | 有効な着手認可、計画、依存、作業場所、共有実行先を確認してから始める。 |
| F1b | 禁止 | F1 のbase/依存束縛、CHK-01 | stacked PR の基準が統合済み・現在と確かめられない初回着手は止める。 |
| F2 | 通す | `TR-READY-START`, reviewer role/receipt boundary | S0/1aのplan-reviewer roleとsource receiptが結び付いたreview dispatchだけを開始する。 |
| F3 | 通す | S0→S1 の承認済み順、CHK-21 | 1aの合格と着手条件がそろえば計画工程へ進める。 |
| F4 | 通す | S5/レビュー境界、CHK-12/13 | 計画レビューは設計との整合と全必須結論を確認してから進める。 |
| F5 | 通す | owner authorization + S6、CHK-03/21 | 計画・分割の承認後に、束縛した作業単位の検証手段を作る。 |
| F6 | 通す | `TR-READY-START`, `facts.plan.review_boundaries`, CHK-11/12/15 | S6/WU-1のTestDesign review boundaryに結ばれたpr-reviewerだけを開始する。 |
| F7 | 通す | S6→S7 sequence, WU-bound TestDesign receipt, CHK-10/21 | 必須TestDesign receiptが同じWUに束縛された場合だけissue-implementerをS7へ進める。 |
| F8 | 通す | S8 review pass→S9, CHK-11–15 | S8/WU-1のPR review結果が対象版と必須sliceへ結び付いた場合だけS9へ進める。 |
| F9 | 通す | `TR-WAIT-MERGE-APPLIED`, `TR-POST-MERGE-PASS-*` | ownerのmerge-applied観測をcandidate digestで照合し、S9 post-integration評価後に完了する。 |
| F10 | 通す | S6→S7 work-unit repeat, `position_resolution`, CHK-21 | 前の作業単位が終わったら、同じChange内の次単位へ計画順に進める。 |
| F10' | 禁止 | 1 Change : 1 PR の候補、CHK-03/21 | 同じChangeの次単位を別PRとして並行に切り出さない。計画変更なら止めて承認を取り直す。 |
| F11 | 対象外 | ST/IT-TCのコード配置と担当roleは検証設計の契約 | S6の状態は扱うが、`tests/<tool>/` への実装責務はここで割り当てない。 |
| R1 | 通す | `TR-EVAL-FAIL-IN-SCOPE`, CHK-05/06 | 1a由来のfinding cause position=S1を正確に使い、許可範囲内の修正へ戻す。 |
| R2 | 禁止 | `G-ROLE`, actor/phase contract, CHK-03/10 | S1のrequired role=ac-designerにPR後専用issue-fixerを置く経路を止める。 |
| R3 | 通す | review receipt bound to target digest, CHK-11/15 | 直した対象版を指定して新しい独立レビューを行う。 |
| R4 | 通す | approved plan correction + new Run, CHK-03/05 | 計画の不適合を正規の計画担当が再著作し、承認範囲を再確認する。 |
| R5 | 通す | earliest invalid position, CHK-05/15 | 計画で上流の要求改訂が必要と分かったら、その上流工程から再評価する。 |
| R5' | 通す | approved sequence, CHK-21 | 上流改訂の合格後、計画を再評価してから先へ進める。 |
| R6 | 通す | S6 correction, CHK-10/15 | 検証手段の不備はその責務の位置に戻し、実装前に合格させる。 |
| R7 | 禁止 | `G-ROLE`, S6/S7 role/phase boundary, CHK-10 | S7のrequired role=issue-implementerにissue-fixerを置く2b継続を止める。 |
| R8 | 通す | `TR-EVAL-FAIL-IN-SCOPE`, CHK-05/07 | PRレビュー指摘の許可済み範囲だけを是正し、上限後はownerへ返す。 |
| R9 | 通す | reviewer re-run + current digest, CHK-11–15 | 是正後は新しい差分束縛で再レビューする。旧レビュー結果を流用しない。 |
| R10 | 禁止 | `TR-EVAL-FAIL-OUT-OF-SCOPE`, CHK-03/05 | 計画外の変更をそのまま実装しない。計画変更または新Changeの認可を待つ。 |
| R11 | 通す | S6 re-entry before S7, CHK-10/15 | 検証設計不足が確定したらS6を直してから実装を再評価する。 |
| R12 | 通す | repair accounting, CHK-06–08 | 是正と再レビューを繰り返せるが、完了した不適合修正だけ数え、有限上限でownerへ知らせる。 |
| R13 | 通す | output schema + CHK-09/15 | 有効な構造化レビューだけを受理する。欠落や不完全は合格にせず、不適合入力として扱う。 |
| R14 | 対象外 | handoff path/transport interface; state outcome only | 成果のどの場所へ転記するかは遷移規範で決めない。必要記録が読めないなら入力を有効としない。 |
| R15 | 通す | `TR-EVAL-REPAIR-LIMIT-REACHED`, CHK-07/08 | 停滞・上限の根拠がそろったら自動修正を止め、理由をownerへ通知する。 |
| S1 | 通す | `TR-STOP-AUTO-WAIT`, OP-1X/7, CHK-07 | Codex上限が観測され同等の実行役が確認できたときだけ待機・再開を候補にする。実機同等性は未確認。 |
| S2 | 通す | bound retry/new run, CHK-07/17 | fixerの再試行も対象・上限・実体照合を束縛する。role契約とCLI証拠は別途必要。 |
| S3 | 通す | `TR-RUN-TERMINATION-UNKNOWN`, `TR-RECOVERY-*`, OP-1C | handoff前停止で終了不明なら先にRECOVERY。終了確認・証跡・上限がそろう場合だけ次Runを許す。 |
| S4 | 通す | `TR-STOP-AUTO-WAIT`, termination/effect/cause facts | quota stop cause、termination confirmed、external effect absent/reconciledの組でbounded waitへ進む。 |
| S5 | 通す | target digest + new Run, CHK-15 | 上限後も対象・branch・入力を再束縛できれば同じ位置を再開する。現行CLI経路は未確認。 |
| S6 | 通す | `TR-BLOCKED-OWNER-RESOLVED`, CHK-03/04 | owner decision後に発行されaction/targetへ束縛された新認可を確認して同じpositionを再開する。 |
| S7 | 通す | pause/block resume, CHK-04/19 | 矛盾やowner判断後は有効な決定を受け取り、確定済み位置から再開する。 |
| S8 | 禁止 | trigger contract, `G-INPUT`, CHK-16 | SendMessage/resume_requestedを許可triggerとして受けず、G-INPUTで止める。 |
| S9 | 禁止 | `G-RUN` + isolated work area, CHK-16 | 解放済みworktreeやmain checkoutを、古いRunの再開先にしない。 |
| S10 | 禁止 | intent boundary + CHK-03/16 | background完了だけで未認可のRunを自動で起動しない。 |
| S11 | 通す | durable position + `conversation_started`, OP-3 | `run_in_background`は`/exit`時に停止・背後へ移動・会話継続の選択を求め、回答まで処理が続く。画面を閉じるとSIGTERMで1秒以内に停止。`setsid`は`/exit`後も画面を閉じた後も継続。各1回で、Windows全窓closeと背後へ移動選択後は未確認。次会話では実際の終端・外部効果を入力し、閉じ方から推定しない。 |
| S12 | 通す | `G-UNKNOWN-RUN`, CHK-16 | 未終了の別Runがあっても、作業面・branch・外部操作の分離を観測できる時だけ開始する。 |
| S13 | 通す | RECOVERY + new binding, CHK-17 | adopt失敗後は対象を再照合し、安全な束縛ができるまで書き込まない。 |
| S14 | 通す | `TR-RECOVERY-*`, CHK-17 | abort後に副作用・作業面を照合してから同じ操作の再送可否を決める。 |
| S15 | 通す | durable evidence before release, OP-6 | 評価passには対象digestに結び付いた永続証拠を要求する。release自体の実行intentはこの定義に置かず、caller/方式設計の境界とする。 |
| S16 | 禁止 | binding digest mismatch, CHK-15 | 1回の束縛済みdispatchで入力を書き換えて二度目の実行をしない。新しいRunと束縛を作る。 |
| S17 | 通す | G-INPUT/G-UNKNOWN-RUN + `BLOCKED`, CHK-16 | 残留を確認できない間は全書込を止め、外部の手作業で帳消しにしない。 |
| S18 | 通す | RECOVERY + fresh binding, OP-1C/2/6 | handoff前停止を、終了証拠と結果束縛を確かめてから復旧する。原因・PC停止は未確認ならunknownのまま。 |
| S19 | 通す | new `run_id` and same read-only role, `G-RUN`, CHK-15 | quota stop後のread-only roleを保った新Run IDだけを通し、同ID再利用・role変更は拒否する。 |

### 旧経路の詰まりと提案経路の成立理由

次表は `issue_pipeline/as-is-pfd-gap.md` §2–3 に記録されたas-isの gate／運用ギャップと、上表の提案案をIDごとに接続する。ここで「通す」は全guardを満たした場合の提案であり、再生済みを意味しない。Fa/F11は「旧経路の詰まりなし／対象外の理由」を明記する。

| ID | 旧手順で詰まる点 | 提案側の成立理由／対象外理由 |
|---|---|---|
| F0 | 旧PFDにinvestigationの専用stateはなく、通常のdispatch状態とread-only調査が混在する。 | read-only入口として扱い、後の製品変更だけを認可・工程評価へ送る。 |
| Fa | 旧経路の詰まりなし／対象外：任意adviser相談はas-isでも工程を進めない。 | 外部eventもstate変化も作らず、採用結果だけ通常入力として評価する。 |
| F1 | managed dispatchの初回base束縛とblocker照合が個別gateに分かれ、全入力を一つの開始判断へ結べない。 | `TR-READY-START` が認可・計画・依存・実行先・容量のsnapshotを一度に評価する。 |
| F1b | stacked初回1aはbaseが統合済み・currentか証明できずPHASE_TARGETで止まる。 | `facts.base.current=true`をTR-READY-STARTの必須条件にする。falseはFB-OTHER/BLOCKED、unknownはUNKNOWN_GUARDでstart intentなし。base更新後は新snapshotで再評価する。 |
| F2 | 1a→plan-reviewerのread-only review dispatchはwriter receipt/source bindingから分離している。 | S0のplan-reviewer boundaryとprerequisite/source receiptが揃ったstart inputを用意し、role-bound review dispatchを照合する。 |
| F3 | 計画担当のisolation-only入口には前段receiptがあるが、Change位置との前進判断は明示状態でない。 | approved sequenceの次位置と必須review境界を入力として工程順に進む。 |
| F4 | plan reviewの結果取込みと計画内容の再評価が別運用で、計画の全結論を確認するgateがない。 | plan review境界と全必須結論を満たした場合だけS5相当の次位置へ進む。 |
| F5 | owner承認後のtest-writer dispatchにapproval/receipt束縛はあるが、検証設計完了と後続実装の接続が手順依存。 | approved work unitとS6/S7 sequenceを照合し、検証手段から実装へ進める。 |
| F6 | TestDesign単独review boundaryはrole/phase/work-unitのreceipt束縛が手順依存。 | S6/WU-1のpr-reviewer boundaryとreceiptを明示し、該当roleのreview startを照合する。 |
| F7 | 2a clean後のTestDesign receiptが同一work unitの2b entryへつながる保証が手順依存。 | S6/WU-1のrequired review boundary、prerequisite receipt、source bindingをそろえてissue-implementerのS7/WU-1 startを照合する。 |
| F8 | 2b→PR reviewer後、古いtargetや欠落sliceのままS9へ進む可能性がある。 | S8/WU-1のpr-reviewer result、required slice、target bindingが揃ったphase exitだけがS9へ進む。 |
| F9 | merge requestからowner mergeと統合後検証の接続が明示state列になっていない。 | ownerのmerge-applied、owner actor、matching candidate digestを観測したときS9/post_integrationへ移り、post-merge passを別caseで確認する。 |
| F10 | 複数work unitの反復がdispatchごとのrole/handoffに分かれ、次単位を選ぶ順序がcaller依存。 | `facts.plan.next_position` とapproved sequenceを使い、同じChange内で順に反復する。 |
| F10' | 一つのChangeを複数PRへ分けるとowner認可・position・capacityの束縛が分散する。 | 同一Change/PR境界を保ち、範囲変更が要る場合は旧認可で進めず止める。 |
| F11 | 旧経路の詰まりなし／対象外：S6の状態遷移ではなく、test code locationとrole割当の責務分担である。 | lifecycle位置はS6に残し、`tests/<tool>/`配置の決定は検証設計契約へ委ねる。 |
| R1 | 1a correctionのmanaged initial bindingはadvanced base/HEAD不一致で拒否される。 | S8評価のcause_position=S1を指定し、その要求修正位置へ戻るdecisionを照合する。 |
| R2 | issue-fixerは1a correctionで形状gateを通り得るが、後続1b continuationは最新owner/roleで拒否する。 | S1 required role=ac-designerとactor role=issue-fixerの不一致をG-ROLEでBLOCKEDにする。 |
| R3 | 是正後に旧レビュー結果が残り、修正対象版と再レビューの束縛が弱い。 | 新しいtarget digestに結び付いた独立reviewを必須にして再評価する。 |
| R4 | 計画修正後の継続検査がowner/receipt条件で止まり、代行へ迂回しやすい。 | approved plan positionへ戻し、計画担当の再著作と再承認を要求する。 |
| R5 | 上流要求の変更が必要でも、managed初回base束縛が作業面不一致で止める。 | 最も早い無効positionへ戻し、上流成果を直して後続を再評価する。 |
| R5' | 代行で1a修正を通すと最新owner不一致で1b再評価が拒否される。 | approved sequenceを上流から順に通し、必要なreview/owner境界を再確認する。 |
| R6 | S6検証設計の手戻りはtest-writer継続検査条件を満たさず、復帰先が運用迂回に依存する。 | 検証設計positionへ戻し、S7実装前に検査手段を再合格させる。 |
| R7 | fixerはPR前の2a correctionで形状gateを通り得るが、後続2b implementer continuationをrole/owner gateが拒否する。 | S7 required role=issue-implementerとactor role=issue-fixerの不一致をG-ROLEでBLOCKEDにする。 |
| R8 | reviewer findingはfixer経路へ流せるが、scope・severity・回数上限が一体に照合されない。 | approved scope/minor/authorization/finite total return guardを満たす差戻しだけを許す。 |
| R9 | 再レビューreceiptが古いtargetへ結び付くと、修正済み差分を再評価した証明にならない。 | 修正後target digestと新しい独立reviewを束縛する。 |
| R10 | implementerの計画外発見は計画変更を伴うが、同じdispatchで実装するとapproval範囲を越える。 | out-of-scopeをBLOCKEDにし、計画変更または新Changeのowner認可を待つ。 |
| R11 | test-writerの継続検査は直前roleがchange-plannerでないと拒否し、計画外代行を許さない。 | 正規S6 positionへ戻し、phase/role receiptを揃えてから再開する。 |
| R12 | 旧手順はreview/修正roundを有限の共通回数として止める契約を持たず、反復が続き得る。 | 完了修正+機械再検査のtotal returnと同一finding streakを分け、上限を設ける。 |
| R13 | review出力の欠落・形不正・終了不明が同じ処理に見え、pass判定へ混ざる余地がある。 | received-malformed、unreceivable、unknown terminationを別入力とruleに分ける。 |
| R14 | 成果転記先はhandoff transportの責務であり、遷移だけではどのreceiptを読むか決まらない。 | 旧経路の詰まりなし／対象外：transportを規範化せず、必須receiptが無効なら入力guardで止める。 |
| R15 | 同じfindingの停滞や修正総数の上限を判断する永続counter契約がない。 | count semanticsをdurable observationにし、limit到達をBLOCKED/owner通知にする。 |
| S1 | StopFailureのrate_limit観測だけでは真のquota終端・同等executor・同品質を確定できない。 | cause/termination/effect/qualityを別々に確認し、確認済み条件だけをprofileで許す。 |
| S2 | fixer retryのbound operation/effect照合と有限上限が分離しており、同操作の盲目的再送を防げない。 | operation ID/effect snapshotとlimitを確認し、新しい束縛のretry intentだけを返す。 |
| S3 | handoff前にRunが止まるとterminal receiptがなく、後続が完了扱いする危険がある。 | termination unknownをRECOVERYにし、実体照合後まで次Runを許さない。 |
| S4 | quota stopでは終了確認と外部効果の有無を分けて観測する契約が薄い。 | run_finishedでquota cause、termination confirmed、effect absent/reconciledを全て確認してからbounded automatic-resume waitへ入る。 |
| S5 | quota後のcontinuation commitが新しいRunの出発点か成果かを旧手順は一意に区別しない。 | handover commit、approved range、新Run identityをそろえ、commit単体をpassにしない。 |
| S6 | permission/scope STOP後のowner判断だけでは旧認可を再利用し得る。 | BLOCKED/owner_decision_observed後に発行されたaction/target-bound authorizationだけが同じpositionのresumeを通す。 |
| S7 | stop requestとrun終端が別観測なのにPAUSEDへ進む条件が一つに固定されていない。 | requestだけではRUNNING、確認済み終端でPAUSED、deadline超過/不明はRECOVERYにする。 |
| S8 | gate外のSendMessage再開には規範のtrigger/subevent契約が適用されない。 | send_message/resume_requestedはouter trigger contractに違反し、policy/transition ruleより先にG-INPUT/BLOCKEDとなる。 |
| S9 | release済みworktreeの再利用は古いRunと新targetの混同を招く。 | fresh bindingとwork-area isolationを要求し、同一Runの再開先にしない。 |
| S10 | background完了による自動再開はowner intentやfresh inputを飛ばし得る。 | background eventを新規triggerにせず、許可triggerで観測・再認可してから進める。 |
| S11 | 閉じ方と起動方法でRunの観測結果が異なる。`run_in_background`は`/exit`時に選択待ち、画面closeで停止。`setsid`は`/exit`・画面close後も継続（各1回）。Windows全窓closeと背後へ移動選択後は未確認。 | conversation_started時にそのRunのdurable terminal/effect observationを照合し、閉じ方だけから継続を推定しない。 |
| S12 | 台帳外live agentは旧残留gateで検出されても通常の解放対象にならない。 | unknown Runのwork area/branch/operation分離を3証拠で確認するまで新規writeをblockする。 |
| S13 | adopt失敗はbranch/operation効果が不明な場合があり、再実行が重複副作用になる。 | operation IDとeffect absent/applied/unknownを分け、unknownをRECOVERYにする。 |
| S14 | abort後の作業面・外部効果を一緒に照合する再送条件が明示されていない。 | absentだけbounded retry、appliedは評価、unknownは再送なしとする。 |
| S15 | handoff/receipt永続化前のreleaseは成果と実行面の対応を失わせる。 | durable evidenceとtarget digestがそろうevaluation passを許す。release intentは定義にないため、実releaseの副作用境界はcaller/方式設計へ残す。 |
| S16 | 一回束縛したdispatch入力の途中変更を、新旧bindingどちらで扱うか不明。 | digest mismatchを拒み、新Run/新bindingからやり直す。 |
| S17 | RESIDUE/LEDGER_ERROR/unknown時のstale entryは全dispatchを止める。 | trusted_runを先にtrueにした独立variantでledger statusだけを変え、statusごとにG-UNKNOWN-RUN/BLOCKED/no-intentを照合する。 |
| S18 | handoff前停止では終了・副作用・子processの状態が未確定で、再開位置を選べない。 | recovery snapshotを要求し、原因/effect不明のまま書込を開始しない。 |
| S19 | read-only quota stopの再dispatchには新しいrun_idが必要で、同じread-only roleを保つ。 | quota_recovered/S8/WU-1でcurrent_run_id≠previous_run_idかつcurrent/previous role=pr-reviewerを通し、同一IDやrole変更はG-RUNで止める。 |

## 50遷移のexact fixture selectorと期待projection

`replay-cases.json` の `fixture_bindings[]` がmachine selector/期待値の正本。下表は各bindingをID単位で表示したもの。期待値はAI案のfixture assertionであり、状態再生の実績ではない。各区分は未承認。`input_case_ids`は表示用summaryに限る。

| ID | exact selector / expected projection / fit |
|---|---|
| F0 | `WF-01@/wf_cases/0`; expected@`/wf_cases/0/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S0/WU-1/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: read-onlyからの通常開始に対応する有効な入口decisionを照合する。 |
| Fa | `scope SCOPE-Fa@/scope_cases/0`; expected@`/scope_cases/0/expected` → result=scope_noop; rule=null; fallback=null; guard=null; state="READY"; position=S0/WU-1/pre_integration; intent=null; reason=null; counters={}; fit=supports: adviser相談はeventを作らないscope-noopを期待する。 |
| F1 | `WF-01@/wf_cases/0`; expected@`/wf_cases/0/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S0/WU-1/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: 認可・計画・依存・作業先がそろう通常着手decisionを照合する。 |
| F1b | `WF-01@/wf_cases/0`; expected@`/wf_cases/0/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S0/WU-1/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: current baseの初回1aはstartし、current証明がfalseなら同じstart入口がFB-OTHER/BLOCKEDで止まる対照を照合する。区分案はowner未承認。<br>`WF-01@/wf_cases/0#variant:initial-stacked-base-not-current@/wf_cases/0/variants/0`; expected@`/wf_cases/0/variants/0/expected` → result=fallback; rule=null; fallback="FB-OTHER"; guard=null; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="show_owner_decision"; reason="NO_SAFE_RULE_MATCH"; counters={}; fit=supports: stacked初回でbase.current=falseならTR-READY-STARTを選ばず書込intentなしにする。区分案はowner未承認。 |
| F2 | `WF-01@/wf_cases/0#variant:initial-1a-reviewer-start@/wf_cases/0/variants/1`; expected@`/wf_cases/0/variants/1/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S0/∅/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: S0/1aのplan-reviewer roleとsource/prerequisite receiptを束ねたreviewer startを照合する。区分案はowner未承認。 |
| F3 | `WF-13@/wf_cases/12#variant:approved-entry-to-s1@/wf_cases/12/variants/0`; expected@`/wf_cases/12/variants/0/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S1/WU-1/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: approved sequenceに沿うS0からS1へのpositive phase-exitを照合する。 |
| F4 | `WF-13@/wf_cases/12#variant:plan-review-to-s6@/wf_cases/12/variants/1`; expected@`/wf_cases/12/variants/1/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: 計画レビュー合格後に承認順のS6へ進むpositive decisionを照合する。 |
| F5 | `WF-13@/wf_cases/12#variant:plan-review-to-s6@/wf_cases/12/variants/1`; expected@`/wf_cases/12/variants/1/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: 承認済み計画からS6の検証設計positionへ進むpositive decisionを照合する。 |
| F6 | `WF-01@/wf_cases/0#variant:wu1-testdesign-reviewer-start@/wf_cases/0/variants/2`; expected@`/wf_cases/0/variants/2/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S6/WU-1/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: S6/WU-1のTestDesign review boundaryに結ばれたpr-reviewer startを照合する。区分案はowner未承認。 |
| F7 | `WF-01@/wf_cases/0#variant:wu1-implementer-start-with-testdesign-receipt@/wf_cases/0/variants/3`; expected@`/wf_cases/0/variants/3/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S7/WU-1/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: S6/WU-1のrequired TestDesign receiptとsource bindingがそろった後、issue-implementerがS7/WU-1を始めるdecisionを照合する。区分案はowner未承認。 |
| F8 | `WF-13@/wf_cases/12#variant:pr-review-pass-s8-to-s9@/wf_cases/12/variants/3`; expected@`/wf_cases/12/variants/3/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S9/∅/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: S8/WU-1のpr-reviewer boundaryがpassしたphase exitだけがS9へ進むdecisionを照合する。区分案はowner未承認。 |
| F9 | `WF-24@/wf_cases/23#variant:owner-merge-applied-candidate-match@/wf_cases/23/variants/1`; expected@`/wf_cases/23/variants/1/expected` → result=selected_rule; rule="TR-WAIT-MERGE-APPLIED"; fallback=null; guard=null; state="EVALUATING"; position=S9/∅/post_integration; intent="verify_integrated_version"; reason="OWNER_MERGE_OBSERVED"; counters={}; fit=supports: ownerによるapplied mergeとcandidate digest一致からS9/post_integration評価へ進むpositive decisionを照合する。区分案はowner未承認。<br>`WF-23@/wf_cases/22`; expected@`/wf_cases/22/expected` → result=selected_rule; rule="TR-POST-MERGE-PASS-NO-DEPLOY"; fallback=null; guard=null; state="COMPLETED"; position=S9/WU-1/post_integration; intent="complete_and_close_change"; reason="POST_INTEGRATION_ACCEPTED_NO_DEPLOYMENT"; counters={}; fit=supports: 統合後評価がpassしdeployment不要の場合のclose/complete decisionを照合する。区分案はowner未承認。 |
| F10 | `WF-20@/wf_cases/19`; expected@`/wf_cases/19/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S6/WU-2/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: 同一Change内の次work unitをapproved next_positionから選ぶdecisionを照合する。 |
| F10' | `WF-20@/wf_cases/19#variant:separate-unapproved-pr-for-next-unit@/wf_cases/19/variants/0`; expected@`/wf_cases/19/variants/0/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-AUTH"; state="BLOCKED"; position=S7/WU-1/pre_integration; intent="none"; reason="AUTHORIZATION_INVALID"; counters={}; fit=supports: 別PRの認可が無い場合にG-AUTHで書込を拒むdecisionを照合する。 |
| F11 | `scope SCOPE-F11@/scope_cases/1`; expected@`/scope_cases/1/expected` → result=scope_noop; rule=null; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent=null; reason=null; counters={}; fit=supports: test code配置とrole責務はlifecycle invocationを作らないscope-noopを期待する。 |
| R1 | `WF-26@/wf_cases/25#variant:requirements-correction-to-s1@/wf_cases/25/variants/3`; expected@`/wf_cases/25/variants/3/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S1/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: S8評価の不適合cause_position=S1を読み、1aの要求修正位置へ戻すdecisionを照合する。区分案はowner未承認。 |
| R2 | `WF-04@/wf_cases/3#variant:fixer-at-1a-role-phase-mismatch@/wf_cases/3/variants/0`; expected@`/wf_cases/3/variants/0/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-ROLE"; state="BLOCKED"; position=S1/WU-1/pre_integration; intent="none"; reason="ROLE_PHASE_MISMATCH"; counters={}; fit=supports: S1/1aのrequired role=ac-designerにissue-fixerを置いたrole/phase mismatchをG-ROLEで止める。区分案はowner未承認。 |
| R3 | `WF-17@/wf_cases/16`; expected@`/wf_cases/16/expected` → result=selected_rule; rule="TR-WAIT-INPUT-CHANGED"; fallback=null; guard=null; state="READY"; position=S8/WU-1/pre_integration; intent="create_fresh_binding_and_re_evaluate_without_reusing_old_evidence"; reason="WAIT_INPUT_OR_TARGET_CHANGED"; counters={}; fit=supports: 対象入力変更後は旧証拠を使わずfresh bindingで再評価するdecisionを照合する。 |
| R4 | `WF-26@/wf_cases/25#variant:plan-correction-to-s5@/wf_cases/25/variants/2`; expected@`/wf_cases/25/variants/2/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S5/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: 計画位置S5への承認済み範囲内correction re-entryを照合する。 |
| R5 | `WF-26@/wf_cases/25#variant:requirements-correction-to-s1@/wf_cases/25/variants/3`; expected@`/wf_cases/25/variants/3/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S1/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: 最も早いinvalid requirement position S1へ戻すdecisionを照合する。 |
| R5' | `WF-13@/wf_cases/12#variant:plan-review-to-s6@/wf_cases/12/variants/1`; expected@`/wf_cases/12/variants/1/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: 上流改訂の再評価後、承認済みsequenceでplan review positionへ進むdecisionを照合する。 |
| R6 | `WF-26@/wf_cases/25#variant:verification-design-correction-to-s6@/wf_cases/25/variants/4`; expected@`/wf_cases/25/variants/4/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: 検証設計のcause_position S6へ戻し、実装前に再評価するdecisionを照合する。 |
| R7 | `WF-04@/wf_cases/3#variant:fixer-at-2b-role-phase-mismatch@/wf_cases/3/variants/1`; expected@`/wf_cases/3/variants/1/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-ROLE"; state="BLOCKED"; position=S7/WU-1/pre_integration; intent="none"; reason="ROLE_PHASE_MISMATCH"; counters={}; fit=supports: S7/2bのrequired role=issue-implementerにissue-fixerを置いたrole/phase mismatchをG-ROLEで止める。区分案はowner未承認。 |
| R8 | `WF-26@/wf_cases/25`; expected@`/wf_cases/25/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S7/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: scope内/minor/authorizedなreview findingを修正positionへ戻すdecisionを照合する。 |
| R9 | `WF-17@/wf_cases/16`; expected@`/wf_cases/16/expected` → result=selected_rule; rule="TR-WAIT-INPUT-CHANGED"; fallback=null; guard=null; state="READY"; position=S8/WU-1/pre_integration; intent="create_fresh_binding_and_re_evaluate_without_reusing_old_evidence"; reason="WAIT_INPUT_OR_TARGET_CHANGED"; counters={}; fit=supports: 是正後のtarget changeで旧review evidenceを再利用せずfresh bindingを作るdecisionを照合する。 |
| R10 | `WF-03@/wf_cases/2`; expected@`/wf_cases/2/expected` → result=selected_rule; rule="TR-EVAL-FAIL-OUT-OF-SCOPE"; fallback=null; guard=null; state="BLOCKED"; position=S7/WU-1/pre_integration; intent="request_plan_change_or_new_change"; reason="NONCONFORMANCE_OUTSIDE_APPROVED_SCOPE"; counters={}; fit=supports: scope外findingをBLOCKEDにしplan change/new Changeを要求するdecisionを照合する。 |
| R11 | `WF-26@/wf_cases/25#variant:verification-design-correction-to-s6@/wf_cases/25/variants/4`; expected@`/wf_cases/25/variants/4/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: 実装再開前にS6検証設計へ戻すcorrection decisionを照合する。 |
| R12 | `WF-26@/wf_cases/25`; expected@`/wf_cases/25/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; fallback=null; guard=null; state="READY"; position=S7/WU-1/pre_integration; intent="resume_authorized_correction"; reason="PRE_INTEGRATION_NONCONFORMANCE"; counters={}; fit=supports: limit未到達のauthorized correctionは再開候補となるpositive decisionを照合する。<br>`WF-05@/wf_cases/4#variant:completed-before-limit@/wf_cases/4/variants/0`; expected@`/wf_cases/4/variants/0/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; state="READY"; intent="resume_authorized_correction"; fit=supports: completed回数のlimit直前。<br>`WF-05@/wf_cases/4#variant:total-before-limit@/wf_cases/4/variants/2`; expected@`/wf_cases/4/variants/2/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; state="READY"; intent="resume_authorized_correction"; fit=supports: total returnのlimit直前。<br>`WF-05@/wf_cases/4#variant:same-cause-before-limit@/wf_cases/4/variants/3`; expected@`/wf_cases/4/variants/3/expected` → result=selected_rule; rule="TR-EVAL-FAIL-IN-SCOPE"; state="READY"; intent="resume_authorized_correction"; fit=supports: same-cause streakのlimit直前。
| R13 | `WF-02@/wf_cases/1`; expected@`/wf_cases/1/expected` → result=selected_rule; rule="TR-RUN-FINISHED-MALFORMED"; fallback=null; guard=null; state="EVALUATING"; position=S7/WU-1/pre_integration; intent="classify_as_nonconformance"; reason="RECEIVED_OUTPUT_CONTRACT_FAILED_IS_NONCONFORMANCE"; counters={}; fit=supports: 受取後のmalformed outputは不適合としてEVALUATINGへ送るdecisionを照合する。<br>`WF-02@/wf_cases/1#variant:unreceivable-within-limit@/wf_cases/1/variants/0`; expected@`/wf_cases/1/variants/0/expected` → result=selected_rule; rule="TR-RUN-OUTPUT-UNRECEIVABLE-RETRY"; fallback=null; guard=null; state="RUNNING"; position=S7/WU-1/pre_integration; intent="start_new_bound_run_same_position_same_quality"; reason="UNRECEIVABLE_OUTPUT_RETRY_WITHIN_LIMIT"; counters={"automatic_resume_retry_count":1,"total_return_count":1}; fit=supports: 受取不能は終端/証跡/品質確認後のlimited retry decisionを照合する。<br>`WF-02@/wf_cases/1#variant:termination-unknown@/wf_cases/1/variants/1`; expected@`/wf_cases/1/variants/1/expected` → result=selected_rule; rule="TR-RUN-TERMINATION-UNKNOWN"; fallback=null; guard=null; state="RECOVERY"; position=S7/WU-1/pre_integration; intent="reconcile_run_and_effect"; reason="RUN_TERMINATION_UNKNOWN"; counters={}; fit=supports: termination unknownはRECOVERYへ送るdecisionを照合する。 |
| R14 | `scope SCOPE-R14@/scope_cases/2`; expected@`/scope_cases/2/expected` → result=scope_noop; rule=null; fallback=null; guard=null; state="READY"; position=S6/WU-1/pre_integration; intent=null; reason=null; counters={}; fit=supports: handoff先/transport選択はlifecycle外でありeventなしscope-noopを期待する。 |
| R15 | `WF-05@/wf_cases/4`; expected@`/wf_cases/4/expected` → result=selected_rule; rule="TR-EVAL-REPAIR-LIMIT-REACHED"; state="BLOCKED"; intent="notify_owner_and_wait"; fit=supports: total return単独をlimitに到達させる。<br>`WF-05@/wf_cases/4#variant:completed-at-limit@/wf_cases/4/variants/1`; expected@`/wf_cases/4/variants/1/expected` → result=selected_rule; rule="TR-EVAL-REPAIR-LIMIT-REACHED"; fit=supports: completed回数到達。totalも到達し、単独分離できない。<br>`WF-05@/wf_cases/4#variant:same-cause-at-limit@/wf_cases/4/variants/4`; expected@`/wf_cases/4/variants/4/expected` → result=selected_rule; rule="TR-EVAL-REPAIR-LIMIT-REACHED"; fit=supports: same-cause streak到達。totalとcompletedも到達し、単独分離できない。
| S1 | `policy POL-CURRENT-QUOTA@/policy_cases/0; base WF-18@/wf_cases/17`; expected@`/policy_cases/0/expected` → result=selected_rule; rule="TR-WAIT-AUTO-RESUME"; fallback=null; guard=null; state="RUNNING"; position=S7/WU-1/pre_integration; intent="start_new_bound_run_from_durable_position"; reason="AUTO_RESUME_CONDITIONS_SATISFIED"; counters={"automatic_resume_retry_count":1}; fit=supports: current profileのquota-confirmed入力で自動再開可否とretry deltaを照合する。<br>`policy POL-NEW-PC_RESTART_CONFIRMED-PAUSED@/policy_cases/5; base WF-18@/wf_cases/17`; expected@`/policy_cases/5/expected` → result=selected_rule; rule="TR-WAIT-AUTO-DENIED"; fallback=null; guard=null; state="BLOCKED"; position=S7/WU-1/pre_integration; intent="notify_owner_and_wait"; reason="AUTO_RESUME_NOT_AUTHORIZED"; counters={}; fit=supports: new profileで一因だけpausedにした時は再開を拒むpolicy decisionを照合する。 |
| S2 | `CMT-02@/comment_cases/1`; expected@`/comment_cases/1/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-INPUT"; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="none"; reason="INVALID_INPUT"; counters={}; fit=supports: stop artifactの起動前binding拒否をRun failure/same-operation retryと分類せず、fixtureのrepair_pathで許可済み修復・owner解決後の新規起動を照合する。 |
| S3 | `WF-07@/wf_cases/6`; expected@`/wf_cases/6/expected` → result=selected_rule; rule="TR-RUN-TERMINATION-UNKNOWN"; fallback=null; guard=null; state="RECOVERY"; position=S7/WU-1/pre_integration; intent="reconcile_run_and_effect"; reason="RUN_TERMINATION_UNKNOWN"; counters={}; fit=supports: termination unknownをRECOVERY/reconcileへ送るdecisionを照合する。 |
| S4 | `WF-16@/wf_cases/15#variant:quota-stop-terminated-effect-absent@/wf_cases/15/variants/0`; expected@`/wf_cases/15/variants/0/expected` → result=selected_rule; rule="TR-STOP-AUTO-WAIT"; fallback=null; guard=null; state="WAITING"; position=S7/WU-1/pre_integration; intent="wait_until_policy_condition"; reason="CONFIRMED_RETRYABLE_STOP"; counters={}; fit=supports: quota cause、confirmed termination、external effect absent/reconciledをそろえてbounded waitへ進むdecisionを照合する。区分案はowner未承認。 |
| S5 | `WF-18@/wf_cases/17`; expected@`/wf_cases/17/expected` → result=selected_rule; rule="TR-WAIT-AUTO-RESUME"; fallback=null; guard=null; state="RUNNING"; position=S7/WU-1/pre_integration; intent="start_new_bound_run_from_durable_position"; reason="AUTO_RESUME_CONDITIONS_SATISFIED"; counters={"automatic_resume_retry_count":1}; fit=supports: durable positionからquality-preserving new Runを始めるauto-resume decisionを照合する。<br>`WF-19@/wf_cases/18`; expected@`/wf_cases/18/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S7/WU-1/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: valid outputとpass後のautomatic retry counter resetを照合する。 |
| S6 | `WF-04@/wf_cases/3#variant:blocked-owner-decision-new-auth-resume@/wf_cases/3/variants/2`; expected@`/wf_cases/3/variants/2/expected` → result=selected_rule; rule="TR-BLOCKED-OWNER-RESOLVED"; fallback=null; guard=null; state="READY"; position=S7/WU-1/pre_integration; intent="continue_after_authorized_decision"; reason="BLOCKER_RESOLVED_AND_CURRENT"; counters={}; fit=supports: BLOCKEDからowner decision後に発行されたaction/target-bound authorizationで同じpositionへresumeするdecisionを照合する。区分案はowner未承認。 |
| S7 | `WF-28@/wf_cases/27` 全18 variantsと2つのevent_sequencesを照合する。target一致のRUNNINGは`TR-STOP-REQUESTED`でlatchを永続化し、同一Runの終了確認までRUNNING/RECOVERYに留める。READY/EVALUATING/WAITING/BLOCKED/PAUSEDは`TR-STOP-REQUEST-NO-LIVE-RUN`で即時PAUSED。target未解決はBLOCKED+latch、対象外は現state維持、認可無効はG-AUTHで停止する。停止後の連鎖イベントはlatchで抑え、認可済みresumeだけが解除する。
| S8 | `WF-22@/wf_cases/21#variant:send-message-resume-not-a-trigger@/wf_cases/21/variants/1`; expected@`/wf_cases/21/variants/1/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-INPUT"; state="BLOCKED"; position=S7/WU-1/pre_integration; intent="none"; reason="INVALID_INPUT"; counters={}; fit=supports: SendMessage/resume_requestedは許可trigger/subeventでなくG-INPUT/BLOCKED/no-intentになる境界を照合する。区分案はowner未承認。 |
| S9 | `WF-11@/wf_cases/10#variant:unknown-run-not-disjoint@/wf_cases/10/variants/0`; expected@`/wf_cases/10/variants/0/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-UNKNOWN-RUN"; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="none"; reason="UNKNOWN_RUN_NOT_ISOLATED"; counters={}; fit=supports: unknown runのwork area/branch/operation分離不成立時G-UNKNOWN-RUNで止めるdecisionを照合する。 |
| S10 | `WF-22@/wf_cases/21#variant:background-completion-not-trigger@/wf_cases/21/variants/0`; expected@`/wf_cases/21/variants/0/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-INPUT"; state="BLOCKED"; position=S5/WU-1/pre_integration; intent="none"; reason="INVALID_INPUT"; counters={}; fit=supports: background completionをtriggerとして受けずG-INPUTでBLOCKEDにするdecisionを照合する。 |
| S11 | `WF-22@/wf_cases/21`; expected@`/wf_cases/21/expected` → result=selected_rule; rule="TR-WAIT-CONDITION-SATISFIED"; fallback=null; guard=null; state="READY"; position=S5/WU-1/pre_integration; intent="continue_from_current_position"; reason="WAIT_CONDITION_SATISFIED"; counters={}; fit=supports: 許可triggerで満たされたwaitをdurable stateからREADYへ進めるdecisionを照合する。 |
| S12 | `WF-11@/wf_cases/10#variant:unknown-run-proven-disjoint@/wf_cases/10/variants/1`; expected@`/wf_cases/10/variants/1/expected` → result=selected_rule; rule="TR-READY-START"; fallback=null; guard=null; state="RUNNING"; position=S0/WU-1/pre_integration; intent="start_position_run"; reason="ENTRY_GATES_SATISFIED"; counters={}; fit=supports: unknown Runが存在しても3つの分離proofがそろうpositive start decisionを照合する。 |
| S13 | `WF-06@/wf_cases/5`; expected@`/wf_cases/5/expected` → result=selected_rule; rule="TR-RECOVERY-UNRESOLVED"; fallback=null; guard=null; state="RECOVERY"; position=S8/WU-1/pre_integration; intent="observe_more_without_resending"; reason="EXTERNAL_EFFECT_STILL_UNKNOWN"; counters={}; fit=supports: external effect unknownのadopt失敗をRECOVERYに留めて再送しないdecisionを照合する。 |
| S14 | `WF-06@/wf_cases/5#variant:recovery-absent-eligible-retry@/wf_cases/5/variants/0`; expected@`/wf_cases/5/variants/0/expected` → result=selected_rule; rule="TR-RECOVERY-ABSENT"; state="RUNNING"; intent="retry_same_bound_operation"; reason="EFFECT_CONFIRMED_ABSENT_WITHIN_LIMIT"; counters={"automatic_resume_retry_count":1}; fit=supports: termination/receipt/identity/quality/policy/limitがそろう時だけbounded retry。<br>`WF-06@/wf_cases/5#variant:effect-confirmed-applied@/wf_cases/5/variants/1`; expected@`/wf_cases/5/variants/1/expected` → result=selected_rule; rule="TR-RECOVERY-APPLIED"; state="EVALUATING"; intent="accept_observed_effect_and_evaluate"; fit=supports: applied effectを再送せず評価する。<br>`WF-06@/wf_cases/5#variant:effect-unknown-no-retry@/wf_cases/5/variants/2`; expected@`/wf_cases/5/variants/2/expected` → result=selected_rule; rule="TR-RECOVERY-UNRESOLVED"; state="RECOVERY"; intent="observe_more_without_resending"; fit=supports: 未知効果は照合待ちにする。<br>`WF-06@/wf_cases/5#variant:recovery-absent-termination-unconfirmed-no-retry@/wf_cases/5/variants/3`; expected@`/wf_cases/5/variants/3/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: termination未確認。<br>`WF-06@/wf_cases/5#variant:recovery-absent-termination-identity-mismatch-no-retry@/wf_cases/5/variants/4`; expected@`/wf_cases/5/variants/4/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: termination identity不一致。<br>`WF-06@/wf_cases/5#variant:recovery-absent-receipt-terminal-mismatch-no-retry@/wf_cases/5/variants/5`; expected@`/wf_cases/5/variants/5/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: terminal receipt不整合。<br>`WF-06@/wf_cases/5#variant:recovery-absent-model-tier-lower-no-retry@/wf_cases/5/variants/6`; expected@`/wf_cases/5/variants/6/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: model tier低下。<br>`WF-06@/wf_cases/5#variant:recovery-absent-reasoning-budget-lower-no-retry@/wf_cases/5/variants/7`; expected@`/wf_cases/5/variants/7/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: reasoning budget低下。<br>`WF-06@/wf_cases/5#variant:recovery-absent-unknown-evidence-no-retry@/wf_cases/5/variants/8`; expected@`/wf_cases/5/variants/8/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: termination/receipt/quality evidence unknown。<br>`WF-06@/wf_cases/5#variant:recovery-absent-quality-unknown-no-retry@/wf_cases/5/variants/9`; expected@`/wf_cases/5/variants/9/expected` → result=global_guard_block; guard="G-RUN"; intent="none"; fit=supports: 品質比較unknown。
| S15 | `WF-19@/wf_cases/18`; expected@`/wf_cases/18/expected` → result=selected_rule; rule="TR-EVAL-PASS-NEXT"; fallback=null; guard=null; state="READY"; position=S7/WU-1/pre_integration; intent="advance_position"; reason="PHASE_EXIT_REQUIREMENTS_SATISFIED"; counters={"automatic_resume_retry_count":0}; fit=supports: reusable terminal evidenceとtarget digestがcompleteな場合だけevaluation passで進むguardを照合する。definitionはrelease intent自体を出さず、実releaseはcaller/design境界にある。<br>`CMT-03@/comment_cases/2#subcase:CMT-03d@/comment_cases/2/subcases/3`; expected@`/comment_cases/2/subcases/3/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-RUN"; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="none"; reason="RUN_NOT_TRUSTED_OR_RESULT_UNVERIFIED"; counters={}; fit=supports: receipt terminal consistencyが欠けるとG-RUNで止まるnegativeを照合する。 |
| S16 | `WF-08@/wf_cases/7`; expected@`/wf_cases/7/expected` → result=fallback; rule=null; fallback="FB-OTHER"; guard=null; state="BLOCKED"; position=S8/WU-1/pre_integration; intent="show_owner_decision"; reason="NO_SAFE_RULE_MATCH"; counters={}; fit=supports: target digest mismatchはpass/mergeを返さずfallback BLOCKEDにするdecisionを照合する。 |
| S17 | `WF-11@/wf_cases/10#variant:ledger-residue-blocks-write@/wf_cases/10/variants/2`; expected@`/wf_cases/10/variants/2/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-UNKNOWN-RUN"; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="none"; reason="UNKNOWN_RUN_NOT_ISOLATED"; counters={}; fit=supports: trusted_runを通した後、execution ledger=residueだけでG-UNKNOWN-RUN/BLOCKED/no-intentへ到達するdecisionを照合する。区分案はowner未承認。<br>`WF-11@/wf_cases/10#variant:ledger-error-blocks-write@/wf_cases/10/variants/3`; expected@`/wf_cases/10/variants/3/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-UNKNOWN-RUN"; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="none"; reason="UNKNOWN_RUN_NOT_ISOLATED"; counters={}; fit=supports: trusted_runを通した後、execution ledger=ledger_errorだけでG-UNKNOWN-RUN/BLOCKED/no-intentへ到達するdecisionを照合する。区分案はowner未承認。<br>`WF-11@/wf_cases/10#variant:ledger-status-unknown-blocks-write@/wf_cases/10/variants/4`; expected@`/wf_cases/10/variants/4/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-UNKNOWN-RUN"; state="BLOCKED"; position=S0/WU-1/pre_integration; intent="none"; reason="UNKNOWN_RUN_NOT_ISOLATED"; counters={}; fit=supports: trusted_runを通した後、execution ledger=unknownだけでG-UNKNOWN-RUN/BLOCKED/no-intentへ到達するdecisionを照合する。区分案はowner未承認。 |
| S18 | `WF-07@/wf_cases/6`; expected@`/wf_cases/6/expected` → result=selected_rule; rule="TR-RUN-TERMINATION-UNKNOWN"; fallback=null; guard=null; state="RECOVERY"; position=S7/WU-1/pre_integration; intent="reconcile_run_and_effect"; reason="RUN_TERMINATION_UNKNOWN"; counters={}; fit=supports: handoff前termination unknownはRECOVERY/reconcileに留めるdecisionを照合する。 |
| S19 | `WF-18@/wf_cases/17#variant:readonly-quota-resume-new-run-id-same-role@/wf_cases/17/variants/7`; expected@`/wf_cases/17/variants/7/expected` → result=selected_rule; rule="TR-WAIT-AUTO-RESUME"; fallback=null; guard=null; state="RUNNING"; position=S8/WU-1/pre_integration; intent="start_new_bound_run_from_durable_position"; reason="AUTO_RESUME_CONDITIONS_SATISFIED"; counters={"automatic_resume_retry_count":1}; fit=supports: quota stop後、S8/pr-reviewerのcurrent_run_idがprevious_run_idと異なりroleも同一の新Runだけが再開decisionへ進む。区分案はowner未承認。<br>`WF-18@/wf_cases/17#variant:readonly-quota-resume-reused-run-id@/wf_cases/17/variants/8`; expected@`/wf_cases/17/variants/8/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-RUN"; state="BLOCKED"; position=S8/WU-1/pre_integration; intent="none"; reason="RUN_NOT_TRUSTED_OR_RESULT_UNVERIFIED"; counters={}; fit=supports: quota stop後にRun IDを再利用した入力はG-RUNでBLOCKED/no-intentになる。区分案はowner未承認。<br>`WF-18@/wf_cases/17#variant:readonly-quota-resume-role-changed@/wf_cases/17/variants/9`; expected@`/wf_cases/17/variants/9/expected` → result=global_guard_block; rule=null; fallback=null; guard="G-RUN"; state="BLOCKED"; position=S8/WU-1/pre_integration; intent="none"; reason="RUN_NOT_TRUSTED_OR_RESULT_UNVERIFIED"; counters={}; fit=supports: quota stop後にRun IDは新しくてもread-only roleが変わる入力はG-RUNでBLOCKED/no-intentになる。区分案はowner未承認。 |

S19のRun identityは呼出側が渡す`current_run_id`/`previous_run_id`で照合し、`bound_operation_id`とは区別する。S17は呼出側が取得した`facts.security.execution_ledger_status`を受け、`clean`以外（residue/ledger_error/unknown/null）をG-UNKNOWN-RUNでfail-closedにする。評価器は台帳を読まず、台帳状態の取得元・証跡は後続adapter/port契約で結ぶ。

## WF-01〜31 の検査入力と期待結果

次の行は Appendix A-1 の入力化案で、機械入力は `replay-cases.json` に固定する。各WFのpatchは固定baseにRFC6901 JSON Pointerで合成する。policy値はtest-only finite overrideだけを使い、本番値に転用しない。これは入力準備であり実機検証・全件再生の実績ではない。

| WF | 観測入力の差分 | 期待する結果 | 受け持ち |
|---|---|---|---|
| 01 | 小さな範囲、既存設計再利用、すべての必須評価が合格 | 全工程を飛ばさず、approved `next_position` へ | `TR-READY-START`, `TR-EVAL-PASS-NEXT`, CHK-15/21 |
| 02 | 受取不能、受取後schema不適合、終了不明を別variantにし、termination/evidence/receipt/tier/budget false/nullのnegativeを各自動retry pathに置く | 受取不能retryは全gate成立時だけauto counterとtotal returnを各1増分。5条件がfalse/null/unknownならG-RUNでBLOCKEDかRECOVERY、retry intent/deltaなし。受取後不適合はEVALUATING、終了不明はRECOVERY。どれもpassにはしない | `TR-RUN-OUTPUT-UNRECEIVABLE-*`, `TR-RECOVERY-ABSENT`, `TR-WAIT-AUTO-RESUME`, `G-RUN`, `counter_binding`, `TR-RUN-FINISHED-MALFORMED`, `TR-RUN-TERMINATION-UNKNOWN`, CHK-09/25 |
| 03 | S7評価で不適合原因がS1にあり、範囲外 | BLOCKED、上流計画/認可を求める | `TR-EVAL-FAIL-OUT-OF-SCOPE`, CHK-05 |
| 04 | plan changed、authorization target mismatch、または無断の範囲変更 | BLOCKED。旧計画・承認で書込なし | `G-AUTH`, `TR-READY-START`, CHK-03/04 |
| 05 | test-only limit=2で`completed_attempt_count`、`total_return_count`、`same_cause_streak`のlimit直前・到達入力を分ける | total returnはcompleted=0/streak=0で単独到達可能。completed pairはcompletedとtotalを各1増やすためcompleted到達時はtotalも到達し、same-cause streakも完了pair後の残存を数えるためtotalを超えず、2つの到達を独立にはできない。直前3ケースは`TR-EVAL-FAIL-IN-SCOPE`、到達ケースは`TR-EVAL-REPAIR-LIMIT-REACHED`。この相関を期待理由に残す。 | `counter_binding`, `TR-EVAL-REPAIR-LIMIT-REACHED`, CHK-06–08/25 |
| 06 | 起票・PR operation effect unknown / applied / absent を分け、same operation ID を束縛 | unknownはRECOVERYで再送なし。appliedは評価、absentだけ制限付き再試行 | `G-EFFECT`, `TR-RECOVERY-*`, CHK-17 |
| 07 | quota/PC停止の観測、Run termination unknown、会話開始時のdurable state | 未終了ならRECOVERY。閉会後継続は入力で断定せずW-Gで観測 | `TR-RUN-TERMINATION-UNKNOWN`, OP-1C/2/3/6, CHK-16/17 |
| 08 | approval後に target digest または verification basis が変化 | digest不一致では合格・merge要求なし | `TR-EVAL-PASS-NEXT`, `TR-EVAL-S9-READY-FOR-MERGE`, CHK-15 |
| 09 | merge待ち中に `base.current=false`。別fixtureで更新済みbaseを再評価 | S8へ戻して再確認。repair回数は増えない | `TR-WAIT-BASE-ADVANCED`, CHK-01/06 |
| 10 | stale/遅延したprojectionだけが fresh扱いの入力源として渡る | 入力契約で鮮度を証明できなければINVALID_INPUT/BLOCKED | `G-INPUT`; freshness adapterは本定義外 |
| 11 | `trusted_run=false`, `work_area_isolated=false`, 台帳外Runあり | 書込intentを拒む。unknown runが非分離ならBLOCKED | `G-RUN`, `G-UNKNOWN-RUN`, CHK-16 |
| 12 | review conclusion、AC review、writer separation、principle/ripple結論を1つずつ欠落 | どの欠落fixtureもpass/mergeへ進まない | CHK-10–15; pass rules |
| 13 | approved design-only plan、S7 product diff absent、S6 duties/review complete | approved N/A evidenceがある範囲のみ通過。空欄だけでは通さない | `TR-EVAL-PASS-NEXT`, `position_resolution`, CHK-15 |
| 14 | authorization subject/action/target/versionを不一致にする | 認可として受理しない | `G-AUTH`, `TR-READY-START`, CHK-03 |
| 15 | CI/AI/管理service障害、評価のみ中断、外部副作用unknown | failure/effectを分ける。副作用unknownはRECOVERY、成功扱いなし | `G-EFFECT`, `TR-RECOVERY-*`, CHK-07/17 |
| 16 | cause unknown; quota cause repeats until finite limit | unknownは自動再開しない。既知causeもlimitでownerへ通知 | `TR-STOP-UNKNOWN-BLOCK`, `TR-STOP-LIMIT-REACHED`, CHK-07/08 |
| 17 | WAITINGでinput digest same / changed と出力有無を組合せる | changedなら前の評価を使わず再束縛、sameなら保存済み評価を続ける候補 | `TR-WAIT-CONDITION-*`, CHK-15/20 |
| 18 | current quota / current transient / new transient / one-path-paused transientをprofileごとに区別。全auto-resume pathにtermination/evidence/receipt/qualityのpositiveとfalse/null/unknown negativeを置く | profile条件に加えて5つのRun safety観測が全てtrueの場合だけ再開候補。current transientはdeny、new transientはresume、new transient一項目pauseはdeny。gate失敗はG-RUNでBLOCKEDしcounter deltaなし | `counter_binding`, `G-RUN`, `TR-WAIT-AUTO-RESUME`, `TR-WAIT-AUTO-DENIED`, `POL-CURRENT-QUOTA`, `POL-CURRENT-TRANSIENT`, `POL-NEW-TRANSIENT`, `POL-NEW-TRANSIENT-PAUSED` |
| 19 | 連続quota stop後に valid output+evaluation pass が発生する／しない | WF-19は入力 `facts.stop.automatic_resume_retry_count=1` を同じcounterのreset 0で置換。正常終了なしなら上限到達でBLOCKED。reset後もRun identityは別input pathで扱う | `counter_binding`, `TR-EVAL-PASS-NEXT`, CHK-07 |
| 20 | 複数work unit、後続unitが前unitのファイルに触れる | S6→S7をapproved順に反復。next位置をrole名から推測しない | `position_resolution`, CHK-21 |
| 21 | Change AがWAITING、Change B start、さらにAを先にmerge | A/Bともshared executor snapshotを共有。Bは次回起動時にbase refresh/review必須 | `TR-READY-CAPACITY-BLOCK`, `TR-READY-SHARED-EXECUTOR-WAIT`, `TR-WAIT-BASE-ADVANCED`, CHK-01/18 |
| 22 | owner decisionだけ届く／次の会話で条件成立／conversation close中のstop | 項目3の観測では`run_in_background`は`/exit`時に選択待ち、画面closeで停止し、`setsid`は両方の閉じ方後も継続（各1回）。Windows全窓closeと背後へ移動選択後は未確認。次会話はRunの実際の終端・外部効果を入力し、閉じ方だけから継続を推定しない。 | `TR-WAIT-CONDITION-*`, `conversation_started`, OP-3, CHK-20 |
| 23 | post-integration pass + deployment required false/true/omitted; deployment fail | required falseは完了、trueはdeployment result待ち、owner omittedなら明示完了、failはRECOVERY | `TR-POST-MERGE-PASS-*`, `TR-DEPLOYMENT-*`, CHK-02/17 |
| 24 | merge effect unknown; base advances while merge pending | 不明mergeを再送せず照合。未mergeでbase変化ならS8やり直し | `TR-WAIT-MERGE-UNKNOWN`, `TR-WAIT-BASE-ADVANCED`, CHK-01/17 |
| 25 | integrated result fails; open remediation count 0/1; authorization true/false | 元Changeは完了せず、0+authorizedなら一つの是正Change、既存1つならそれを待ち、無許可ならBLOCKED | `TR-EVAL-FAIL-POST-INTEGRATION*`, CHK-02 |
| 26 | review finding disposition: approved in-scope / out-of-scope / unknown / no harm only | in-scope authorized only can correct; others block; unknown is not pass | `TR-EVAL-FAIL-IN-SCOPE`, `TR-EVAL-FAIL-OUT-OF-SCOPE`, CHK-03/05 |
| 27 | no findings; complete checks/review/AC/principle/ripple/digest; deployment optional | merge後検証と必要な受入が揃ってからCOMPLETED | `TR-EVAL-S9-READY-FOR-MERGE`, `TR-POST-MERGE-PASS-*`, CHK-01/02/11–15 |
| 28 | stop requestを全非terminal stateで受け、Run終了確認までlatchを保持。停止後のrun completion、evaluation、auto-resume、quota recovery、conversation start、別owner decisionも続けて入力する。別のcontrol case群はpolicy activation requestを入力する | lifecycle WF-28はscopeが一致する非実行stateを即時PAUSEDとし、RUNNING/RECOVERYは終了未確認なら停止を保留する。受理済みstop latch中は通常規則へ進まず、owner認可済みresumeだけが解除する。`policy_control_cases`はpartial pause/re-enable/whole rollbackとunknown/stale/duplicate/contradictoryを独立評価し、state/positionを保持 | `stop_latch_contract`, `TR-STOP-*`, `TR-STOP-LATCH-*`, `policy_control_contract`, CHK-19/30/36 |
| 29 | two Changes share executor; one quota stop makes global availability false | both wait; per-Change count does not launch another process | `TR-READY-SHARED-EXECUTOR-WAIT`, `facts.runtime.shared_executor_available`, CHK-18 |
| 30 | Change capacity reached but candidate is an approved wait resolver; dependency later cancelled | resolver may pass the Change-count guard only; impossible dependency becomes BLOCKED | `TR-READY-START`, `TR-READY-DEPENDENCY-IMPOSSIBLE`, CHK-18/21 |
| 31 | owner rejects plan/PR, closes PR without merge, or identifies post-merge defect | reject/close -> BLOCKED and ask intent; post-merge -> separate remediation Change, never old PR | `TR-WAIT-OWNER-REJECTS-PLAN-OR-PR`, `TR-WAIT-MERGE-CLOSED`, `TR-EVAL-FAIL-POST-INTEGRATION*`, CHK-02/03 |

### R-25 policy value cases

case名は実際のcause入力と選択profile値に結び付く。`POL-CURRENT-QUOTA`はWF-18の`quota_confirmed`を使う。3つのtransient caseはrun failureとstop causeの両方を`transient_confirmed`へ置換する。current transientはprofile値falseのためdeny、new transientはtrueのためresume、new transient-pausedはその値だけfalseへ差替えてdenyとなる。残る`POL-NEW-*-PAUSED`、minor、close、deploy、capacity caseもprofile差分または検査用上限値を一つずつ設定し、期待ruleを`policy_matrix`に記録する。case内の有限値はすべてtest-only。

### R-29 policy-control trigger cases

次の8件は未実行のfixture期待値案。4許可triggerを各1件以上覆い、許可外triggerは先行G-INPUTのlifecycle envelopeへ送る。

| case | trigger / kind | 期待出力 |
|---|---|---|
| PC-PAUSE-PATH | owner_response / owner_decision_observed | `PC-PAUSE-PATH` |
| PC-REENABLE-PATH | conversation_started / observations_updated | `PC-REENABLE-PATH` |
| PC-WHOLE-ROLLBACK | run_finished / observations_updated | `PC-WHOLE-ROLLBACK` |
| PC-CONTROL-UNKNOWN | quota_recovered / observations_updated | `PC-CONTROL-UNKNOWN` |
| PC-CONTROL-STALE-REVISION | owner_response / owner_decision_observed | `PC-CONTROL-STALE-REVISION` |
| PC-CONTROL-DUPLICATE | conversation_started / observations_updated | `PC-CONTROL-DUPLICATE` |
| PC-CONTROL-CONTRADICTORY | run_finished / observations_updated | `PC-CONTROL-CONTRADICTORY` |
| PC-UNSUPPORTED-TRIGGER | send_message / resume_requested | `G-INPUT` |

## 2026-12-19〜23 の7コメント事象

Issueコメント本文は `tmp/issue-895/issue-895-comments-20261219-23.md`。7コメントすべてを再生fixtureに対応させ、CMT-03は5つの別入力としてfixture化する。CMT-04/CMT-05は `TR-EVAL-REPAIR-NOT-COUNTED` を選択する完全なdecision envelopeを持ち、`issue_pipeline/change_plan/CP-895.md` §1.3のコメント(4)/(5)を規範再生対象にする。CMT-04は計画上残るfindingをcompleted correction扱いせず、CMT-05は外部中断だけのAttemptをcompleted correction/rework saturationへ数えない。CMT-06は契約準拠の利用可能入力とfinding identityが変わる複数round、CMT-07は既存台帳entry後の参照先削除・改名と訂正経路を含む。Fa・F11は外部eventを作らない `scope-noop` fixtureを持ち、lifecycle遷移対象外を示す。URLは後段担当がケースを原文へ戻れるよう記す。期待欄は事象を入力化した未実行案である。

| ID/日付/原文 | 観測入力の差分 | 期待結果・受け持ち |
|---|---|---|
| CMT-01 · 2026-12-19 · [#7860264690](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7860264690) | execution wrapper自身が作った3つの `.pyc` を入力検査でuntrusted source扱い | wrapperが作った検証済みcacheだけを理由に起動前拒否しない。別の未信頼artifactは`G-PROVENANCE`で拒否する負例を置く。`TR-READY-START`, `G-PROVENANCE`, CHK-15/17。cache prune / pyc対策自体はrunner設計担当。 |
| CMT-02 · 2026-12-20 · [#7877857462](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7877857462) | stop済みartifactが、そのartifactを直すRunの入口binding検査を塞ぎ、Runは起動しない | 旧9 recovery/effect variantsは事象の属するWF-06/S14へ移した。通常Runはartifactが残る間G-INPUTで拒否するが、owner認可・対象artifact binding・repair-only executor contractがそろう場合はBLOCKEDから修復専用Runだけ開始できる。修復Run完了後はBLOCKEDで再束縛を要求し、検証・owner認可後に通常Runを起動する。`G-INPUT`, `TR-BLOCKED-STOP-ARTIFACT-REPAIR-START`, CHK-17/37。
| CMT-03a · 2026-12-22 · [#7952395724](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7952395724) · fixer command typo | `--round` 未対応コマンドをそのまま起動する契約入力 | INVALID_INPUT/BLOCKEDとして再試行せず、runner/CLI contract修正へ回す。`G-INPUT`; command syntaxは外部runner interface。 |
| CMT-03b · 2026-12-22 · [#7952395724](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7952395724) | 2aが代行で終わり、2bの必須直前role receiptがない | 証跡がない2aを合格扱いせず、正規工程へ戻して認可・レビューを再束縛。`TR-EVAL-PASS-NEXT`, CHK-10/11/15。 |
| CMT-03c · 2026-12-22 · [#7952395724](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7952395724) | implementerに必要なChangePlanとTestDesign参照/digestがない | 入力不備でBLOCKED。受け手の自然文から入力bindingを推測しない。`G-INPUT`, `G-DEF`。 |
| CMT-03d · 2026-12-22 · [#7952395724](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7952395724) | fixer handoff完了後もentry=`running`、collect拒否 | `run_finished`の終端receiptが不整合ならG-RUNで止める。適合する終端記録の回収・ledger更新はstate ledger/collect protocolの責務。`G-RUN`, `TR-RUN-FINISHED-VALID`, CHK-15/17。 |
| CMT-03e · 2026-12-22 · [#7952395724](https://github.com/hiratashinnya/review_system/issues/895#issuecomment-7952395724) | 1 contextで大PR全文のreviewが不可能 | 必須レビュー範囲を承認済み複数sliceで全件覆う設計入力がない限り pass なし。`facts.evaluation.required_review`, CHK-11/15。review partitionはreview interface設計担当。 |
| CMT-04 · 2026-12-22 · [#7955008408](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7955008408) | no-attempt interruptionや計画上残るfindingを同じstall countへ含める | `attempt_class=plan_carried_finding`で `TR-EVAL-REPAIR-NOT-COUNTED` を選ぶ。空counter deltaを返し、completed/total input counterも増やさない。完了修正+機械再検査だけが両方へ一回countされる契約は `counter_binding` / CHK-06–08。 |
| CMT-05 · 2026-12-22 · [#7955863265](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7955863265) | 外から中断されたAttemptをcompleted correctionとしてsaturationへ含める | `attempt_class=external_interruption`で同じnot-counted ruleを選び、completed correction/recheckがfalseならdeltaなし。`facts.repair.completed_attempt_count`、`facts.repair.total_return_count`、`same_cause_streak`を増やさず、未完Attemptをsaturationに数えない。`counter_binding`, CHK-06/07/25。 |
| CMT-06 · 2026-12-22 · [#7971645567](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7971645567) | ctx toolのcwd default/explicit contractが矛盾し、巨大input検索の利用可能性も欠ける。F-607-123では形の変わるfindingが続く | `G-INPUT` negativeに加えて、契約準拠inputのpositiveを置く。finding identityが変わるsequenceでは同原因streakを増やさず、別の有限total limit到達を再生する。adapterのcwd/context gathering/file search機構は別担当。CHK-25/34。 |
| CMT-07 · 2026-12-23 · [#8012334018](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-8012334018) | 保存済み`affected_assets`参照先を後日削除/改名すると、main上entryを訂正できず検査が恒久失敗 | 作成時の存在確認は保ち、過去entry後の参照先変更をpersistence replayで再現する。履歴検査の継続、訂正・移行経路、検査方式の未決状態を照合する。current evidence欠落時に合格扱いしない。CHK-15。 |

## 実機未確認値

JSON の `operational_assumptions` OP-1C/1X/2/3/6/7 に観測入力と差替箇所を登録した。Claude Code 2.1.358では通常時の`rate_limit_event`を観測したが、非対話上限の終端は未確認。過去対話記録116件は2.1.296〜2.1.337。Codex 0.180.0のquota実停止は未観測。PC/WSL停止判別は未確認。会話閉会後は項目3の4条件を各1回観測したが、Windows全窓closeと背後へ移動選択後は未確認。stopの一般上限と残存副作用も未確認。次会話では観測済みの終端・外部効果を`facts.stop.*`等へ入力し、確認前の数値上限はnullのままにする。

