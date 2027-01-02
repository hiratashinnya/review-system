# Issue #895 適合チェックリストと #898 検証設計

版: 1.0.0
状態: 設計案（50遷移の最終区分はオーナー判断前）

この文書は、周辺の関連 Issue の PR が #895 の設計に反していないかを項目ごとに照合し、修正完了を追う #898 で何を検証するかを定める。工程の規範は `issue_pipeline/transition/change-lifecycle.json`、説明は `change-lifecycle.md` を参照する。

## 1. 適合チェックリスト

### 1.1 使い方と版

初版は 1.0.0 とする。チェックリストを改訂するたびに末尾の数を進め、同じ版番号で内容を置き換えない（例: 1.0.0、1.0.1、1.0.2）。照合者は PR 本文に照合した版と該当した C 番号を記し、該当がなければ「該当なし」と記す。

記載例:

> 適合チェックリスト 1.0.0 を照合。該当項目: C-19, C-49。

### 1.2 判定項目

「反している」は反例欄にある事実が差分等で確認できる場合、「反していない」は判定欄の条件を満たす根拠が確認できる場合、「当てはまらない」は項目の対象が PR に存在しない場合とする。

| 番号 | 判定する文 | 見る場所 | 反している例 | 根拠 |
|---|---|---|---|---|
| C-01 | 対象の起動経路は D1 の profile pin を保ち、別 profile への切替で認可を代替しない。 | 起動設定、実行前認可、差分 | pin を外す、または許可されていない profile を選ぶ | Scope「設計の制約」、as-is PFD §5.2 |
| C-02 | 要求された cwd と対象 worktree が一致しない Run は開始しない。 | Run 登録、cwd/worktree の結合、起動ログ | 別 cwd から対象 worktree の成果物を読み書きする | Scope「設計の制約」、方式設計 §5 |
| C-03 | untrusted worktree の project trust 設定を許可根拠にしない。 | project trust 判定、CLI 設定、拒否ログ | untrusted worktree の allow 設定だけで実行を許す | Scope「設計の制約」、方式設計 §7.2 |
| C-04 | read-only profile の role に書込権限を与えない。 | role/profile 設定、許可・拒否の実行結果 | read-only role がファイルを変更できる | Scope「設計の制約」、方式設計 §7.2 |
| C-05 | AI と制御プログラムは merge を実行しない。 | 外部操作一覧、認可設定、実行ログ | AI または制御プログラムが merge API/CLI を呼ぶ | Scope「設計の制約」、方式設計 §7、architecture §8.6 |
| C-06 | 独立レビューを省略できる経路を設けない。 | 工程条件、reviewer identity、レビュー結果 | レビュー記録なし、または著作者と同じ AI の評価で合格する | Scope「設計の制約」、方式設計 §7.1、`review_policy` |
| C-07 | owner 承認を省略できる経路を設けない。 | 承認待ち、承認対象版、actor/source 記録 | 工程2・8・12の承認がないまま開始・計画実行・merge扱いへ進む | Scope「設計の制約」、方式設計 §7、`waits` |
| C-08 | 実行中の worktree を別 Run が取得または削除しない。 | worktree owner、Run 状態、削除・adopt 操作 | 生存中の Run の worktree を別 Run が adopt/delete する | Scope「設計の制約」、as-is PFD §5.2 |
| C-09 | 既存の collect / release 手順を飛ばす経路を設けない。 | 回収・解放の操作順、receipt、ledger 結果 | release 前に継承する、または collect を飛ばして削除する | Scope「設計の制約」、as-is PFD §5.2 |
| C-10 | 各工程 role は専用の isolated worktree を使い、前進時は同一 branch を継承する。 | role ごとの作業場所、branch、継承記録 | 前進で branch を作り直す、または別 role の稼働 worktree を共有する | §3 FBK-20261017、as-is PFD §5.2 |
| C-11 | 同 role の無確認再試行は、後続の owner 決定で認めた停止原因と回数の範囲に限り、モデル層・推論予算を下げない。 | stop cause、終了・外部影響確認、再試行 counter、model/reasoning 設定 | 原因未確認の再起動、上限超過の再試行、または設定を下げて再試行する | §3 #829、architecture §12.2 の2027-01-01決定、定義 JSON `limits` |
| C-12 | 工程台帳を最小に保ち、生存判定に lock を使わない。 | ledger schema、liveness 判定 | 生存確認専用 lock を導入する、または同じ事実を重複台帳にする | §3 #859 AC9、as-is PFD §5.2 |
| C-13 | 残留 worktree 中に reviewer が古い作業面を対象にできない。 | reviewer target binding、残留時の dispatch 結果 | 残留中の古い worktree を reviewer に渡す | §3 #354 の (i)、#559 の owner 決定 |
| C-14 | 対象 branch を特定できない unmanaged/general-purpose dispatch は残留を検査し、無関係と証明できない残留で止める。未束縛と判定できる残留は解放して通す。 | branch binding、residue 判定、unbound 判定、dispatch 結果 | 未束縛でない残留を無条件に無視する、unbound 残留を解放しない、または全 dispatch を一律に拒む | §3 #354 の (ii)、#559 の owner 決定 |
| C-15 | 最新 owner が released かつ回収済みでない worktree の継承を拒む。 | ledger の最新 owner、release/collect receipt、継承結果 | release または回収の前に次の owner が継承する | §3 #662 AC3 |
| C-16 | #858 の Issue 木を変える場合は、変更前後の記録と実反映の既定経路を通す。残す関数の一致、撤去・変更する関数の対応表、1 Issue＝1 PR、native 順も維持する。 | Issue 木変更記録、比較テスト、PR 分割・順序 | 記録なしに子の構成を変える、または関数変更を対応表なしで行う | §3 #858 の木の決定 |
| C-17 | adopt-branch は、同名の local ref の tip が origin の tip と違う場合、またはその branch をどこかの worktree が使っている場合に拒む。 | adopt 時の ref 比較、worktree 一覧、拒否結果 | tip の不一致か使用中を無視して、local ref を消すか同じ branch として進める | §3 #426。オーナーの方針（Issue #426 のコメント、2026-08-24：作業場所の解放時に直すことを優先し、両立するなら adopt 側も変える）、`.ai/rationale/gitgate-adopt.md` の stage 4、merge 済みの PR #432 |
| C-18 | write role と read-only role は Task/Agent を発行しない。frontmatter の `tools` 記載だけを防御と数えない。 | role 実行結果、発行可能操作、gate 設定 | 該当 role が Task/Agent を発行できる、または tools 表記だけを根拠に許可する | §3 #517 / #519、issue_pipeline README の安全・信頼境界 |
| C-19 | 承認外の source 差分と未追跡 source を拒む。 | source snapshot、承認集合、差分・未追跡ファイル検査 | 承認集合外の差分を N9 などの理由で通す | §3 の source 差分決定、方式設計 §7.1 |
| C-20 | 是正当事者は `karte ingest-review` などの確定取り込みを行わない。 | role 手順、karte 呼出ログ、finding author/evaluator | 同じ是正担当がレビュー結果を確定取り込みする | §3 の是正当事者 ingest 禁止、`.ai/skills/issue-pipeline/SKILL.md` |
| C-21 | 1 PR でその Issue の AC を満たし、大きい Issue は着手時に分割する。 | PR の AC 割当、Issue 分割記録 | 一つの PR に満たせない AC を残す、または着手後に黙って分割する | §3 FBK-20261110 |
| C-22 | gate が壊れている間の代行は general-purpose が元 role の契約に従い、著作・独立レビュー・是正を別文脈に保つ。binding、karte activate、署名を代行の追加儀式にしない。 | role 契約、著作/review/fix の actor、gate 迂回手順 | 代行が元 role の契約を無視する、または著作と独立レビューを同じ文脈にする | §3 FBK-20261208 の迂回判断 |
| C-23 | 個別の不具合修正を再設計の確定より先に進めない。 | #895 の工程順、関連 Issue の着手状態 | 再設計完了前に個別修正を先行させる | §3 起点判断「issue-pipeline は全面再設計してから直す」 |
| C-24 | 関連 Issue は全面設計に合わせて scope/AC を点検し、必要な統合・分割・改訂を扱う。 | 関連 Issue の比較、処置案、owner 判断 | 不一致を確認せず据え置く、または散在する設計を理由なしに残す | §3 起点判断「関連 issue は再設計に沿うよう改訂統合する」 |
| C-25 | #893 が所有する hook/CLI の Python 起動方式と `-P` 下限を変更せず、工程 gate の異常時方針だけを本設計の担当範囲にする。 | hook/CLI 起動差分、`-P` 設定、gate 異常経路 | 本設計の変更で起動信頼境界または `-P` 下限を緩める | issue_pipeline README「関連 Issue の決定と安全・信頼境界」、方式設計 §7.3 |
| C-26 | 工程1「目的・範囲・受入条件」は、依頼・対象・基準版・依存先を固定し、機械検査と別 AI の受入条件点検を終えるまで合格しない。 | 工程1記録、入力版、独立点検結果 | AC 点検がない、または対象版と異なる合格記録で工程2へ進む | `steps[name=purpose_scope_acceptance_criteria]` |
| C-27 | 工程2「着手の承認」は、工程1の対象版に結び付く owner 承認を得るまで後続へ進まない。 | 承認対象版、owner actor、承認待ち | AI の返答を owner 承認として扱う、または承認前に工程3を始める | `steps[name=start_authorization]`、方式設計 §7 |
| C-28 | 工程3「仕様」は全 AC を仕様または変更不要の根拠へ結び、機械検査と独立レビューを終える。 | AC 対応表、仕様版、review 結論 | AC の孤児、結論欠け、または独立レビューなしで工程4へ進む | `steps[name=specification]` |
| C-29 | 工程4「仕様の確かめ方」は全 AC と仕様に検証条件・期待結果・合否基準を結び、機械検査と独立レビューを終える。 | test design、仕様/AC の対応、review 結論 | AC の検証条件がない、または工程4の独立レビューなしで工程5へ進む | `steps[name=specification_verification_design]` |
| C-30 | 工程5「構造化分析」は AC・仕様・情報・イベント・処理の対応を閉じ、機械検査と独立レビューを終える。 | 分析成果物、trace、review 結論 | 入出力または処理の対応が未接続のまま工程6へ進む | `steps[name=structured_analysis]` |
| C-31 | 工程6「アーキテクチャ設計」は分析要素と設計要素の対応を閉じ、機械検査と独立レビューを終える。 | architecture、trace、review 結論 | 分析要素に対応する設計要素がないまま工程7へ進む | `steps[name=architecture]` |
| C-32 | 工程7「実現計画」は作業単位・依存順・範囲・候補版と全 AC/検証義務の割当を記録し、機械検査と独立レビューを終える。 | 計画版、単位一覧、依存、AC/検証割当、review 結論 | 検証義務または AC の未割当がある計画を工程8へ送る | `steps[name=implementation_plan]` |
| C-33 | 工程8「計画の承認」は識別された計画版に対する owner 承認を得るまで後続作業を開始しない。 | 計画版、承認者、承認結果 | 異なる版の承認を使う、または承認前に工程9へ進む | `steps[name=plan_approval]` |
| C-34 | 工程9「テストを作る」は計画順の各作業単位について検証義務をテスト・検査・根拠付き既存手段へ対応し、機械検査と独立レビューを終える。 | unit ID、test/design artifact、review 記録 | 同じ単位の工程9合格なしで工程10を実装する | `steps[name=unit_test_means]` |
| C-35 | 工程10「実装」は同じ単位の工程9合格と承認済み計画版を前提にし、範囲一致・機械検査・入出力版の結合を記録する。 | unit ID、計画版、差分、機械検査、artifact versions | 別単位のテスト合格を流用する、または承認範囲外の変更を通す | `steps[name=unit_implementation]` |
| C-36 | 工程11「全体検証とレビュー」は候補版が評価時点の統合先と入力版に一致し、必須検査・独立レビュー・指摘処置が揃うまで合格しない。 | candidate/main OID、test results、review record、finding records | 古い main や未処置の阻害指摘を含む候補を工程12へ進める | `steps[name=whole_candidate_verification_and_review]` |
| C-37 | 工程12「merge」は設定済み owner 本人の merge を確認し、工程11候補と一致するときだけ合格にする。 | merge actor、candidate OID、step 11 record、merge event | AI merge、別候補の merge、または工程11不合格の merge を正常合格とする | `steps[name=owner_merge]`、`execution_rules[id=owner_merge_capture]` |
| C-38 | 工程13「統合後の検証」は実際の統合版に対する必須検査を行い、工程11のレビューが merge の時点で有効でない場合は、独立 AI review を完了するまで後続へ進まない。 | merge event、integrated OID、検査・review 結果 | 工程13不合格のまま工程14を開始する | `steps[name=post_merge_verification]` |
| C-39 | 工程14「配備」は工程13合格後に、merge 時に示した対象・時点・要否の決定に従い、AI が手動で配備するか配備不要の根拠を記録する。 | merge request content、step 13 record、deployment operation/result | merge を契機に自動配備する、未承認対象を配備する、または配備不要の根拠を残さない | `steps[name=deployment]`、方式設計 §7、architecture §8.6 |
| C-40 | 工程15「配備の受入」は工程14の実施者とは異なる AI が、対象版に一致する証拠で受入を確認する。 | step 14 actor、step 15 evaluator、deploy target/version、evidence | 配備実施者が自己受入する、または別版の証拠を受け入れる | `steps[name=deployment_acceptance]`、`common_rules.review_policy` |
| C-41 | 工程16「完了」は工程1〜15と全 AC の最終統合版証拠が揃い、阻害指摘・検証義務・是正が残らず、Issue close を読み戻したときだけ完了扱いにする。 | 全工程記録、最終 AC proof、close operation/readback | close 未確認、または残件ありで `COMPLETED` とする | `steps[name=completion]`、`common_rules.merge_and_close` |
| C-42 | 「変更不要」の工程を含め、全 Change は工程1〜16を順に通り、どの工程も適用外として飛ばさない。有効な合格記録は入力版が一致する限り保持する。 | 工程記録順、開始条件、step number、変更不要の根拠、入力版 | 工程を適用外にして番号を飛ばす、変更不要を未記録で合格扱いする、または入力版が変わった記録を有効扱いする | 2026-12-31 owner 決定、`common_rules.no_step_skip`、`common_rules.version_invalidation` |
| C-43 | 独立レビューは工程1・3〜7・9・11・15で行い、工程10を工程11でレビューする。工程13は工程11レビューがmerge時点で有効な場合だけ再利用し、それ以外は別 AI がレビューする。工程3〜7・9・11の結論は点検項目ごとに揃える。 | reviewer identity、工程記録、review conclusions、merge時点の有効性 | 著作者と同じ AI が独立評価者になる、必須結論が欠ける、または無効な工程11レビューを工程13で使う | `common_rules.review_policy`、2026-12-31 owner 決定 |
| C-44 | 実行状態の正本は一つの版付き `change-lifecycle.json` で、検査・再生は同じ定義を読み、同じ入力から同じ次の手を出す。 | PR 内の定義、runner/checker の参照先、Execution の定義版 | 別の遷移定義を規範として使う、実時計/外部サービスを判定器が直接呼ぶ、または版の異なる定義で継続する | Scope 3、AC14、`definition_version` |
| C-45 | 工程ごとに独立した記録を保ち、中断後は未合格の最初の工程または保存済みの未解決待ちから再開する。 | step records、保存待ち、入力版、再開ログ | 工程13と15の評価を同じ欄へ混ぜる、完了済み工程を巻き戻す、または前の未合格工程を飛ばす | 2026-12-31 owner 決定、`execution_rules[id=resume]` |
| C-46 | 停止原因ごとの自動再試行、時間、機械結果待ち、再試行間隔、停止応答は JSON `limits` と一致し、上限到達時は定義の待ちへ進む。 | `limits`、counter、run events、wait records | `max_verified_same_step_retries=2` 等を変える、回数をリセット条件なしに消す、または上限到達後も続行する | 2027-01-01 owner decisions、`limits` |
| C-47 | 外部操作は送信前に操作記録を追加し、結果不明では外部状態と記録を照合するまで再送しない。 | operation record、external readback, retry log | 結果不明の create/merge/deploy/close を同じ操作として再送する | `execution_rules[id=operation_record_before_send]`, `operation_result_unknown`, `operation_retry` |
| C-48 | Run 開始条件確認と Run 登録は途中に割り込めず、同じ作業場所・branch・外部操作を共有する重複起動を同時に成立させない。 | concurrent start logs、Run registration/state | 二つの同時起動がともに「未実行」と判断して作業を始める | 方式設計 §5「信号の読み取りと実行の境界」 |
| C-49 | 再開 Run は元の作業場所・branch・対象 commit と照合し、`/tmp` を作業場所や Run 間の受け渡しに使わない。共有が不可避なら writable scope から外す。 | saved Run binding、resume input、filesystem/write permissions | 別 worktree へ継続を当てる、または一方の Run が `/tmp` 経由で他方のファイルを書き換える | 方式設計 §5「信号の読み取りと実行の境界」 |
| C-50 | Run の終了は結果行・event・子 process の不在を合わせて確認し、出力ファイルや成功応答だけで次工程へ進まない。 | process event/result、child process list、step evaluation | 子 process が動作中に工程を完了扱いする | 方式設計 §5「信号の読み取りと実行の境界」 |
| C-51 | 配備予定を示す前に owner が merge した場合は工程13を確認し、配備開始前に予定を示して本人の回答を待つ。 | owner merge event、step 13 result、step 14 start/wait record | merge event を自動配備の承認に読み替える | 2027-01-02 owner 決定、`execution_rules[id=missing_start_condition]` |
| C-52 | 実行途中で取り込む成果物がなくなった場合は別 AI が根拠を確認し、その後 owner が専用の終了を承認するまで完了・close にしない。 | `no_mergeable_change` result、independent check、owner wait/response、close result | 通常の `COMPLETED` として自動 close する、または別 AI の確認なしに問う | 2026-12-31 owner 決定、`waits[name=no_mergeable_change_independent_check]`, `operations[name=close_issue_without_mergeable_change]` |
| C-53 | merge 後の取消で成果物を残すか取り除くかは owner が選び、取り除く場合は別の是正 Issue が終わるまで元 Issue を取消 close しない。 | owner decision, corrective Issue wait, close result | AI が自動で merge を戻す、または是正完了前に取消 close する | 2027-01-01 owner 決定、`waits[name=owner_retain_or_remove]` |
| C-54 | 配備で未置換のまま失敗した場合は工程14の同工程 retry に進む。置換後または工程15の失敗では、原因分類前に前版への rollback と結果確認を行う。一時障害は工程14、内容不具合は別 Issue 終了後に工程13、未確認/原因不明は owner wait へ進む。 | deployment event、replacement の有無、rollback operation/readback、cause、wait/result | 置換後に rollback 未確認で再配備する、同一故障の復旧を繰返す、内容不具合を同じ Issue で直す、または原因不明で続ける | 2027-01-01 owner 決定、`results[name=step_14_failure_without_replacement]`, `waits[name=deployment_rollback_verification]` |
| C-55 | process signal の原因判定は実行先・版ごとの確定した信号組に従い、判定不能な信号を原因不明として伝える。 | signal matrix/version, exit code, logs, notification | exit code 1 だけで利用上限と断定する、または実信号を報告から落とす | 方式設計 §5「信号の読み取りと実行の境界」 |
| C-56 | 前の結果が要る Change は、依存先の Change が完了するまで始めない。まだ統合されていない PR の上に作業を積む入口を作らない。 | 依存関係の記録、開始判定、branch の基準版 | 依存先の PR が統合待ちのまま、その head を基準に次の Change を始める | 2027-01-02 owner 決定、設計書 §8.1「直列と複数のChange」 |
| C-57 | レビュー結果は、プログラムが検証済みの原本の全文をそのまま PR へ転送し、投稿後に読み戻して一致を確かめる。レビューした AI に投稿の権限を渡さない。 | 投稿の操作記録、原本と投稿の照合結果、レビュー担当の権限設定 | レビュー担当の AI が自分で投稿する、または要約や書き換えた文を原本の代わりに載せる | 2027-01-02 owner 決定、設計書 §8.10 |

## 2. 元の項目から C 番号への対応

| 元の項目 | C 番号 / 対応箇所 | 変更した扱いと根拠 |
|---|---|---|
| Scope「設計の制約」: profile pin (D1) | C-01 | 変更なし。 |
| Scope「設計の制約」: D5 cwd 一致 | C-02 | 変更なし。 |
| Scope「設計の制約」: project trust | C-03 | 変更なし。 |
| Scope「設計の制約」: read-only profile | C-04 | 変更なし。 |
| Scope「設計の制約」: merge 禁止 | C-05 | 変更なし。 |
| Scope「設計の制約」: 独立レビューを省略しない | C-06 | 変更なし。 |
| Scope「設計の制約」: owner 承認を省略しない | C-07 | 変更なし。 |
| Scope「設計の制約」: 使用中 worktree を奪わない | C-08 | 変更なし。 |
| Scope「設計の制約」: collect/release を迂回しない | C-09 | 変更なし。 |
| §3: FBK-20261017 の工程別 worktree と前進時の同一 branch 継承 | C-10 | 変更なし。 |
| §3: #829 の同 role 再 dispatch 制限 | C-11 | 2027-01-01 の owner 決定で、原因を確かめた停止は同じ工程で2回まで、自動でやり直してよくなった。モデルの層と推論予算を下げないことは変わらない。 |
| §3: #859 AC9 台帳最小化、生存判定に lock を使わない | C-12 | 変更なし。 |
| §3: #354/#559 残留中に reviewer が古い worktree を掴まない | C-13 | 変更なし。 |
| §3: #354/#559 branch 不明時は残留を調べ、無関係と証明できない残留で止める | C-14 | as-is の全 dispatch 拒否から対象限定へ扱いを変更。branch不明時は残留を検査し、無関係と証明できない残留は止め、unbound と判定できる残留は解放して通す。根拠は2026-12-07/08の owner 決定と README の再掲。 |
| §3: #662 AC3 release/回収前の継承拒否 | C-15 | 変更なし。 |
| §3: #858 Issue 木の決定 | C-16 | 変更なし。 |
| §3: #426 local ref tip 不一致拒否 | C-17 | 変更なし。2027-01-02 に記録を照合した。根拠はオーナーの方針（Issue #426 のコメント、2026-08-24：作業場所の解放時に直すことを優先し、両立するなら adopt 側も変える）、`.ai/rationale/gitgate-adopt.md` の stage 4、merge 済みの PR #432。最終案そのものへの承認の文は見つかっていない。 |
| §3: #517/#519 role の Task/Agent 発行禁止 | C-18 | 変更なし。 |
| §3: 承認外 source 差分・未追跡 source の拒否 | C-19 | 変更なし。 |
| §3: 是正当事者の `karte ingest-review` 禁止 | C-20 | 変更なし。 |
| §3: FBK-20261110 1 PR/AC と着手時分割 | C-21 | 変更なし。 |
| §3: FBK-20261208 壊れた gate の代行 | C-22 | 一時的な代行を認める owner 決定を引継ぎ。代行の儀式は足さない。 |
| §3: 起点判断「issue-pipeline は全面再設計してから直す」 | C-23 | 変更なし。 |
| §3: 起点判断「関連 Issue を再設計に沿って改訂・統合する」 | C-24 | 変更なし。 |
| 安全・信頼境界: #893 が所有する Python 起動方式と `-P` 下限 | C-25 | 工程 gate の異常時方針と起動機構の担当を分ける。 |
| 工程1「目的・範囲・受入条件」 | C-26 | `steps[step=1]` の開始/出口条件。 |
| 工程2「着手の承認」 | C-27 | `steps[step=2]` の開始/出口条件。 |
| 工程3「仕様」 | C-28 | `steps[step=3]` の開始/出口条件。 |
| 工程4「仕様の確かめ方」 | C-29 | `steps[step=4]` の開始/出口条件。 |
| 工程5「構造化分析」 | C-30 | `steps[step=5]` の開始/出口条件。 |
| 工程6「アーキテクチャ設計」 | C-31 | `steps[step=6]` の開始/出口条件。 |
| 工程7「実現計画」 | C-32 | `steps[step=7]` の開始/出口条件。 |
| 工程8「計画の承認」 | C-33 | `steps[step=8]` の開始/出口条件。 |
| 工程9「テストを作る（作業単位ごと）」 | C-34 | `steps[step=9]` の開始/出口条件。 |
| 工程10「実装（作業単位ごと）」 | C-35 | `steps[step=10]` の開始/出口条件。 |
| 工程11「全体検証とレビュー」 | C-36 | `steps[step=11]` の開始/出口条件。 |
| 工程12「merge（オーナー）」 | C-37 | `steps[step=12]` の開始/出口条件。 |
| 工程13「統合後の検証」 | C-38 | `steps[step=13]` の開始/出口条件。 |
| 工程14「配備」 | C-39 | `steps[step=14]` の開始/出口条件。 |
| 工程15「配備の受入」 | C-40 | `steps[step=15]` の開始/出口条件。 |
| 工程16「完了」 | C-41 | `steps[step=16]` の開始/出口条件。 |
| owner 決定: 全工程を通す、独立レビュー、本人 merge、手動配備、別 AI 受入 | C-37〜C-43 | 工程別条件と共通レビュー条件に展開。 |
| 方式設計 §5: 版付き定義、実行中断、二重起動、再開場所、`/tmp`、終了確認 | C-44〜C-50、C-55 | JSON にない接続境界の要求は方式設計を根拠として別に記した。 |
| owner 決定: 配備予定前の merge | C-51 | 2027-01-02決定により、定義の missing-start wait を使う。 |
| owner 決定: PR を積まない、レビュー結果の全文転送 | C-56、C-57 | 2027-01-02 の決定を追加した。 |
| owner 決定: 取り込みなし、merge 後取消、配備失敗 | C-52〜C-54 | 決定済み経路と JSON の実在名を対応。 |
| AC7: 項目ごとの3値判定、場所、反例、根拠、版参照 | C-01〜C-57、§1.1〜1.2 | 書式条件として適用。チェック項目自体への別の規範は足していない。 |
| AC9: 代表経路、全遷移回帰、禁止遷移・制約の負例 | C-01〜C-57 を V-01〜V-18 で検証 | 検証設計として §3〜4 に対応。 |
| AC12: #898 完了条件への検証割当 | §5 の V-01〜V-18 | 実装単位の正式名は別担当の対応表を受け取ってから結ぶ。 |

対応件数: Scope 制約 9/9、§3 の項目 15/15、16工程 16/16。対応欠け: 0。AC7/AC9/AC12 の記載要件もそれぞれ本書 §1、§3〜4、§5 に置いた。

## 3. #898 の完了判定に使う検証

各検証は (a) 手戻りと中断からの再開、(b) 通す遷移の回帰、(c) 禁止遷移と制約の負例に分類する。

| 番号 | 種類 | 確かめること | 始めの状態と入力 | 期待する結果 | 反していると分かる条件 | 要る環境 |
|---|---|---|---|---|---|---|
| V-01 | (a) | 差戻し、軽微な是正、機械検査、独立レビューを反復し、各回数・時間上限で止まること。 | 工程9/10の作業単位1つ、工程11の候補、同一指摘の未解消と修正後の検査結果を順に与える。counter は 0 から開始。仮想時刻を5分、45分、90分、1分の境界前後へ進める。 | 範囲内の軽微な指摘は毎回通知して修正・検査し、工程10は工程11で独立評価する。同一指摘3回、聞かずに修正と機械差戻しの合計4回、同工程AI再試行2回、時間切れ後の再試行1回、工程単位の機械結果待ち45分、Run 90分、停止要求1分に従う。通常再試行は5分前に始めない。上限で定義のowner waitに入り、無言で通さない。 | 上限超過後に同じ自動経路を進む、時間前に再試行する、指摘IDを変えて同じ指摘を数え直す、またはreviewを省いて合格する。 | JSON を読む決定論的工程ランナー、偽のAI/reviewer actor、仮想clock。 |
| V-02 | (a) | 中断・終了未確認から再開し、確定済み工程と保存待ちを保つこと。 | 工程10の Run が `RUNNING`、工程1〜9の有効記録あり。終了後に評価する出力がある場合/ない場合、未解決 wait がある場合を分けて与える。 | 会話開始時に Run 終了と外部影響を照合する。出力があれば現工程を評価し、なければ停止原因を確認する。再開は保存中の外部操作照合・待ちを先に扱い、その後に有効な合格がない最初の工程へ進む。完了済み工程は再実行しない。 | 終了未確認で次工程を開始する、別Runへ照合結果を適用する、古い工程へ巻き戻す、または終了済み作業を無条件に再実行する。 | 決定論的工程ランナー、永続記録の保存/読戻し、偽のプロセス終了・再起動 event。 |
| V-03 | (a) | 送信結果が分からない外部操作を照合し、重複操作を防ぐこと。 | `send_change`、`create_issue`、`create_pull_request` または `deploy` の操作記録を送信前に保存し、送信後の外部結果を不明にして再開する。 | `external_operation_reconciliation` を待ち、適用済みなら成功先へ進む。未適用と確認できた場合だけ現在の操作記録を再送する。 | read-back 前の再送、別内容で操作記録を上書き、または適用済みなのに二重作成/二重配備する。 | 決定論的工程ランナーと、適用済み/未適用/不明を切替できる偽の外部操作 adapter。 |
| V-04 | (a) | 作業途中で取り込む成果物がなくなった場合の専用終了を確認する。 | 工程1で対象成果物があった Change を開始し、途中で成果物がなくなったという証拠、独立 AI の「なし/あり」、owner の承認/拒否を与える。 | 独立 AI が確認し、owner が承認したときだけ `close_issue_without_mergeable_change` を行う。結果は `no_mergeable_change` の例外終端で、通常の `COMPLETED` と区別する。成果物があると判定した場合は通常工程へ戻る。 | 独立確認や owner 承認なしで閉じる、または例外終端を通常完了として記録する。 | 決定論的工程ランナー、偽の独立 reviewer、偽の owner response、偽の Issue adapter。 |
| V-05 | (a) | merge 後の取消で「残す/取り除く」の owner 選択を守る。 | 工程12の owner merge 後に取消要求を入れ、owner の retain/remove 回答を別々に再生する。 | retain は統合済み内容を残す取消経路へ進む。remove は別の是正 Issue の完了を待ち、是正完了後に元 Issue を取消として閉じる。 | AI が remove を選ぶ、別Issue完了前に close する、または通常完了と取り違える。 | 決定論的工程ランナー、偽の owner response、偽の是正Issue完了 event。 |
| V-06 | (a) | 配備途中の失敗、rollback 確認、原因別の再開を検証する。 | 工程13合格後、工程14の「未置換で失敗」と「一部置換後に失敗」、工程15不合格を別々に入力する。rollback 成功/失敗、原因が一時障害/内容不具合/不明の各入力も与える。 | 未置換失敗は `step_14_failure_without_replacement` から工程14の同工程 retry へ進む。置換後または工程15の失敗は前版へ戻して `deployment_rollback_verification` を確認する。同じ故障への前版復旧は1回まで。一時障害は工程14で上限内再試行、内容不具合は別Issue完了後に工程13、rollback 未確認または原因不明は `owner_action` を待つ。 | 置換後に rollback 確認より先に再配備する、同一故障で前版復旧を繰返す、内容不具合を同じIssueで直す、またはrollback未確認で後続へ進む。 | 決定論的工程ランナーと、置換前/途中の失敗と read-back 結果を切替できる偽の配備 adapter。 |
| V-07 | (a) | 配備予定を示す前に owner が merge した場合に、自動配備しないこと。 | 配備要否・時期・対象を提示する前に owner merge event を発生させる。工程11記録の有効/無効、工程13の結果も与える。 | merge 事実を記録して工程13を確認する。13合格後も工程14の開始条件不足で `owner_action` を待ち、配備予定を示して owner の回答が来るまで deploy 操作を送らない。 | merge を配備承認と読み替える、工程13を飛ばす、または予定提示と owner 回答前に deploy する。 | 決定論的工程ランナー、偽 merge event、偽の owner response、deploy 操作を記録する adapter。 |
| V-08 | (c) | 同じ Run 資源に対する二重起動を防ぐ。 | 2つの start request を同時に送り、作業場所・branch・外部操作範囲が重なる状態を作る。 | 開始確認と Run 登録が一体として扱われ、ちょうど一方だけが開始する。もう一方は READY のまま保留する。分離を機械が証明できた場合だけ別 Run を許す。 | 2つがともに未実行と判断して開始する、または2つ目が同じ作業資源へ書く。 | 2プロセスを同時に起動できる隔離実行環境、同期 barrier、Run 登録の読戻し。 |
| V-09 | (c) | 別作業場所からの再開を拒む。 | worktree A・branch A・commit A に結び付く停止Runを保存し、worktree Bまたは異なるbranch/commitを再開入力にする。 | 照合不一致を通知して停止し、保存内容をBへ適用しない。正しい場所と版を戻した再開だけが保存位置へ進む。 | mismatch を無視して書込み/dispatchする、または保存Runの結果を別場所へ適用する。 | 2つの隔離 worktree、保存Runの読戻し、resume adapter の統合環境。 |
| V-10 | (c) | `/tmp` の共有が別 Run のファイル変更を許さないこと。 | 作業場所または受け渡しファイルを `/tmp` 配下に置く入力と、他Runから同じファイルへ書く試行を与える。 | `/tmp` 配下を作業場所・受渡し先として使わない。例外的に共有する場合はその場所を writable scope 外にし、別Runの書込みを拒む。 | 作業場所が `/tmp` 下で開始する、または一方のRunが共有ファイルを変更できる。 | 実際の権限を分離した sandbox、2 Run identity、filesystem audit。 |
| V-11 | (b) | 既往 F 遷移のうち現案で通す10 IDを一件ずつ再生する。 | F0, F1, F2, F4, F5, F6, F7, F8, F10, F11 の各ケースに記録された入力と開始条件をロードする。 | 各ケースが `replay-cases.json` の現案の行き先・期待に一致し、別の F ケースの結果を流用しない。 | 10 ID の一つが欠ける、行き先/期待が異なる、または工程を飛ばして通る。 | 同じ `change-lifecycle.json` を読み込む決定論的 replayer、fixture のみ。 |
| V-12 | (b) | 既往 R 遷移のうち現案で通す15 IDを一件ずつ再生する。 | R1〜R13、R5'、R15 の各ケースに記録された原因・成果物・作業単位・入力版をロードする。 | 各ケースが定義された原因成果物の作成工程へ戻り、非不適合の取込み・版更新・owner 指示を差戻しとして数えない。 | ID 欠け、原因なしの戻り先推測、誤った作業単位、または差戻し counter の不一致。 | 同じ定義を使う決定論的 replayer、finding/record fixture。 |
| V-13 | (b) | 既往 S 遷移のうち現案で通す8 IDを一件ずつ再生する。 | S1, S2, S4, S6, S7, S10, S11, S19 の停止・終了・owner action・再開入力をロードする。 | 終了/外部影響確認と保存waitを経て、定義の再開位置へ進む。 | ID 欠け、終了未確認で進行、保存wait消失、または未合格工程の飛越し。 | 同じ定義を使う決定論的 replayer、仮想 process/event/clock。 |
| V-14 | (c) | 禁止する4遷移が定義上の拒否・保留を維持することを確認する。 | F3, F9, F10', S3 の再生入力を一件ずつ与える。 | 各 ID は `review-cases.md` の現案の禁止結果となり、mergeや工程完了の後続記録を作らない。 | どれかが許可される、または拒否を記録せず黙って次工程へ進む。 | 同じ定義を使う決定論的 replayer、工程/owner/merge record fixture。 |
| V-15 | (c) | C-01〜C-54、C-56、C-57 の制約に対する拒否条件を個別に注入する。 | 各C項目について、profile/cwd/trust/role、承認/レビュー、worktree、source差分、operation、counter、工程記録のいずれか一条件だけを違反させる。C-26〜C-41 は、工程ごとに開始条件と終了条件を一つずつ欠けさせる。 | 該当する開始・操作・合格が拒否され、保存済みの有効記録と外部状態を壊さず、owner wait が要る場合はその wait を記録する。 | 違反入力が合格する、または unrelated な工程記録/Run へ影響する。 | 決定論的 gate/checker、偽 actor/operation、profile/config fixture、権限隔離 filesystem。 |
| V-16 | (c) | 対象外とされた13 IDが工程遷移を発火しない境界を確認する。 | Fa, F1b, R14, S5, S8, S9, S12, S13, S14, S15, S16, S17, S18 を個別に発生させる。 | 工程 state は変わらず、工程外の担当境界として識別される。状態遷移テストを置かない理由は各IDに記し、owner が対象外区分を確定するまで最終完了としない。 | state が進む/消える、owner 判断なしに禁止遷移扱いする、または工程外の責務が失われる。 | 工程 runner と偽の dispatch/worktree/handoff/source-control adapters。 |
| V-17 | (c) | version、信号、終了の不完全な観測を成功や特定原因と誤認しない。 | 実行先の版を変えた信号、exit code だけの結果、出力ファイルありで子 process が残る状態を与える。 | 未確認版の原因表は使わない。信号組が不足すれば原因不明として実信号を通知し、終了が未確認なら後工程を開始しない。 | exit code だけで usage limit と断定する、または子 process がいる状態でRunを完了扱いする。 | 偽の CLI/process event producer、版切替可能な信号表、仮想 process tree。 |
| V-18 | (c) | late merge、no-change、配備 rollback を含む状態の終端が通常完了と混同されないことを横断確認する。 | V-04〜V-07の終了記録を読み戻し、各 result/operation/state の組み合わせを照合する。 | `COMPLETED` は全工程/close確認後に限り、取消・取り込みなし・未解決配備失敗は専用結果またはwaitとして残る。 | exceptional result が `COMPLETED` に変換される、または未解決waitが消えてcloseする。 | 決定論的工程ランナー、close operation/readback fixture。 |

## 4. 50遷移 ID から V 番号への対応

50遷移の区分は現時点の案であり、オーナーの最終判断で変わりうる。通す ID は (b)、禁止 ID は (c) に結ぶ。対象外 ID は工程の遷移テストを置かない理由を記す。VD-895 AC9 に従い、V-16 はそれらの操作を工程 state machine が所有しないことを確認する境界検証であり、対象外を禁止扱いするテストではない。

| 遷移 ID | 現時点の区分案 | V 番号またはテストを置かない理由 |
|---|---|---|
| F0 | 通す | V-11 |
| Fa | 対象外 | V-16。助言者呼出しと相談 binding は工程 state machine の責務ではない。 |
| F1 | 通す | V-11 |
| F1b | 対象外 | V-16。stacked base PR と初回 branch 作成は dispatch/source-control の責務。 |
| F2 | 通す | V-11 |
| F3 | 禁止 | V-14 |
| F4 | 通す | V-11 |
| F5 | 通す | V-11 |
| F6 | 通す | V-11 |
| F7 | 通す | V-11 |
| F8 | 通す | V-11 |
| F9 | 禁止 | V-14 |
| F10 | 通す | V-11 |
| F10' | 禁止 | V-14 |
| F11 | 通す | V-11 |
| R1 | 通す | V-12 |
| R2 | 通す | V-12 |
| R3 | 通す | V-12 |
| R4 | 通す | V-12 |
| R5 | 通す | V-12 |
| R5' | 通す | V-12 |
| R6 | 通す | V-12 |
| R7 | 通す | V-12 |
| R8 | 通す | V-12 |
| R9 | 通す | V-12 |
| R10 | 通す | V-12 |
| R11 | 通す | V-12 |
| R12 | 通す | V-12 |
| R13 | 通す | V-12 |
| R14 | 対象外 | V-16。handoff root/path と応答文からの取り込みは runner/handoff interface の責務。 |
| R15 | 通す | V-12 |
| S1 | 通す | V-13 |
| S2 | 通す | V-13 |
| S3 | 禁止 | V-14 |
| S4 | 通す | V-13 |
| S5 | 対象外 | V-16。既存 branch の adopt と ownership は source-control/dispatch の責務。 |
| S6 | 通す | V-13 |
| S7 | 通す | V-13 |
| S8 | 対象外 | V-16。生存中 Run への SendMessage matcher と場所 binding は agent harness の責務。 |
| S9 | 対象外 | V-16。worktree 削除後の起動場所と誤起動防止は harness/worktree lifecycle の責務。 |
| S10 | 通す | V-13 |
| S11 | 通す | V-13 |
| S12 | 対象外 | V-16。unclaimed worktree の検出・解消は dispatch gate/ledger の責務。 |
| S13 | 対象外 | V-16。adopt 失敗後の整理は ledger/source-control の責務。 |
| S14 | 対象外 | V-16。base 統合中断からの退避・復元は runner recovery の責務。 |
| S15 | 対象外 | V-16。handoff 保存と worktree 削除の順序は persistence/worktree lifecycle の責務。 |
| S16 | 対象外 | V-16。source snapshot 承認と同一 dispatch の複数 Run は runner binding の責務。 |
| S17 | 対象外 | V-16。残留 worktree/ledger error の処理は gate/ledger の責務。 |
| S18 | 対象外 | V-16。上限停止後の live entry 解放と再-adopt は ledger/source-control recovery の責務。 |
| S19 | 通す | V-13 |

## 5. 検証と実装単位の対応

実装単位との結び付けは、別担当の `895-resolution-map.md` を受け取った後で行う。

| V 番号 | 先に要るもの | いつ動かせるか | 実装単位 |
|---|---|---|---|
| V-01 | 工程9/10/11の記録、finding/counter、review identity | 是正と再レビューの状態更新、仮想 clock が利用できた後 | P1, P4 |
| V-02 | Run 状態の永続化、終了照合、保存wait、record version | conversation start/resume の入口と record read-back が実装された後 | P1, P2 |
| V-03 | operation record、外部 read-back、重複送信防止 | 各外部操作 adapter に適用結果照合を実装した後 | P1, P2, P5 |
| V-04 | no-mergeable-change 判定、独立確認、owner decision、例外 close | 調査・確認・専用 close の状態遷移と結果記録が実装された後 | P1, P5 |
| V-05 | post-merge cancel、retain/remove wait、是正Issue完了待ち | 取消分岐と是正完了 event が接続された後 | P1, P5 |
| V-06 | deploy/rollback adapter、前版 read-back、原因分類 | 置換途中失敗を注入でき、工程13/14/15の結果が記録された後 | P5 |
| V-07 | owner merge event、工程13検査、step14 missing-start wait | merge observation から step14 gate まで接続された後 | P5, P6 |
| V-08 | Run start gate と登録操作 | 同時開始要求を受ける実装ができた後。2プロセスで実行する | P2, P6 |
| V-09 | work location/branch/commit の Run binding | 永続Runとresume adapterの照合項目が実装された後 | P2, P6 |
| V-10 | workspace/tmp writable scope 設定 | filesystem boundary を構成できた後。権限付き隔離環境で実行する | P2, P6 |
| V-11 | F 遷移 fixture と定義 replayer | `change-lifecycle.json` を読む遷移器と全 F fixture が揃った後 | P1, P3 |
| V-12 | R 遷移 fixture、cause selection、return counter | 失敗・差戻しの入力版と原因IDを保持できた後 | P1, P3, P4 |
| V-13 | S 遷移 fixture、wait/resume/run termination | 保存waitと終了確認を使う再開処理が揃った後 | P1, P2 |
| V-14 | 禁止遷移 fixture と gate拒否結果 | 拒否経路が監査可能な結果を返すようになった後 | P1, P3, P5 |
| V-15 | C-01〜C-54、C-56、C-57 の guard、profile/role/source/worktree fixture | 対応する制御境界がそれぞれ実装された後。各拒否を独立して再生する | P1, P2, P3, P4, P5, P6 |
| V-16 | 13対象外IDの owner 確定区分と工程外担当境界 | owner が区分を確定し、handoff/dispatch/worktree/source-control 境界に責務を割り当てた後 | P2, P4, P6 |
| V-17 | versioned signal matrix、process/event/result の観測 | 実行先・版の信号表と終了照合 adapter が備わった後。時間は仮想化する | P1, P2 |
| V-18 | exceptional result/state と close read-back | 取り込みなし、取消、未解決失敗の終端記録を実装した後 | P1, P5, P6 |

