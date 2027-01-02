# Issue #895 change lifecycle のレビュー資料

## 読み方

規範の正本は `change-lifecycle.json` です。工程・遷移・条件はJSONで確認し、`change-lifecycle.md` は説明に使います。この文書と `replay-cases.json` は、入力材料、照合結果、確認済み範囲を示します。規範条件を追加する資料ではありません。

`replay-cases.json` は、各入力の `source`、起きたこと、期待、定義の参照先、行き先、分類、理由を1形式にまとめています。同じIDの判定し直しは元ケースに適用し、`rejudgment` に判定し直し時の分類・理由・提案を残しています。50件の既往の動きには `owner_decision: "pending"` があり、オーナーの最終区分は未確定です。

## 定義ファイルの同一性

| 対象 | SHA-256 |
|---|---|
| `tmp/issue-895/steps-draft.json` | `5ffdb1afdb0d47096aa2f543c03447d316a8c1523ccd05603572d617e0c7d6ce` |
| `issue_pipeline/transition/change-lifecycle.json` | `7a0e800445d542f4e2a21301a38a053b952fb852f13b54d94124ca6f69070631` |

比較ではJSON値を読み取り、差がある項目が次の3つだけであることを確認しました。

| 項目 | draft | 新定義 |
|---|---|---|
| `definition_id` | `issue-895-step-flow-v2` | `issue-895-change-lifecycle` |
| `definition_version` | 欄なし | `1.0.0` |
| `definition_status` | `draft` | `owner_decision_pending` |

工程・条件・遷移など、それ以外のJSON値は同じです。構造が全体的に切り替わるため、版を `1.0.0` としています。

## 照合件数

| 入力 | 件数 | 扱い |
|---|---:|---|
| `step-replay.json` | 70 | 既往50動作、コメント事象11件、追加確認9件 |
| `step-replay-wf1.json` | 80 | 要件書の筋書き |
| `step-replay-wf2.json` | 65 | 要件書の筋書き |
| `step-replay-wf3.json` | 57 | IV条件などの筋書き |
| 合計 | 272 | ID重複なし |
| `step-replay-wf-rejudge.json` | 64 | 既存IDの判定上書き。新規ケース数には加えない |

既往70件の内訳は、同じように進む50件、新定義では通さない4件、工程進行の外16件です。定義の抜け・未決は0件と `step-replay.md` に記録されています。50件には `owner_decision: "pending"` を付けました。

判定し直しが `gap` とした12件は、後続版で埋めた8件と、不足ではなかった4件に分かれます。

| 判定 | ID | 最終的な扱い | 現行JSONの欄 |
|---|---|---|---|
| 後続版で補った | `WF-06-a` | gap解消 | `operations.create_issue`; `execution_rules.operation_record_before_send.fields.originating_wait`; `waits.external_operation_reconciliation` |
| 後続版で補った | `WF-09-b` | gap解消 | `common_rules.version_invalidation.pre_merge_integration_target_advance.conflict_resolution` |
| 後続版で補った | `WF-12-b` | gap解消 | `common_rules.review_policy.review_conclusion_completeness`; `record_envelope.evidence_refs` |
| 後続版で補った | `WF-12-c` | gap解消 | `common_rules.review_policy.writer_separation`; `record_envelope.actor_identity_binding`; 工程3・4の `record.required_fields` |
| 後続版で補った | `WF-12-e` | gap解消 | `common_rules.change_propagation_check`; 工程7・11の `record.required_fields` |
| 後続版で補った | `wf23-later-deploy-includes-skipped-changes` | gap解消 | `common_rules.deployment_deferral`; 工程14の `record.required_fields` |
| 後続版で補った | `wf24-merge-read-failure` | gap解消 | `waits.owner_merge.outcomes.unreadable`; `waits.owner_merge.unreadable_result_action`; `common_rules.merge_and_close.unreadable_owner_merge_result` |
| 後続版で補った | `wf26-report-each-minor-correction` | gap解消 | `results.minor_in_scope_finding.notify_after_each_automatic_correction`; `notification_waits_for_reply` |
| 不足ではなかった | `IV-06-premature-merge-does-not-skip-step11` | merge後の工程13で必須検査する要件を満たす | 工程13の開始条件 `s13_start_merge_verified` と出口 `s13_required_checks_pass` |
| 不足ではなかった | `prior-fix-send-change-origin-step` | 依頼にない操作記録欄を要求した読み違い | `operations.send_change.started_in_steps` |
| 不足ではなかった | `prior-fix-create-pr-origin-step` | 依頼にない操作記録欄を要求した読み違い | `operations.create_pull_request.started_in_steps` |
| 不足ではなかった | `prior-fix-deploy-origin-step` | 依頼にない操作記録欄を要求した読み違い | `operations.deploy.started_in_steps` |

操作ごとの3件について、判定し直し案の `originating_step` 追加は採用していません。JSONは `started_in_steps` で各操作を許す工程を定めます。操作ごとに開始工程を別フィールドで記録する要件は材料にありません。

## 置換後JSONの検査結果

以下は `tmp/issue-895/steps-check/result-final-7a0e.txt` に記録された、置換後の `issue_pipeline/transition/change-lifecycle.json`（SHA-256 `7a0e800445d542f4e2a21301a38a053b952fb852f13b54d94124ca6f69070631`）への検査結果です。実行環境は Python 3.12.3 です。

| 検査 | 対象 | 記録された結果 |
|---|---|---|
| `structure.py` | JSON構造 | 合格 |
| `facts.py` | 事実カタログ | 合格 |
| `counter_check.py` | 数え方の誤り7件 | 7件検出、見逃し0 |
| `walk3.py` | 作業単位1・2・3個 | 535状態/2,664出来事、1,231/6,141、2,391/11,932。問題0種類 |
| `replay_check.py` | replay50 | 合格 |
| `exec_walk.py` A | 1,793,094状態、9,198,704出来事 | 問題0種類 |
| `exec_walk.py` AB | 2,722,006状態、13,955,883出来事 | 問題0種類 |
| `loops.py` | 568,142状態 | 輪0種類 |
| `cells.py` | 1,793,094状態、行き先欄200 | 問題0。193欄を使用。未使用7欄: `stop_causes/external_operation_result_unknown/wait`, `execution_rules/start_gate/then/otherwise`, `execution_rules/start_gate/then/unresolved_run_gate/wait_for_unresolved_run`, `execution_rules/wait_outcome/then/owner_action_resolved/origin_wait_present`, `execution_rules/wait_outcome/then/continue_when_all_passed`, `execution_rules/request_after_work_termination/then/if_operation_result_unknown`, `execution_rules/request_after_work_termination/then/if_terminated_without_external_effect` |
| `mutate.py` normal | 意図的な誤り98件 | 95件検出、3件見逃し |
| `exec_mutate.py` exception 0/8〜7/8 | 意図的な誤り148件 | 147件検出、1件見逃し。各partは合格 |

合計253件（counter 7、normal 98、exception 148）のうち249件を検出し、4件を見逃しています。置換前の第19版JSONに対するR19検査も、同じ結果でした。

## 守る条件 IV-01〜IV-12

誤り名と件数は `iv-result.txt` の対応、検査結果は置換後JSONの結果ログに合わせました。「決定と違う欄」と記されたものは定義欄の照合、「待ちがない／出口がない」や工程の飛び越しは状態・出来事をたどる検査として区別します。全状態walkと待ちの循環検査の件数も併記します。条件間で壊す誤りは重なるため、IV別件数を合算しません。

| 条件 | 壊した誤りの名前 | 検査方法と結果 |
|---|---|---|
| IV-01 | `全体検証の合格がなくても merge を待てる`; `main の修理を承認なしで始める`; `競合で変わった成果物をレビューし直さない`; `プログラムが merge する操作を足す` | 2件は工程・承認経路をたどり、競合時の再評価条件とmerge操作は定義欄／操作の照合。4件検出。 |
| IV-02 | `13の不合格を直さずやり直す`; `merge 後の原因の処置で別 Issue を待たない`; `15の不合格を直さず13へ`; `15の不合格を直さず14へ` | merge後の是正・配備受入の行き先をたどる検査。4件検出。 |
| IV-03 | `2の承認を待たない`; `8の承認を待たない`; `実害のある指摘を聞かずに進める`; `配備の承認を不要にする`; `中止の承認を不要にする`; `取り込みなし終了の承認を不要にする`; `起票を着手の承認とみなす` | 最初の2件は承認待ちへの経路、残り5件はfinding・operationの承認欄を照合。7件検出。 |
| IV-04 | 差戻し回数の数え方に関する誤り7件（結果ファイルに個別名の出力なし） | `counter_check.py` による数え方の検査。7件検出、見逃し0。 |
| IV-05 | `やり直しの上限を外す`; `前の版へ何度でも戻す`; `復旧後のやり直しを数えない`; `食い違いのやり直しを数えない` | 上限とcounterの定義欄、およびその変更後の動きを検査。4件検出。 |
| IV-06 | `未合格の工程を飛ばして評価する`; `main を直したら工程を飛ばす`; `16に合格せず閉じる`; `結論の欠けたレビューを受理する`; `読み取れない merge を済みとみなす` | 最初・4番目・5番目は定義欄の照合、main修理後の位置と完了は経路をたどる検査。5件検出。 |
| IV-07 | `終わりが分からない実行があっても始める`; `別 Issue の照合結果で評価する`; `待ち run_termination_reconciliation を消す` | start gateの欄、照合結果の適用先、待ち一覧と再開経路を検査。3件検出。 |
| IV-08 | `結果が分からないまま送り直す`; `結果不明の操作を照合せず続ける`; `停止後に結果不明の操作を照合しない`; `別 Issue を二重に作る` | 外部操作の結果不明経路と重複起票の条件を検査。4件検出。 |
| IV-09 | `待ち usage_limit_recovery_time を消す`; `待ち usage_limit_recovery_time から出られない` | 待ちの存在と出口を検査。2件検出。ただし、全Changeに共通する提供元全体の冷却状態はこの定義だけでは保証できず、プログラムへの要求 `wf29-provider-global-cooldown`。 |
| IV-10 | `上限の値 max_verified_same_step_retries を変える` | オーナー決定により、形式不正出力は停止したAIと同じ扱いで工程ごと2回まで再試行する。変更を入れた検査は `iv-result.txt` に `True` と記録。 |
| IV-11 | `強制終了しない`; `強制終了を確かめられなくても続ける`; `停止の要求を捨てて続ける`; `上限の値 stop_response_limit_minutes を変える` | 定義の期限欄と停止・終了確認の動きを検査。4件検出。 |
| IV-12 | 27個の待ち (`no_mergeable_change_independent_check`, `retry_trigger`, `corrective_issue_completion_after_deployment_failure`, `owner_pull_request_intent`, `owner_action`, `main_repair_completion_post_merge`, `prerequisite_issue_completion`, `owner_main_repair_approval_post_merge`, `owner_approval_step_2`, `usage_limit_recovery_time`, `main_repair_completion_pre_merge`, `owner_merge`, `owner_continue_decision`, `owner_early_end_decision`, `owner_retain_or_remove`, `owner_approval_step_8`, `external_operation_reconciliation`, `owner_main_repair_approval_pre_merge`, `machine_result`, `owner_finding_treatment`, `deployment_rollback_verification`, `failure_cause_identification`, `corrective_issue_completion_after_cancel_removal`, `infrastructure_recovery`, `run_termination_reconciliation`, `corrective_issue_completion_after_step13_failure`, `owner_fallback_approval`) について、それぞれ「待ちを消す」「待ちから出られない」 | 表に待ちがあるかと、出口までの状態遷移・循環を検査。54件検出（27待ち×2種類）。 |
| IV-12 | 27個の待ち (`no_mergeable_change_independent_check`, `retry_trigger`, `corrective_issue_completion_after_deployment_failure`, `owner_pull_request_intent`, `owner_action`, `main_repair_completion_post_merge`, `prerequisite_issue_completion`, `owner_main_repair_approval_post_merge`, `owner_approval_step_2`, `usage_limit_recovery_time`, `main_repair_completion_pre_merge`, `owner_merge`, `owner_continue_decision`, `owner_early_end_decision`, `owner_retain_or_remove`, `owner_approval_step_8`, `external_operation_reconciliation`, `owner_main_repair_approval_pre_merge`, `machine_result`, `owner_finding_treatment`, `deployment_rollback_verification`, `failure_cause_identification`, `corrective_issue_completion_after_cancel_removal`, `infrastructure_recovery`, `run_termination_reconciliation`, `corrective_issue_completion_after_step13_failure`, `owner_fallback_approval`) について、それぞれ「待ちを消す」「待ちから出られない」 | 表に待ちがあるかと、出口までの状態遷移・循環を検査。54件検出（27待ち×2種類）。 |

### 見逃し4件の理由

検査担当の説明では、4件は定義を書き換えても動きが変わらない誤りです。

| 見逃した誤り | 理由 |
|---|---|
| 工程3が `s02_start_authorization` の変更に気付かない | 着手承認をやり直すのは承認対象の工程1定義の版が変わったときだけ。工程3もその版を入力に持つため、承認の変化を別に検出しなくても同じ時点で工程3の入力が無効になる。 |
| 工程9が `s08_approved_plan` の変更に気付かない | 計画承認をやり直すのは承認対象の工程7計画の版が変わったときだけ。工程9もその版を入力に持つため、同じ時点で工程9の入力が無効になる。 |
| 工程10が `s08_approved_plan` の変更に気付かない | 工程10も承認対象の工程7計画の版を入力に持つため、承認の変化を別に検出しなくても同じ時点で入力が無効になる。 |
| 再開で古い位置から始める | 再開先を `READY` に変えても、開始前の確認で有効な合格記録がない最初の位置を必ず決め直すため、実際の開始位置は変わらない。 |

## コメントで観測された不具合

`step-replay.json` の11ケースは、以下の7コメント事象を分けて再生します。CMT-03だけが5つの個別ケースです。GitHub URLはこの表に原文参照として記録しています。

| 日付 | ケース | 観測された不具合 | 原文 |
|---|---|---|---|
| 2026-12-19 | CMT-01 | wrapperが自分で作った検証済み `.pyc` を未信頼扱いして起動を拒否 | [Issueコメント #7860264690](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7860264690) |
| 2026-12-20 | CMT-02 | stop済みartifactを直すRun自体がartifact検査で起動できない | [Issueコメント #7877857462](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7877857462) |
| 2026-12-22 | CMT-03a〜03e | fixer command typo、直前role receipt欠落、ChangePlan/TestDesign binding欠落、終端receipt不整合、大PR全体レビュー不能 | [Issueコメント #7952395724](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7952395724) |
| 2026-12-22 | CMT-04 | 計画上あとで直すfindingを修正stall回数に含める | [Issueコメント #7955008408](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7955008408) |
| 2026-12-22 | CMT-05 | 外部中断だけのAttemptをcompleted correctionや上限到達に含める | [Issueコメント #7955863265](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7955863265) |
| 2026-12-22 | CMT-06 | ctx toolのcwd契約が矛盾し、形の変わるfindingを同じstallとして数える | [Issueコメント #7971645567](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-7971645567) |
| 2026-12-23 | CMT-07 | 保存済み `affected_assets` の参照先が消え、必須検査も未完了 | [Issueコメント #8012334018](https://github.com/hiratashinnya/review-system/issues/895#issuecomment-8012334018) |

## 採否待ちと未確認事項

- 定義ファイルの `definition_status` は `owner_decision_pending` です。既往50動作の `owner_decision` もすべて `pending` で、オーナーの最終区分がまだありません。
- IV-09の単一Change内の回復待ちは定義にあります。提供元全体の冷却状態をすべてのChangeで共有する保証はなく、プログラムへの要求 `wf29-provider-global-cooldown` として扱います。
- replayは入力と期待行き先の照合資料です。コメントのリンク先や外部操作の結果を、この作業でGitHub・実機へ接続して再確認していません。
