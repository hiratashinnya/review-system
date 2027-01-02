# Issue #895 不具合・関連 Issue 対応表と実装順（案）

作成基準日：2027-01-02。Issue 本文の写し、設計資料、決定記録に書かれた日付を用いる。GitHub の現在状態は参照していない。

## 1. 母集合と数え方

### 1.1 固定された母集合

母集合の正本は `issue_pipeline/README.md`「固定した母集合」と `issue_pipeline/as-is-pfd-gap.md` §§3–8。Issue 本文写し（2026-12-29 15:42:45 +0900 の独立レビュー開始時刻を記録）より前に分かっていたものを表にする。開始時刻の後に初めて分かった不具合はこの母集合へ足さず、子 Issue 案として別に記録する。

設計の機械判定根拠は `issue_pipeline/transition/change-lifecycle.json`（16工程と共通規則）である。`Issue #895本文写し（既知症状・判断入力）` はAC・既知症状の写し、`母集合境界記録（2026-12-29 15:42:45 JST）` は母集合の境界時刻を記録する。対応表の各行にも症状や欠けを短く記した。

| 種類 | 母集合の一覧 | 件数 |
|---|---|---:|
| 本文の既知不具合 | N1〜N9 | 9 |
| 1b 時点の追加不具合 | B-1〜B-3 | 3 |
| 前進・手戻り・中断再開の as-is 遷移 | F0, Fa, F1, F1b, F2〜F9, F10, F10', R1〜R15, R5', S1〜S19 | 50（F15 / R16 / S19） |
| 根本原因 | RC1〜RC14 | 14 |
| GAP | G1〜G22 | 22 |
| 文書・コード差分 | D-1〜D-7, D-9, §10候補1, §10候補2 | 10（D既存8 / §10候補2） |
| 契約欠落 | L-1〜L-3 | 3 |
| 関連 Issue の検索ヒット | 2027-01-02 14:56取得のopen検索（query `repo:hiratashinnya/review-system "#895" is:issue is:open`）。57件中#895を除く同じ56件 | 56候補 |

件数は検索候補と実装対象を混同しない。2027-01-02 14:56の保存検索は57件（#895を除く56件）。2026-12-13検索と56件で増減なし。2026-12-08以降に起票され検索に出ないopen Issueは0件。分類は候補の件数と実装対象を分け、Issueの行に実際の担当・接点・適合確認だけ／対象外理由を記す。#838〜#840は検索候補行を各1行とし、対象外22件との重複5件（#534/#607/#375/#745/#869）は重複計上しない。

### 1.2 対応表

次の197行は母集合186行と補助追跡11行を維持する。原因はK記号、検証はV番号、作成担当はP番号に分けた。50遷移のas-is動作は`replay-cases.json`の`what_happened`を記し、最終区分案を付けた。

#### 原因記号 K1〜K47

C-01等の適合チェック番号と見分けるため、根本原因はK1〜K47で表す。

| 原因記号 | 名前 | 一文の説明 |
|---|---|---|
| K1 | 固定predecessor判定 | 直前の固定工程だけを見るため、差戻しや作業単位の反復を正しく判定できない。 |
| K2 | STOP原因と再開経路の未結合 | 停止理由と、解消後に戻る工程位置が一つの記録へ結び付いていない。 |
| K3 | 初回だけのtarget binding | 初回の対象束縛を後続dispatchや同一Runの再開へ引き継げない。 |
| K4 | reviewer handoffのroot契約が非対称 | 書込先を検査するrootと実際の書込先を解決するrootが異なる。 |
| K5 | 全dispatch一律の残留検査 | 無関係なworktree残留まで全dispatchの拒否条件にしている。 |
| K6 | receipt生成・回収の実装原因は未確認 | SubagentStop receiptが欠ける実装原因は未特定で、工程記録だけでは補えない。 |
| K7 | 配置契約の不一致 | ADRの旧配置・命名契約と、現在の配置・参照先が一致しない。 |
| K8 | review書式の正本が分散 | review原本、envelope、取り込み側で受け入れる書式が一意でない。 |
| K9 | 同一Runの進捗と起動時snapshotが不整合 | 同一dispatch中に承認済みの進捗が起動時source snapshot検査へ反映されない。 |
| K10 | 工程型と成果物型の不一致 | 設計専用工程にも実装テスト成果物の契約を要求している。 |
| K11 | ADR参照先と保存契約の不一致 | ADRの移設案が、envelopeや台帳から参照する保存契約と両立しない。 |
| K12 | 判断記録と工程承認記録の責務混同 | 設計判断のADRへ工程の着手・計画承認まで記録させている。 |
| K13 | 入口・役割分担 | 調査・相談・著作・評価のどの役割が工程を開始するかが曖昧である。 |
| K14 | 工程条件・承認順 | 工程の入口条件、独立評価、owner承認の順序が結び付いていない。 |
| K15 | owner専権の外部操作 | mergeやcloseなど本人だけが行う外部操作と工程合格が混同される。 |
| K16 | 担当工程・role未定義 | 成果物を作る工程と、それを実装するroleの対応が欠けている。 |
| K17 | 是正roleと次工程の不整合 | 原因成果物を直すroleと、修正後の再評価先が一致しない。 |
| K18 | 合格記録を版に結び評価者を分離 | 評価対象の版と独立評価者を記録しないため、古い合格を再利用できてしまう。 |
| K19 | finding ownerと是正権限 | 指摘の処置責任と成果物の是正権限が区別されていない。 |
| K20 | finding identityとcounter混同 | 指摘の同一性と修正回数を同じ値から推測してしまう。 |
| K21 | 一回denyの後の持続範囲が現行契約にない | 単発denyの後も機械的に停止し続ける範囲が定義されていない。 |
| K22 | 実行停止信号と再開位置 | 実行終了の観測と保存済み工程位置の復元が連結していない。 |
| K23 | handoff無し停止のlive保留 | handoffが無い実行をliveと判定し続ける条件が曖昧である。 |
| K24 | stopped state receiptとrecovery binding | 停止receiptと回復対象Run・工程・作業面の束縛が分離している。 |
| K25 | 外部再開のbinding欠落 | 外部からの再開要求を元のIssue・Run・工程へ結び付けられない。 |
| K26 | resume時のworktree identity欠落 | 再開時に元のworktree・branch・commitを検査する識別情報が不足している。 |
| K27 | session再入契約欠落 | 新しい会話sessionが既存Runの停止・外部影響を照合する契約がない。 |
| K28 | ALLOWを成功扱いするentry | 入口のALLOWを工程成果の成功として扱い、実行後の結果を確認しない。 |
| K29 | branch/worktree recovery境界 | branch所有権とworktreeの回収・再利用の責任境界が不明確である。 |
| K30 | handoff回収と物理削除の結合 | handoffの保全・回収をworktreeの物理削除と同じ操作に結び付けている。 |
| K31 | 機械規則の複製で文書との同期が崩れる | 同じgate規則を複数の正本へ複製し、文書と実装がずれる。 |
| K32 | 1回deny後の持続STOPの範囲が現行契約にない | 一度の拒否後に、どの入力をどこまで止めるかが決まっていない。 |
| K33 | role委譲契約 | roleがTaskやAgentを呼び出せる条件と書込範囲が結び付いていない。 |
| K34 | 移行中の代行条件 | 壊れた旧gateを代行する期間と正規経路へ切り替える条件が定まらない。 |
| K35 | 凍結資料の読み替え | 凍結資料の説明を実際の動作と混同し、実装修正が必要か誤認する。 |
| K36 | コメントと実行集合の不一致 | 説明コメントの集合条件と実行時に扱う状態集合が一致しない。 |
| K37 | cache provenance | 生成元と検証済み状態が確かなcacheを、生成元不明のcacheと区別できない。 |
| K38 | 修復対象と開始条件の循環 | 修復対象の古い成果物まで新しい修復Runの開始条件にしてしまう。 |
| K39 | CLI interface contract | 文書のコマンド例とCLIが受け付ける引数・入口契約が一致しない。 |
| K40 | 先行記録の欠落 | 後続工程が必要とする先行工程の合格記録を復元・検査できない。 |
| K41 | record binding schema | 工程入力の種類・成果物・計画・テスト設計の版束縛が一つの記録で定義されていない。 |
| K42 | terminal/state/collectの分割 | Run終端状態、所有台帳更新、handoff回収の完了条件が分離されていない。 |
| K43 | review coverage across split ranges | 分割レビューの各範囲と範囲をまたぐ論点の被覆を確かめられない。 |
| K44 | finding identity/counter混同 | finding IDと処置の回数を混同し、別の指摘を同一回数へ集約する。 |
| K45 | interruption/correction counter混同 | 外部中断を修正完了回数や上限到達として数えてしまう。 |
| K46 | cwd binding/finding identity | cwdと対象Runの束縛が弱く、形が変わったfindingを同一指摘と誤認する。 |
| K47 | durable reference check | 長期保存した成果物参照の存在と利用可能性を工程出口で確認できない。 |

#### 母集合の各行

| ID | as-isで起きること | 根本原因（K） | #895設計での扱い | 作る担当のまとまり／直さない理由と行き先 | 区分案 | 検証 | 関連Issueの仕事と#895との接点 | 出典 |
|---|---|---|---|---|---|---|---|---|
| N1 | 継続検査が作業単位の反復・是正後・通常STOP後の正当な工程を拒否する。 | K1 固定predecessor判定（RC1） | `issue_pipeline/transition/change-lifecycle.json` のsteps（9・10の単位反復）とexecution_rules（差戻し・再開）；`issue_pipeline/design/895-method-design.md` §5 | P1, P3 | — | V-11, V-12, V-13 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | `Issue #895本文写し（既知症状・判断入力）` §1、`issue_pipeline/as-is-pfd-gap.md` §6 G1-G5。個別日なし、2026-12-08起票時までに既知 |
| N2 | 文書の「状態を確認して再開」と同role gateの条件が食い違う。 | K2 STOP原因と再開経路の未結合（RC2, RC6） | JSON stop_causes / waits / execution_rules；`issue_pipeline/transition/change-lifecycle.md`「共通記録と版」 | P1, P2 | — | V-02, V-13, V-17 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | Issue本文写し §1、as-is-pfd-gap.md D-2。個別日なし、2026-12-08起票時までに既知 |
| N3 | change-plannerを進んだ同一branchへ再dispatchできず、ac-designerも初回束縛で拒否される。 | K3 初回だけのtarget binding（RC3） | JSON steps / execution_rulesの有効記録と再開位置；対象bindingは方式設計 §5 | P1, P2 | — | V-09, V-11, V-13 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | issue-895-body-now.md §1、as-is-pfd-gap.md R1/R4、RC3。個別日なし、2026-12-08起票時までに既知 |
| N4 | plan-reviewerのhandoff Writeが拒否され、最終応答で報告を渡す。 | K4 reviewer handoffのroot契約が非対称（RC9） | JSON step評価記録；受渡し実装は方式設計 §5、担当境界 §7.3 | P4 | — | V-01, V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | issue-895-body-now.md §1、as-is-pfd-gap.md R14/RC9。個別判明日は記載なし |
| N5 | 台帳外の実行中agent worktreeをunclaimed扱いし、他のdispatchも止める。 | K5 全dispatch一律の残留検査（RC8） | JSON execution_rulesの再開・終了照合；対象限定条件は方式設計 §7.1–7.2 | P2 | — | V-08, V-09, V-16 | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。 | issue-895-body-now.md §1、as-is-pfd-gap.md G12。個別判明日は記載なし |
| N6 | gh-create-issueのSubagentStop後にreceiptが無い場合がある。 | K6 receipt生成・回収の実装原因は未確認 | 外部操作の開始・結果・読戻しはJSON operations/results。hook receipt契約は工程定義外 | P2, P5 | — | V-03, V-18 | #833: SubagentStop receipt欠落とfallback提示のhook修正を受け持つ。#565はCodex委譲指示の別問題で隣接するだけ。P2はRun terminal/readbackとの接点。 | issue-895-body-now.md §1（確認日2026-12-08） |
| N7 | creation-stage-contractのADR配置契約と実際の場所・命名が異なる。 | K7 配置契約の不一致。発生原因は未確認 | architecture_v0.9.6.md:790のissue_pipeline/adr参照、方式設計 §6。旧契約の更新先は未確定 | P3, P6 | — | V-15, V-17 | #899は汎用harness文書の置場を扱う隣接Issue。#895のADR/envelope保存場所は方式設計§6で維持し、#694 item9（hook一覧）とは同一扱いしない。 | issue-895-body-now.md §1、as-is-pfd-gap.md D-6。個別判明日は記載なし |
| N8 | karte ingest-reviewが散文や複数行evidenceのreview報告を拒否する。 | K8 review書式の正本が分散（RC10） | JSON step 11のレビュー結果・finding処置；envelope実装は#793、方式設計 §6 | P4 | — | V-01, V-15 | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | issue-895-body-now.md §1、as-is-pfd-gap.md G17。個別判明日は記載なし |
| N9 | 同一dispatch内の2回目以降のCodex起動がsource snapshot検査に拒否される。 | K9 同一Runの進捗と起動時snapshotが不整合（RC11） | 方式設計 §§5, 7.1–7.2。source差分拒否は維持、許可差分拡張はowner判断 | P2 | — | V-10, V-15 | #662が同一dispatchの進捗bindingを扱う。#694 item5/10のPython起動trustは#893へ移管済み。source snapshot拒否は緩めない。 | issue-895-body-now.md §1（2026-12-07追加） |
| B-1 | 設計だけのIssueにも実装テスト証拠と実装者入力契約を要求する。 | K10 工程型と成果物型の不一致 | JSON steps 9–10の検証義務・work unit；具体入力契約は未確定 | P3, P4 | — | V-11, V-15 | 関連Issue未特定（新子Issue案） | README「固定した母集合」（CP §2注、個別日なし） |
| B-2 | repo外ADR移設案だとADR/envelopeの台帳参照契約を守れない。 | K11 ADR参照先と保存契約の不一致 | 方式設計 §6（ADRとissue_envelopeを継続、境界調整）；architecture_v0.9.6.md:790；CP §1.2/§10 | P3 | — | V-03, V-15 | #896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | README「固定した母集合」（CP §2注、個別日なし） |
| B-3 | ADRに計画・工程の承認を記録させていた。 | K12 判断記録と工程承認記録の責務混同 | 方式設計 §6（ADRは設計判断に限定）；architecture_v0.9.6.md §4.5.1 | P3, P5 | — | V-15 | WU-Rで同一設計PRの是正済み | README「固定した母集合」（2026-12-12指摘、WU-R適用済み） |
| F0 | 必要な読み取り調査をしてから依頼条件をまとめる | K13 入口・役割分担 | JSON step 1 | P3 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| Fa | 任意の段で助言者に相談する | K13 入口・役割分担 | 方式設計 §5のrole/call契約。相談bindingは実装側 | 対象外：adviser呼出しは工程遷移の範囲外。相談要否はowner/著作AIが判断（既存Issueなし） | 対象外案 | V-16 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F1 | 目的・範囲・受入条件を定める | K14 工程条件・承認順 | JSON steps 1–2、s01/s02 facts | P1, P3 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F1b | base_pr付きのstacked初回著作を始める | K3 初回base binding | JSON steps 1–2；target bindingは方式設計 §§5, 7.2 | 今回は作らない：最初の版ではPRを積まない（2027-01-02決定、J22）。新しい仕組みが動いてから検討 → #885 | 対象外案 | V-16 | #885: 統合前のPRの上に積む初回入口。#895との接点: 最初の版では積まないので、入口は作らない（J22）。 | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F2 | 工程1の著作物を単独レビューする | K14 独立評価出口事実 | JSON step 1のreview出口 | P4 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F3 | 工程1の合格直後に工程7の計画へ進む | K14 有効な先行合格・版 | JSON steps 1–3 | P1, P3 | 禁止案 | V-14 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F4 | 工程7の計画を独立レビューする | K14 工程別評価 | JSON step 3のreview出口 | P4 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F5 | 承認済み計画から作業単位のテスト作成へ進む | K14 作業単位と承認binding | JSON steps 7–9、step 8承認 | P3 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F6 | 工程9のテスト手段を独立レビューする | K14 工程別評価 | JSON step 9のreview出口 | P4 | 通す案 | V-11 | #663: ST/IT test caseをコード化するroleと工程を定める。#895との接点: P3のstep 9 test-means作成とstep 10 implementation role境界を実装する。 | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F7 | 同じ作業単位で実装を始める | K14 同一単位の先行合格 | JSON steps 9–10と同じwork_unitの版 | P3 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F8 | 実装後にPR全体をレビューする | K14 候補版とfinding処置 | JSON step 11 | P4 | 通す案 | V-11 | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F9 | レビュー合格を報告してオーナーがmergeし、同時にIssueを閉じる | K15 owner専権の外部操作 | JSON steps 11–13、operations/results；mergeはowner（方式設計 §7） | P5 | 禁止案 | V-14 | — | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F10 | 先行作業単位の実装後、次の単位のテストへ進む | K1 固定3遷移で反復を表せない | JSON steps 9–10を各unitで反復 | P1, P3 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#873: ChangePlanへwork unit分割案と子Issue実在検査を加える。#895との接点: P3のwork unit分割案・子Issue実在検査を接続する。 | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F10' | 作業単位ごとに別PRをmergeして進める | K3 branch/latest-owner binding | JSON step 7の単位計画とsteps 9–10；物理branch方式は未設計 | P2, P3 | 禁止案 | V-14 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#858: worktree所有台帳とgitgateの縮小をまとめるtracking。#895との接点: native tracking順とAC変更記録を保つ。P6の移行追跡owner。 | as-is-pfd-gap.md §3.1（個別判明日なし） |
| F11 | ST/IT-TCをテストコードとして用意する | K16 担当工程・role未定義 | JSON steps 4, 9のroles欄。担当方式は#663 | P3 | 通す案 | V-11 | #663: ST/IT test caseをコード化するroleと工程を定める。#895との接点: P3のstep 9 test-means作成とstep 10 implementation role境界を実装する。 | as-is-pfd-gap.md §3.1（個別判明日なし） |
| R1 | 不合格の工程1成果物を同じ位置で直し直す | K3 初回だけのtarget binding | JSON step 1の差戻し先・再評価条件 | P1, P2 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R2 | 工程1の成果物をfixerで直して再評価する | K17 是正roleと次工程の不整合 | JSON steps 1–3のfinding原因・戻り先 | P1, P3, P4 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R3 | 改訂後の工程1または7を次roundでレビューする | K18 合格記録を版に結び評価者を分離 | JSON steps、author_ids/evaluator_ids、版失効規則 | P1, P4 | 通す案 | V-11 | — | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R4 | 計画の指摘を受けて工程7を直し直す | K1 固定role遷移 | JSON steps 7–8と原因別差戻し | P1, P3 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R5 | 工程7の計画から工程1の条件へ差し戻す | K3 初回だけのtarget binding | JSON steps 1, 2, 7, 8（変更に応じ承認失効） | P1, P2 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R5' | 工程1を直した後に工程7をもう一度実行する | K1 前工程role固定 | JSON steps 1–2, 7–8と版失効規則 | P1, P3 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R6 | テスト設計の指摘を受けて工程9を直し直す | K1 固定role遷移 | JSON step 9の同単位再評価 | P1, P3 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R7 | 工程9の是正後、工程10を実装する | K17 fixer契約と後続遷移の不整合 | JSON steps 9–11、cause/work_unit binding | P1, P3, P4 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R8 | 工程11のレビュー指摘を受けて実装を修正する | K19 finding ownerと是正権限 | JSON steps 10–11のfinding処置、karte境界は方式設計 §7 | P4 | 通す案 | V-11 | #310: karteを使う是正ループで、実害基準・停止・再評価を結び付ける。#895との接点: P1/P4のfinding処置・再レビューに接する。karte側の実装ownerは#310。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R9 | 実装修正後に工程11のレビューをやり直す | K9 source snapshot binding | JSON step 11の候補版一致・再評価；承認済差分条件はmethod §5 | P4 | 通す案 | V-01, V-12 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R10 | 実装中に計画外を見つけ、工程7へ差し戻す | K1 固定role遷移 | JSON step 10からstep 7、step 8承認 | P1, P3 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R11 | 実装中にテスト不足を見つけ、工程9へ差し戻す | K1 固定role遷移 | JSON step 10/11からstep 9 | P1, P3 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R12 | 実装修正と全体レビューを繰り返す | K20 finding identityとcounter混同 | JSON execution_rules/limitsとstep 11のfinding ID | P1, P4 | 通す案 | V-11 | #310: karteを使う是正ループで、実害基準・停止・再評価を結び付ける。#895との接点: P1/P4のfinding処置・再レビューに接する。karte側の実装ownerは#310。；#793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R13 | 不完全または形式不正のレビュー報告を直して再確認する | K8 review format正本の分散 | JSON step 11結果；envelope/parserは別実装 | P4 | 通す案 | V-11 | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。；#792: karte取り込み方針とenvelope語彙の重複を解く。#895との接点: envelope語彙の集約は#793へ。残りの取り込み方針だけP4後に照合。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R14 | 専用handoff書込みが失敗し、応答文から主文脈が取り込む | K4 handoff root基準不一致 | JSON review record；handoff adapterは方式設計 §§5, 7.3 | P4 | 対象外案 | V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。；#803: pr-reviewerの権限、作業面、Write制限を強制する。#895との接点: P4/P5のreview original acceptance, posting actor/time and isolated surface handoffを受け、権限強制は#803。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| R15 | 停滞または未決方針をオーナーへ知らせて判断を待つ | K21 一回denyの後の持続範囲が現行契約にない | JSON stop_causes/execution_rules；持続の範囲は J27 | P1 | 通す案 | V-12, V-17 | #513: karte是正ループの停止条件を機械で守る。#895との接点: P1の停止・待ち状態へ接する。一回deny後の広い恒久denyは決定されていない。 | as-is-pfd-gap.md §3.2（個別判明日なし） |
| S1 | Codex実行者の上限後、Claudeの同じroleで再dispatchする | K22 実行停止信号と再開位置 | JSON stop_causes/waits/execution_rules/limits | P1 | 通す案 | V-02, V-13 | #829 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S2 | fixerの利用上限後に再dispatchする | K22 実行停止信号と再開位置 | JSON stop_causes/waits/execution_rules/limits | P1 | 通す案 | V-02, V-13 | #829 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S3 | 実行がまだ終わったと確認できない状態で同roleを再dispatchする | K23 handoff無し停止のlive保留 | JSON waits[name=run_termination_reconciliation]；回収の手段は #875 が選ぶ（J02） | P1, P2 | 禁止案 | V-14 | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。；#714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S4 | 終了済みの上限停止を照合して同じ工程から再開する | K24 stopped state receiptとrecovery binding | JSON waits[name=run_termination_reconciliation]、execution_rules | P1, P2 | 通す案 | V-11 | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S5 | push後に止まった著作roleが既存branchを再利用する | K3 初回だけのtarget binding | JSON record_envelope.execution_control_record.fields.current_step/state、record_envelope.version_binding、execution_rules | P1, P2 | 対象外案 | V-16 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#885: 統合前のPRの上に積む初回入口。#895との接点: 最初の版では積まないので、入口は作らない（J22）。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S6 | 権限拒否後にオーナーが操作し、担当を再開する | K2 STOP種別と再開手段が未結合 | JSON stop_causes/requests/execution_rules | P1, P2 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S7 | 矛盾や情報不足をオーナー判断後に同じ位置で続ける | K2 上限以外STOP後の継続不可 | JSON waits/execution_rulesと版失効 | P1, P2 | 通す案 | V-11 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S8 | worktreeが生きている間のSendMessageで担当を再開する | K25 外部再開のbinding欠落 | JSON event_schema/execution_rules.on；Run/worktree bindingは方式設計 §5 | P1, P2 | 対象外案 | V-16 | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S9 | worktree削除・release後にSendMessageでmain checkoutを動かす | K26 resume時のworktree identity欠落 | JSON waits[name=run_termination_reconciliation]；method §5のworkspace/branch/commit照合 | P2 | 対象外案 | V-09, V-16 | #868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。；#875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S10 | 起動中の実行の終了をきっかけに工程を再開する | K25 自動再開がPreToolUseを通らない | JSON execution_rules.on；method §5 terminal signal照合 | P1, P2 | 通す案 | V-11 | #868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S11 | 主文脈のsession断後に再起動して工程を再開する | K27 session再入契約欠落 | JSON record_envelope.execution_control_record.fields.current_step/state/reason/counts、event_schemaのconversation_started event、waits[name=run_termination_reconciliation]；実行の状態の持ち主は J11 | P1, P2 | 通す案 | V-11 | #409: AgentRun ledgerとclose gateで実行 lifecycle を管理する。#895との接点: P1/P2のRun記録とclose gateとの正本境界を決める入力。；#896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S12 | unclaimed worktreeがある状態でdispatchする | K5 一律UNCLAIMED gate | method §7.1 target-specific residue guard | P2 | 対象外案 | V-16 | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。；#694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S13 | adopt-branch失敗後に同じbranchで続ける | K28 ALLOWを成功扱いするentry | JSON results/operations/execution_rules；失敗entryの扱いは J06・J29 | P1, P2 | 対象外案 | V-09, V-16 | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。；#896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S14 | integrate-base-abort後にtarを取り出しfixerを再起動する | K29 branch/worktree recovery境界 | JSON step 10とoperations/results；worktree adapter | P2, P3 | 対象外案 | V-09, V-16 | #840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。；#875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S15 | 無変更停止時のworktree削除でhandoffも失う | K30 handoff回収と物理削除の結合 | durable receiptとcollection protocol；機構は#875 | P2 | 対象外案 | V-03, V-16 | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S16 | 同じdispatch内で複数回Codexを起動し、途中のsource変更で拒否される | K9 snapshotを同一Run内進捗へ再適用 | method §§5, 7.1–7.2；source差分拒否を変えるならowner判断 | P2 | 対象外案 | V-10, V-15 | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。；#662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S17 | stale／stopped／collected worktree残留中にdispatchする | K5 全dispatchfail-closeと回復不足 | JSON waits[name=run_termination_reconciliation]；guard条件はmethod §7.1 | P2 | 対象外案 | V-09, V-16 | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。；#840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。；#896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S18 | handoff前に上限停止した書込roleを同じbranchで再dispatchする | K23, K3, K30 | JSON terminal/recovery state；mechanicsは#875/#840 | P1, P2 | 対象外案 | V-02, V-09, V-16 | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| S19 | read-only roleの上限後、同じ工程を別実行者で再評価する | K22 role別再開とread-only制約 | JSON stop/wait/limit rules；profile boundaryはmethod §7.2 | P1 | 通す案 | V-02, V-13 | #897: 固定SHAでworktree統合後の独立実機検証をする。#895との接点: P2/P6実装後の固定SHA live validationだけ。V08-V10/V16が接する。；#898: #895設計と実装単位を追うtracking。#895との接点: P1-P6の実装完了tracking parent。新子Issueは必要時の案に留める。 | as-is-pfd-gap.md §3.3（個別判明日なし） |
| RC1 | 継続を固定3 predecessorだけで判定する。 | K1 | JSON steps / execution_rulesで遷移・work unit反復を定義 | P1, P3 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC2 | 同role継続を利用上限STOP receiptだけに限定する。 | K2 | JSON stop_causes / waits / limits | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC3 | ac-designerを常に初回としてbase OIDへ束縛する。 | K3 | JSONの位置・版・再開規則。target bindingはmethod §5 | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#885: 統合前のPRの上に積む初回入口。#895との接点: 最初の版では積まないので、入口は作らない（J22）。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC4 | 是正担当契約が不明でfixer後の継続が切れる。 | K17 | JSON cause/return rules；role contractは実装境界 | P1, P3 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC5 | ALLOW時に無条件起票し未開始/adopt失敗をlatest ownerにする。 | K28 | JSON operations/resultsとrun-state store | P1, P2 | — | — | #896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC6 | SendMessage/background再開がdispatch bindingを通らない。 | K25 | JSON events/execution_rules/resume identity | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC7 | handoff無し停止をliveとしてcollectを拒む。 | K23 | JSON termination reconciliationとcollection adapter | P1, P2 | — | — | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC8 | 残留/UNCLAIMED/ledger errorで全dispatchを拒否する。 | K5 | method §7.1 (#354/#559) とJSONの開始判定 | P2 | — | — | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC9 | handoff検査rootとphase入力rootが異なる。 | K4 | method §5 reviewer adapter、evaluation record | P4 | — | V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC10 | review format正本がprompt/binding/parserに分散する。 | K8 | JSON step 11 resultsとreview envelope contract | P4 | — | — | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC11 | Codex起動ごとにsnapshot時点の許可差分だけを受け入れる。 | K9 | method §§5, 7.1–7.2；差分拡張はowner判断 | P2 | — | V-10, V-15 | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC12 | handoff回収とworktree削除が同期で結合する。 | K30 | method §6 gitgate/worktree境界とstep records | P2 | — | — | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC13 | session断後の現在位置復元がない。 | K27 | JSON record_envelope.execution_control_record.fields.current_step/state、event_schemaのconversation_started event；実行の状態の持ち主は J11 | P1, P2 | — | — | #409: AgentRun ledgerとclose gateで実行 lifecycle を管理する。#895との接点: P1/P2のRun記録とclose gateとの正本境界を決める入力。 | as-is-pfd-gap.md §6（個別判明日なし） |
| RC14 | 機械規則の複製で文書との同期が崩れる。 | K31 | 方式設計 §4 single JSON SSoT、§6/§7の境界 | P1, P6 | — | — | #714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。；#562: skill/agent契約から経緯とhook説明を移し、是正skillを整える。#895との接点: contract説明の移設。P6で参照先の整合だけ確認し、移設は#562。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G1 | 次work unitの2a/2b反復が拒否される。 | K1 | JSON steps 7–10を計画順に各単位で反復 | P1, P3 | — | — | #873: ChangePlanへwork unit分割案と子Issue実在検査を加える。#895との接点: P3のwork unit分割案・子Issue実在検査を接続する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G2 | 1a是正の同branch再dispatchが拒否される。 | K3, K1 | JSON step 1の差戻し・再評価とtarget binding | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G3 | 1a/2a fixer是正は通っても後続authorが拒否される。 | K17, K1 | JSON steps 3/9/10/11の原因別戻り先 | P1, P3, P4 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G4 | 1b/2aの同role再dispatchが拒否される。 | K1, K2 | JSON steps 7–9の同工程再評価 | P1, P3 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G5 | 差戻しやfailed-entry後の正当な再dispatchが拒否される。 | K1, K3 | JSON return targetsとapproval invalidation | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G6 | handoff前停止でentry/worktreeが回収できず後続が詰まる。 | K23, K2, K28, K3 | JSON run termination reconciliation；ledger/collection adapter | P1, P2 | — | — | #714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。；#875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G7 | ac-designer再入口の文書とコードが食い違う。 | K3, K31 | JSON step 1とresume rules；target adapter | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G8 | STOP後の再開が未定義または拒否される。 | K2, K25, K31 | JSON stop/wait/restart rules | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G9 | SendMessage/background再開にbindingがない。 | K25 | JSON event_schema / execution_rules.on；Run identity adapter | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G10 | 自動worktree削除後の再開がmain checkoutへ書ける。 | K26, K30 | method §5 workspace/branch/commit identity; JSON termination reconciliation | P2 | — | — | #868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。；#875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G11 | session断後の再入経路が未定義。 | K27 | JSON conversation_started/reconciliation；実行の状態の持ち主は J11 | P1, P2 | — | — | #409: AgentRun ledgerとclose gateで実行 lifecycle を管理する。#895との接点: P1/P2のRun記録とclose gateとの正本境界を決める入力。；#897: 固定SHAでworktree統合後の独立実機検証をする。#895との接点: P2/P6実装後の固定SHA live validationだけ。V08-V10/V16が接する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G12 | 台帳外live worktreeを含め全dispatchを拒否する。 | K5 | method §7.1 target-specific residue constraints | P2 | — | — | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G13 | adopt失敗者がlatest ownerになり再開を拒否する。 | K28, K1 | JSON operations/results/failed-run handling | P1, P2 | — | — | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G14 | handoff回収がworktree削除に依存する。 | K30 | durable receiptとcollection protocolの分離 | P2 | — | — | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G15 | 同一dispatch内の2回目以降Codex起動が拒否される。 | K9 | method §§5, 7.1–7.2; source deny remains | P2 | — | V-10, V-15 | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G16 | plan-reviewer handoffが拒否され主文脈取り込みで迂回する。 | K4, K31 | JSON evaluation recordとhandoff adapter | P4 | — | V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G17 | review report書式を直さないと取り込めない。 | K8 | JSON step 11 results；envelope/parser contract | P4 | — | — | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G18 | 1回denyの後も持続STOPするか未決。 | K32 | JSON stop rules；範囲は J27 | P1 | — | V-13 | #513: karte是正ループの停止条件を機械で守る。#895との接点: P1の停止・待ち状態へ接する。一回deny後の広い恒久denyは決定されていない。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G19 | stacked初回ac-designer入口が拒否される見込み。 | K3 | JSON steps 1–2；target/base binding adapter | 今回は作らない：最初の版ではPRを積まない（2027-01-02決定、J22）。新しい仕組みが動いてから検討 → #885 | — | — | #885: 統合前のPRの上に積む初回入口。#895との接点: 最初の版では積まないので、入口は作らない（J22）。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G20 | ST/IT-TCの担当工程が契約から一意に読めない。 | K16 | JSON steps 4/9 roles；role choice by #663 | P3 | — | — | #663: ST/IT test caseをコード化するroleと工程を定める。#895との接点: P3のstep 9 test-means作成とstep 10 implementation role境界を実装する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G21 | 文書間・文書とコードの契約が食い違う。 | K31 | JSON single normative source; method §§4, 6, 7 | P1, P6 | — | — | #714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。；#562: skill/agent契約から経緯とhook説明を移し、是正skillを整える。#895との接点: contract説明の移設。P6で参照先の整合だけ確認し、移設は#562。；#694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §6（個別判明日なし） |
| G22 | stale/stopped残留で全dispatchが止まり回復が手作業。 | K5, K23 | JSON reconciliationとmethod §7.1 targeted guard | P2 | — | — | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。；#840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。 | as-is-pfd-gap.md §6（個別判明日なし） |
| D-1 | レビュー是正文書は広く読めるがfixer契約はPR後専用で後続gateも拒む。 | K17 | JSON stepsの原因別戻り；role contractは実装側 | P3, P4 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-2 | 文書の再開が再dispatchかSendMessageか不明で、同role gateは上限だけ許す。 | K2 | JSON stop_causes/waits/execution_rules | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-3 | 同じ構成で再dispatchする文書と初回binding・running留置が食い違う。 | K3, K23 | JSON recovery rulesとworktree adapter | P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-4 | 入れ子Task委譲の文書とgateのrole拒否が食い違う。 | K33 role委譲契約 | method §7.2 least privilege；実際のrole許可は#714側 | P6 | — | V-15, V-16 | #714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-5 | reviewer Write rootはmain checkout、phase input rootはlinked cwd。 | K4 | method §5 reviewer adapterとevaluation record | P4 | — | V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-6 | ADR旧path・filename契約と実際の配置が違う。 | K7 | architecture_v0.9.6.md:790、method §6。旧契約の改訂先未確定 | P3, P6 | — | — | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-7 | 主文脈代行禁止と壊れたgateのgeneric-purpose迂回決定が併存する。 | K34 移行中の代行条件 | method §7.1；cutover条件はarchitectureに未規定 | P6 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#607: agy-delegate継続経路を復旧する。#895との接点: 壊れたgateの移行中代行を使う発見元。#895の工程gate実装は別。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-9 | read-only Write禁止とreviewer専用handoff例外が併存する。 | K33 role別Write境界 | method §7.2、JSON review receipt；細かな許可表はowner Issue | P4 | — | V-15, V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。；#803: pr-reviewerの権限、作業面、Write制限を強制する。#895との接点: P4/P5のreview original acceptance, posting actor/time and isolated surface handoffを受け、権限強制は#803。 | as-is-pfd-gap.md §4.1（個別判明日なし） |
| D-Candidate-1 | S18のadopt失敗error codeを凍結図が誤記する。 | K35 凍結資料の読み替え | PFD §10.3の読み替え記録を適用。to-be実装修正ではない | 直さない：凍結PFDの読み替えで説明済み。実装修正なし → #875/#840の境界確認 | — | — | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。；#840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。 | as-is-pfd-gap.md §10.3、README §固定母集合 |
| D-Candidate-2 | UNCLAIMED説明はrelease_pendingを落とすが実装のclaimed集合には含む。 | K36 コメントと実行集合の不一致 | PFD §10.5の読み替え記録を適用。to-be実装修正ではない | 直さない：凍結PFDの読み替えで説明済み。実装修正なし → #559/#840の境界確認 | — | — | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。；#840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。 | as-is-pfd-gap.md §10.5、README §固定母集合 |
| L-1 | ac-designerの非初回入口が未定義。 | K3 | JSON step 1/2とreturn/restart rules；target bindingはmethod §5 | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | as-is-pfd-gap.md §4.2（個別判明日なし） |
| L-2 | SendMessage/background再開とbinding条件が未定義。 | K25 | JSON event_schema、execution_rules[].on、record_envelope.execution_control_record.fields.current_step/state | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。；#868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。 | as-is-pfd-gap.md §4.2（個別判明日なし） |
| L-3 | plan-reviewer handoffの書き先基準が未定義。 | K4 | JSON review record；method §5 handoff adapter。per-role contractは要る | P4 | — | V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | as-is-pfd-gap.md §4.2（個別判明日なし） |
| CMT-01 | wrapperが自分で生成した検証済みcacheを未信頼扱いして拒否する。 | K37 cache provenance | method §5のprogram requirements。lifecycle JSONにpyc規則なし | P2 | — | V-15 | P2のwrapper/import trust contract。#893のPython起動境界と照合し、同じ原因ならそこへ接続。別原因なら#898配下の子Issueを案として提示。 | review-cases.md / method design §9.2（2026-12-19） |
| CMT-02 | stop済artifactを直すRun自体が起動前検査で拒否される。 | K38 修復対象と開始条件の循環 | JSON step 9開始条件はstep 8承認と次unit、自己の旧artifact合格は不要 | P1 | — | — | 工程定義側 | review-cases.md / method design §9.2（2026-12-20） |
| CMT-03a | issue-fixer契約commandの記載とCLI引数が合わない。 | K39 CLI interface contract | method §5 program requirements；遷移条件ではない | P2 | — | V-15 | CLI引数契約はP2のrunner/adapter接点。#898 trackingへ記録し、既存Issueで同じCLIが確認できない場合の子Issueは案。 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-03b | 直前role receiptが欠けると2bの起動が止まる。 | K40 先行記録の欠落 | JSON step 10は同unit step 9 passを要求し、欠落はpassにしない | P1, P2 | — | — | 工程定義側 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-03c | 実装入力のtype/artifact/plan/test design版が結び付かない。 | K41 record binding schema | JSON step 10の入力・出力版；欄の細部は J20・J21 の条件で実装が決める | P3 | — | V-15 | #409/#896のRun recordの分担（J11）と、P3 step 10の入力版bindingを接続する。新しいrecord正本は作らない。 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-03d | 終端receipt・ledger更新・collectが不整合になる。 | K42 terminal/state/collectの分割 | JSON waits[name=run_termination_reconciliation]；回収は #875（J02）、台帳は #896（J10・J11） | P1, P2 | — | V-02, V-03, V-18 | #875がterminal/handoff recovery、#896がworktree identity ledgerを受け持つ。重複しないreceipt/collect境界をP2で実装する。 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-03e | 大PRの全文審査を一度に行えない。 | K43 review coverage across split ranges | JSON step 11、全範囲と範囲横断点を覆う条件 | P4 | — | V-01, V-15 | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-04 | 計画どおり後で直すfindingを修正stall回数に含める。 | K44 finding identity/counter混同 | JSON execution_rules/limitsとstep 11 finding ID | P1, P4 | — | — | #310: karteを使う是正ループで、実害基準・停止・再評価を結び付ける。#895との接点: P1/P4のfinding処置・再レビューに接する。karte側の実装ownerは#310。 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-05 | 外部中断だけのAttemptを修正完了・上限到達に数える。 | K45 interruption/correction counter混同 | JSON stop_causes/execution_rules/limits | P1 | — | — | 工程定義側 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-06 | cwd契約が衝突し、形の変わるfindingを同一stallと誤認する。 | K46 cwd binding/finding identity | method §5 cwd identity、JSON step 11 finding ID/counter；pathの規則は J17 | P1 | — | V-01, V-15 | #310のfinding identity/counterと#810のreviewer cwd/handoff guardに接する。P1/P4で同じRun・finding・作業面を結ぶ。 | review-cases.md / method design §9.2（2026-12-22） |
| CMT-07 | 保存済affected_assetsの参照先が消えると必須検査が止まる。 | K47 durable reference check | JSON step 13 pending/result handling；参照先の長期保全は定義外 | P5 | — | V-03, V-18 | P5のstep 13 result/readbackに接する。#703のtrace link要件と照合し、長期参照保全の未担当が残る場合の子Issueは#898配下の案。 | review-cases.md / method design §9.2（2026-12-23） |
| ISSUE-#875 | 回収・削除の分離、完了証跡、失敗時に後工程を止める条件を決める。 | 工程記録とworktree回収の境界 | JSON工程record/result、方式設計 §6 gitgate連携 | P1, P2 | — | — | #875: handoff回収と工程完了証跡を物理削除から分ける。#895との接点: P1 stage record/terminal conditionとP2 handoff collect/releaseを実装する。 | 本文写し §2-1、HANDOFFの2026-12-31以降の決定 |
| ISSUE-#662 | 継続、作業単位反復、是正、差戻し、再開、失敗entryを決める。 | 固定role遷移とresume規則 | JSON steps / execution_rules。50遷移の最終区分は未決 | P1, P2 | — | — | #662: 同一branchの工程継続・反復・差戻し・再開を通す。#895との接点: P1/P2/P3のlifecycle、repeat、return、resumeの中心実装owner。 | 本文写し §2-1、review-cases.md「採否待ち」 |
| ISSUE-#559 | 古いworktreeへのreviewer dispatchを防ぎ、残留検査を対象限定する。 | 一律残留gate | 方式設計 §7.1の#354/#559制約 | P2 | — | — | #559: 残留worktreeの検査と解消を対象限定で行う。#895との接点: P2の残留・生存・古い作業面回避の実装owner。 | 本文写し §2-1、README「関連Issueの決定」 |
| ISSUE-#896 | 台帳に必要な最小記録と#409との分担を決める。 | 状態の正本と持ち主が現行契約にない | JSON record_envelope.execution_control_record.fields / version_binding；分担は J10・J11 | P1, P2 | — | — | #896: worktree ledgerをdispatch-agent_idの最小記録にする。#895との接点: P2 worktree identity mappingを実装し、AgentRun/close gateは#409と境界を決める。 | 本文写し §2-1、方式設計 §§4, 6 |
| ISSUE-#868 | 再開Runのworktreeを保持/再作成し、誤った場所を拒否する。 | resume時の作業場所binding | JSON run termination reconciliation；方式設計 §5の場所/branch/commit照合 | P2 | — | — | #868: worktree自動削除後のRun再開でmain checkoutを使わせない。#895との接点: P2のresume worktree/branch/commit照合を受ける。 | 本文写し §2-1、2026-12-31以降の決定を優先 |
| ISSUE-#897 | 新設計と#898通し確認に追従する実機検証を担う。 | 実装不具合修正ではなく検証責務 | V-08, V-09, V-10, V-16；owner決定済み実機項目 | 適合確認のみ：固定SHAのlive検証を#897が実施し、コード作成はしない → #897 | — | V-08, V-09, V-10, V-16 | #897: 固定SHAでworktree統合後の独立実機検証をする。#895との接点: P2/P6実装後の固定SHA live validationだけ。V08-V10/V16が接する。 | 本文写し §2-1、owner-decisions-20261228.md |
| ISSUE-#409 | AgentRunの適用範囲・所有主体・session断後の再開を決める。 | 実行台帳とclose gateの責務境界 | JSON record_envelope.execution_control_record.fields / version_binding；分担は J11・J15・J16 | P1, P2 | — | — | #409: AgentRun ledgerとclose gateで実行 lifecycle を管理する。#895との接点: P1/P2のRun記録とclose gateとの正本境界を決める入力。 | 本文写し §2-1、README owner-judgment input |
| ISSUE-#810 | reviewer handoff/retry、karte binding、Write検査の排他を決める。 | reviewer受渡し・binding契約 | JSON review records；方式設計 §§5, 7.3 | P4 | — | V-01, V-16 | #810: plan-reviewer handoff/retryとWrite pathを正しく束縛する。#895との接点: P4のreviewer handoff path, retry, karte binding, Write exclusionを実装する。 | 本文写し §2-1、README owner-judgment input |
| ISSUE-#793 | review envelopeと報告書式の正本・方式を決める。 | format正本の分散 | JSON step 11結果；envelope/parser境界は実装設計 | P4 | — | — | #793: review envelopeと報告書式の正本・文法を一つにする。#895との接点: P4のstep 11 review record/envelope schemaを受ける。 | 本文写し §2-1、README owner-judgment input |
| ISSUE-#885 | stacked初回ac-designerの入口を決める。 | 初回target/base binding | JSON steps 1–2；実際のbranch bindingは実装設計 | 今回は作らない：最初の版ではPRを積まない（2027-01-02決定、J22）。新しい仕組みが動いてから検討 → #885 | — | — | #885: 統合前のPRの上に積む初回入口。#895との接点: 最初の版では積まないので、入口は作らない（J22）。 | 本文写し §2-1、as-is G19 |
| ISSUE-#663 | ST/IT-TCを担当する工程とroleを決める。 | テスト実装の担当工程が未定義 | JSON steps 4/9のroles欄 | P3 | — | — | #663: ST/IT test caseをコード化するroleと工程を定める。#895との接点: P3のstep 9 test-means作成とstep 10 implementation role境界を実装する。 | 本文写し §2-1、as-is G20 |
| ISSUE-#714 | SubagentStop保留、停止gate条件、書き換える設計面を照合する。 | role契約とgate実体の不一致 | JSON terminal/recovery rules、方式設計 §§5–7 | P2, P6 | — | — | #714: SubagentStop保留と工程gateの結線を明確にする。#895との接点: P2/P6のhook保留とRun終端照合。具体adapterは同Issueの実装。 | 本文写し §2-1、as-is D-4/G21 |
| ISSUE-#752 | Stack Iの同等比較基準を実装後の構造に合わせる。 | 比較基準が旧構造を参照 | 設計PR merge前後の改訂条件。文書置場は再決定しない | 適合確認のみ：P1/P2/P6適用後の比較条件を#752が確認 → #752 | — | — | #752: Stack I比較条件を実装後構造に合わせる。#895との接点: Stack I比較fixtureをP2/P6後の構造に合わせる。#752が検証担当。 | 本文写し §2-2 |
| ISSUE-#753 | Stack Iの比較条件を#752/#875後の構造へ合わせる。 | 比較基準が旧構造を参照 | #752・#875後の比較条件。内容詳細は未確認 | 適合確認のみ：#752/#875後の比較条件を#753が確認 → #753 | — | — | #753: Stack I比較条件の依存を#752/#875後へ合わせる。#895との接点: #752/#875後の依存比較を確認。独立のP実装は持たない。 | 本文写し §2-2 |
| ISSUE-#792 | 取り込み方針の型への集約を実装後に行う。 | 旧構造を基準にする集約 | #793のreview envelopeと実装後構造 | P4, P6 | — | — | #792: karte取り込み方針とenvelope語彙の重複を解く。#895との接点: envelope語彙の集約は#793へ。残りの取り込み方針だけP4後に照合。 | 本文写し §2-2 |
| ISSUE-#713 | 工程承認タグ・PR記録・merge後整理のACを新設計へ合わせる。 | 工程ごとの承認記録が分散 | JSON steps 2/8/12/16、operations | P3, P5 | — | — | #713: 工程承認・PR SHA・merge後整理を記録する。#895との接点: P5の承認・merge・close recordへ接続し、Issue本文のAC改訂は別作業。 | 本文写し §2-2、2026-12-10決定 |
| ISSUE-#513 | 一回deny後の持続STOPを範囲に入れるか決める。 | fail-openと持続STOPの境界が現行契約にない | JSON stop rules。範囲は J27 | P1 | — | V-13, V-14 | #513: karte是正ループの停止条件を機械で守る。#895との接点: P1の停止・待ち状態へ接する。一回deny後の広い恒久denyは決定されていない。 | 本文写し §2-2、as-is G18 |
| ISSUE-#694 | 起動方式・role許可表・工程gate異常時方針を分けて扱う。 | 工程責務と起動/権限責務の混在 | 方式設計 §7.3。起動方式は#893、工程異常方針は#895候補 | P2, P6 | — | V-10, V-15, V-17 | #694: Codex hook信頼起点、設定、文書、実行環境の残件を扱う。#895との接点: 項目ごとに#662/#893へ移管し、残りは#694が保持。本文の分割表を守る。 | 本文写し §2-3、README「#694の分担移管」 |
| ISSUE-#893 | hook/CLIのPython起動の信頼境界を所有する。 | 安全な起動と工程判断の境界 | 方式設計 §7.3。#895は起動方式を選ばず工程gate方針を渡す | P2, P6 | — | V-10, V-15 | #893: hook/CLI Python起動の信頼境界を一つに閉じる。#895との接点: P2/P6のtrusted launcher, Python import root, -P/version guardを実装する。 | 本文写し §2-3、README「関連Issueの決定」 |
| ISSUE-#803 | reviewer作業面分離、Write hook依存、PRコメント経路を新設計へ合わせる。 | 工程責務と外部投稿権限の境界 | 方式設計 §7.3、JSON review/operation；投稿方式は J46 | P4, P5 | — | V-03, V-16 | #803: pr-reviewerの権限、作業面、Write制限を強制する。#895との接点: P4/P5のreview original acceptance, posting actor/time and isolated surface handoffを受け、権限強制は#803。 | 本文写し §2-3、OD-A |
| ISSUE-#873 | 分割条件と次phase dispatch接続を工程計画へ合わせる。 | work unit計画とdispatch条件の接続 | JSON step 7とsteps 9–10 | P3 | — | — | #873: ChangePlanへwork unit分割案と子Issue実在検査を加える。#895との接点: P3のwork unit分割案・子Issue実在検査を接続する。 | 本文写し §2-3 |
| ISSUE-#310 | 是正ループ継続/停止と取り込み未完了の判定を合わせる。 | finding処置と継続判定 | JSON finding/counter/stop rules | P1, P4 | — | — | #310: karteを使う是正ループで、実害基準・停止・再評価を結び付ける。#895との接点: P1/P4のfinding処置・再レビューに接する。karte側の実装ownerは#310。 | 本文写し §2-3、as-is G17/G18 |
| ISSUE-#857 | reviewer/triager原本bindingの目的を安全と工程受渡しに分ける。 | bindingの目的が現行契約で分かれていない。J47で決定 | 方式設計 §7.3、JSON review record | P4 | — | V-01, V-15 | #857: 上位工程で承認済みpolicyによる指摘確定を行う。#895との接点: P4のtrusted original/disposition handoffとstop/resumeを受け、authenticity/target bindingは#857。 | README owner-judgment input / OD-A |
| ISSUE-#863 | 検査を工程gateへ置く案を新しい工程条件へ合わせる。 | 検査点とstage入口の対応 | JSON start/exit conditions | P2, P6 | — | V-02, V-09, V-16 | #863: Codex上限引継ぎのattemptとcommit固定を検査する。#895との接点: 上限引継ぎattempt/commit binding。P2/P6移行後の適合確認。 | 本文写し §2-3 |
| ISSUE-#826 | gitgate/issue_start verbのactor/target/OID binding目的を確かめる。 | 安全bindingとrole分担の境界。J48で決定 | 方式設計 §7.3、JSON工程内使用箇所 | P2 | — | V-09, V-15 | #826: 安全なverbのactor/target/OIDをtrusted bindingへ結ぶ。#895との接点: P2のstart/work-surface/resume/integration遷移を受け、verb authorization/bindingを#826が強制する。 | README owner-judgment input / OD-A |
| ISSUE-#784 | review/triager bindingとtriage失敗後の戻りを分ける。 | 原本保護と工程記録の目的混在 | 方式設計 §7.3、JSON return rules | P1, P4 | — | V-01, V-12, V-15 | #784: finding-triagerの提案専用結線と失敗時復帰を作る。#895との接点: P4のreview原本→独立triage→提案/待ち順を定める。安全強制は#784。 | README owner-judgment input / OD-A |
| ISSUE-#838 | karte設計の復元が新設計と重なるか確認する。 | 設計復元の重複可能性 | 方式設計 §6はkarte継続、§7の境界 | 適合確認のみ：P4/P6実装後にkarte設計の復元範囲と重複しないか確認 → #838 | — | V-15, V-16 | #838: karte/karte_notifyの設計を復元する。#895との接点: karte設計の復元。P4とP6の実装後に照合する。 | 本文写し §2-3/§2-4、2026-12-10決定 |
| ISSUE-#839 | issue_start工程制御の復元が新制御器と重なるか確認する。 | 進行責務の置換範囲 | 方式設計 §§4–6 | 適合確認のみ：P1/P6実装後にissue_start設計の復元範囲と照合 → #839 | — | V-15, V-16 | #839: issue_start/issue_envelopeの工程制御を復元する。#895との接点: issue_start/envelope設計の復元。P1/P6と照合する。 | 本文写し §2-3/§2-4、2026-12-10決定 |
| ISSUE-#840 | gitgate回収/解放の復元が新adapter責務と重なるか確認する。 | worktree lifecycle責務の重複可能性 | 方式設計 §6はgitgate継続利用候補 | 適合確認のみ：P2/P6実装後にgitgate回収境界を照合 → #840 | — | V-09, V-16 | #840: gitgate/branch_sourceの安全制御を復元する。#895との接点: gitgate/branch_source設計の復元。P2/P6と照合する。 | 本文写し §2-3/§2-4、2026-12-10決定 |
| ISSUE-#652 | #371導入後の初回実dispatchを検証する。 | 実装変更ではなく検証 | 製品実装は割り当てない。V-13, V-16との重複確認 | 適合確認のみ：初回実dispatchの検証。V13/V16を照合しコードは作らない → #652 | — | V-13, V-16 | #652: #371導入後の実dispatchとrole権限をlive検証する。#895との接点: #371の初回実dispatch検証。実装はせずV13/V16相当の適合確認。 | 本文写し §2-4、README検索記録 |
| ISSUE-#802 | pr-reviewer実機の取り込みを測る。 | 実装変更ではなく検証 | 製品実装は割り当てない。handoff/karte観測をV-01, V-16と照合 | 適合確認のみ：実PRのreview handoffをV16で確認しコードは作らない → #802 | — | V-01, V-16 | #802: pr-reviewerの実機handoff取り込みを検証する。#895との接点: 実PRでreviewer取り込みを検証するだけ。V16の実機適合確認。 | 本文写し §2-4、README検索記録 |
| ISSUE-#848 | 実PRでlive検証する。 | 実装変更ではなく検証 | 製品実装は割り当てない。#897/#898通し確認と重複照合 | 適合確認のみ：実PRのclean-review/AC pathをV03/V16で確認 → #848 | — | V-03, V-16 | #848: clean reviewのAC更新を実PRでlive検証する。#895との接点: live PR review pathの確認のみ。P4を実装しない。 | 本文写し §2-4、README検索記録 |
| ISSUE-#858 | tracking treeとAC2記録経路を保つ。 | Issue treeの証跡・native順 | architecture tree変更前後記録。方式設計 §7.1 | P6 | — | — | #858: worktree所有台帳とgitgateの縮小をまとめるtracking。#895との接点: native tracking順とAC変更記録を保つ。P6の移行追跡owner。 | 本文写し Dependencies、README §2 |
| ISSUE-#898 | 実装完了を追跡する。 | tracking責務 | AC2処置issue集合と完了根拠。製品実装は追跡Issue配下 | P6 | — | V-07, V-08, V-09, V-10, V-15, V-16, V-17, V-18 | #898: #895設計と実装単位を追うtracking。#895との接点: P1-P6の実装完了tracking parent。新子Issueは必要時の案に留める。 | 本文写し Dependencies、VD-895 AC8 |
| ISSUE-#899 | 文書移設規則を扱い、#895設計内容/置場は再決定しない。 | scope境界。工程不具合は記載なし | 本文記録のout-of-scope境界 | 対象外：文書の区分/置場を扱うIssue。#895の設計内容と正本位置は変えない → #899 | — | V-16 | #899: 汎用harness文書の区分と配置を揃える。#895との接点: 文書置場の移設だけ。#895の設計内容・置場は変更しない。 | README検索記録（2026-12-13）、#899本文要旨 |
| ISSUE-#562 | 再設計面の契約文書整合を扱う周辺issue。 | 原因の究明は当該Issueが扱う | 方式設計 §4単一定義と§7.2制約への適合 | 適合確認のみ：契約説明の移設後もP1-P6の正本と矛盾しないことを確認 → #562 | — | — | #562: skill/agent契約から経緯とhook説明を移し、是正skillを整える。#895との接点: contract説明の移設。P6で参照先の整合だけ確認し、移設は#562。 | 本文写し §2-3 |
| ISSUE-#894 | Issue本文の担当範囲：triage 捕捉の再試行が、取り込み未完了の round でも業務用 binding を発行する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：review取り込み完了前のbinding発行をP4と照合 → #894 | — | — | #894: review取り込み前にtriage retryが有効bindingを出さないようにする。#895との接点: P4 triage capture retryがingest完了前にbindingを出さない境界。 | 本文写し §2-3 |
| ISSUE-#721 | Issue本文の担当範囲：karte: argparse の usage error も終了コード 2 になり EXIT_NOT_FOUND と衝突する。README の終了コード契約が usage error を含まず事実と異なる | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P4のCLI取り込みがusage errorを誤成功扱いしないことを照合 → #721 | — | — | #721: karte argparse usage errorのexit code衝突を直す。#895との接点: CLI usage error codeはP4報告取り込みの隣接I/F。#721自身の責務。 | 本文写し §2-3 |
| ISSUE-#750 | Issue本文の担当範囲：[Maintainability K-05] karte similarity/touchedを責務分離して負債ゼロ | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P4のfinding担当分離との境界だけ照合 → #750 | — | — | #750: karte K05のsimilarityと担当分離を扱う。#895との接点: karte similarity/task splitはP4 downstream。重複修正しない。 | 本文写し §2-3 |
| ISSUE-#751 | Issue本文の担当範囲：[Maintainability K-06] karte通知フックの入力検証・通知判断を分離して負債ゼロ | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P6 hook一覧・通知分離との境界だけ照合 → #751 | — | — | #751: karte notify hookの検査と通知を分ける。#895との接点: notification hookの二分はP6のhook一覧との整合確認だけ。 | 本文写し §2-3 |
| ISSUE-#756 | 周辺issue。#858 treeには#896から#756、次に#897の順が記録される。 | tree順の前提。個別不具合未確認 | #858 native order / architecture tree traceability | 適合確認のみ：P2のno-lock生存判定と矛盾しないことを確認 → #756 | — | — | #756: #745のdurable_lock/SessionStart残件を追う。#895との接点: #745のlock/SessionStart負債。#895のno-lock制約と競合しないことだけ確認。 | 本文写し §2-3、README §2 |
| ISSUE-#823 | Issue本文の担当範囲：feat(issue-pipeline): 変更影響面と同型根本原因探索をIR/CPへ結線する（S1+S2） | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P4/P5のimpact recordと同根因の扱いを照合 → #823 | — | — | #823: 影響surfaceで同根因をまとめる契約を扱う。#895との接点: impact-surface analysisは別Issue。P4/P5の同根因記録と衝突しないかだけ見る。 | 本文写し §2-3 |
| ISSUE-#825 | Issue本文の担当範囲：feat(change-plan): live検証の要否判定とケース証拠を既存CPへ接続する（S6） | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P4のreview coverage evidenceとの接点だけ確認 → #825 | — | — | #825: impact surface validationをCPへ結ぶ。#895との接点: CP linkはP4 acceptance evidenceと適合するか確認する。 | 本文写し §2-3 |
| ISSUE-#785 | Issue本文の担当範囲：feat(karte): trusted自動仕分け確定とadvisory判定・STOP整合を実装する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P5のtrusted operation boundaryとの適合確認 → #785 | — | — | #785: trusted auto-commitとadvisoryの境界を合わせる。#895との接点: auto-commit/advisory trustはP5境界と適合確認する。 | 本文写し §2-3 |
| ISSUE-#832 | Issue本文の担当範囲：improvement(triage): triager が reviewer の到達経路・前提脅威の根拠を独立評価し、棄却候補を理由コード付きで owner-review に集約提示する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P4の独立評価に必要なthreat/evidence条件を照合 → #832 | — | — | #832: 到達経路と前提脅威を独立評価する。#895との接点: security/evidence assessmentはP4 review独立性の隣接Issue。 | 本文写し §2-3 |
| ISSUE-#786 | Issue本文の担当範囲：feat(triage): #683の検証済みhandoffによる自動deferredと実運用検証を完成する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P1 owner wait/cancel条件との接点だけ確認 → #786 | — | — | #786: #683のdeferred処置を自動化する。#895との接点: deferred処置はkarte側。P1のwait/owner_actionと接する。 | 本文写し §2-3 |
| ISSUE-#824 | Issue本文の担当範囲：test(hooks): Claude/CodexのALLOW・DENY対照契約fixtureを整備する（S3） | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P2/P6 hook gate fixtureとの境界だけ照合 → #824 | — | — | #824: hook ALLOW/DENYのfixtureを整える。#895との接点: hook許可のtest fixtureはP2/P6に接するが実装ownerは#824。 | 本文写し §2-3 |
| ISSUE-#724 | Issue本文の担当範囲：feedback_ledger: オーナー判断の登録漏れを防ぐため、捕捉契機・実行経路・完了確認を主文脈へ接続する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P1の判断recordを別ledgerへ重複保存しないことを確認 → #724 | — | — | #724: owner判断feedback ledgerを導入する。#895との接点: owner feedback ledgerは#724。P1判断記録を二重保存しない。 | 本文写し §2-3 |
| ISSUE-#576 | Issue本文の担当範囲：PR #233 の公開前 remote 検証要件を #538／gitgate の複数ロール push 設計へ引き渡す | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P5 external operation record/readbackとの適合確認 → #576 | — | — | #576: PR公開前のremote検証要件をgitgateへ渡す。#895との接点: remote publish前検査。P5の外部操作記録と互換性だけ見る。 | 本文写し §2-3 |
| ISSUE-#578 | Issue本文の担当範囲：harness と dsv2 の既存テストコードを tests/道具名/ へ移設する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P3-P5のtest path配置と衝突しないことを確認 → #578 | — | — | #578: 既存test codeをtests/道具名へ移す。#895との接点: test fileの配置。P3-P5のtest実装を移設するIssueではない。 | 本文写し §2-3 |
| ISSUE-#699 | Issue本文の担当範囲：[ISO 25010 / 優先3] 信頼性パターンを共通化し、failure・idempotency契約テストを導入する | 原因の究明は当該Issueが扱う | 変更/担当の記録なし。適合ACだけ確認 | 適合確認のみ：P1/P2/P5 failure/idempotencyの契約を照合 → #699 | — | — | #699: failureとidempotencyの共通patternを追跡する。#895との接点: reliability patternの横断Issue。P1/P2/P5の契約と適合確認のみ。 | 本文写し §2-3 |
| ISSUE-#607 | 発見元。broken gateの代行運用を前提とし、#895をblockしない。 | 移行中の代行条件 | 方式設計 §7.1。cutover条件は実装設計で確定 | 対象外：発見元/移行代行の扱いであり恒久工程gateの実装先ではない → #607 | — | — | #607: agy-delegate継続経路を復旧する。#895との接点: 壊れたgateの移行中代行を使う発見元。#895の工程gate実装は別。 | 本文写し Dependencies/§3、2026-12-08決定 |
| ISSUE-#375 | pr-reviewer handoff/権限分離の隣接issue。対象roleはplan-reviewerと異なる。 | role別handoff境界 | 方式設計 §§5, 7.3。N4原因は#895側で確認 | 適合確認のみ：plan-reviewerとはroleが違うためshared handoff boundaryだけ確認 → #375 | — | V-16 | #375: pr-reviewerのfindingをファイルで引き渡す。#895との接点: pr-reviewerのhandoff。#895のplan-reviewerとはroleが違うためP4の互換確認だけ。 | README検索記録、as-is §6 G16 |
| ISSUE-#534 | 観測記録を対応表の入力として使う。本文は変更しない。 | 原因なし。証拠入力 | 参照記録のみ | 対象外：観測記録だけで、観測元のIssueへ変更を割り当てない → #534 | — | — | #534: Bash編集指示とagent-command-gateの衝突を観測記録する。#895との接点: gateとの衝突の観測材料。観測元のIssue自体は編集しない。 | 本文写し §2-4、README検索記録 |
| ISSUE-#745 | Stack Iの隣接issueとして対象外に列挙。 | 原因の究明は当該Issueが扱う | #752/#753との責務を列挙以上に推定しない | 適合確認のみ：P2/P6のworktree ownership縮小後にStack I比較を照合 → #745 | — | V-16 | #745: worktree ledger/gitgate重複制御を縮小・撤去するtracking。#895との接点: Stack I比較のtracking。P6移行後の比較条件確認だけ。 | 本文写し §2-4、README検索記録 |
| ISSUE-#869 | Issue本文の担当範囲：[トラッキング] PR が対応する Issue を閉じられない構造の再発防止（着手前の AC 割り当て・分割提案と、PR と Issue の closing 不整合の機械検査） | 原因の究明は当該Issueが扱う | 修正を割り当てない | 適合確認のみ：P3分割とP6 closure追跡の既存ACを照合 → #869 | — | V-16 | #869: PR-issue closing不整合を検出・分割するtracking。#895との接点: tracking only。P3のChangePlan分割とP6のclosure追跡に接する。 | 本文写し §2-4、README検索記録 |
| ISSUE-#565 | N6関連の工程外隣接issue。 | N6との関連のみ記録 | 工程定義でreceipt実装を解消したとは扱わない | 対象外：Codex委譲指示の競合はN6 receiptとは別の不具合 → #565 | — | — | #565: Codex委譲指示の衝突を解消する。#895との接点: Codexの指示競合。N6のreceipt contractとは別問題。 | 本文写し §2-4 |
| ISSUE-#833 | N6のSubagentStop receipt不具合に関係する工程外issue。 | receipt欠落。実装原因は未確認 | 工程外hook receipt契約。#895で実装を割り当てない | 対象外：SubagentStop receiptのhook実装は工程定義外。#833が受け持つ → #833 | — | — | #833: gh-create-issue の SubagentStop フックが receipt を書かない（6 dispatch で 0 件）原因の是正と、fallback 提示契約の見直し。#895との接点は担当欄の境界・適合確認に限る。 | 本文写し §2-4、N6 |
| ISSUE-#871 | Issue本文の担当範囲：[#869 子3] pr_merge_gate の owner report に「この PR が閉じる Issue」と「閉じられない理由・子 Issue」の行を出す（merge 直前の fresh 評価） | 独立Issue #871の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：#869のowner report表示。P5のclose/PR宣言との互換だけ確認 → #871 | — | — | #871: merge前owner reportに閉じるIssueと理由を示す。#895との接点: merge前のclosing宣言表示。P5のowner reportと適合確認だけ。 | 本文写し §2-4 |
| ISSUE-#874 | Issue本文の担当範囲：[#869 子2] PR 本文の closing 宣言と参照先 Issue の未チェック AC を CI で照合し、Issue を閉じられない PR を PR 時点で検出する | 独立Issue #874の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：#869のCI照合。P5/P6のclosure evidenceとの互換だけ確認 → #874 | — | — | #874: PR closing宣言と未check ACをCIで照合する。#895との接点: PR本文と未check ACのCI照合。P5/P6 closure checkと適合確認だけ。 | 本文写し §2-4 |
| ISSUE-#841 | Issue本文の担当範囲：[Architecture Discovery / Ledger] adr・feedback_ledgerの記録境界とPFD/DFDを復元する | 独立Issue #841の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：ledger/ADR discoveryとP1/P2 record ownerの衝突だけ確認 → #841 | — | — | #841: ADRとfeedback ledgerの記録境界を復元する。#895との接点: ledger/ADR discovery。P1/P2 record boundaryとの適合確認だけ。 | 本文写し §2-4 |
| ISSUE-#842 | Issue本文の担当範囲：[Architecture Discovery / Quality Gates] 品質ゲート・資産同期機構のPFD/DFDと設計判断を復元する | 独立Issue #842の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：quality-gate discoveryとV15/V17の責務だけ照合 → #842 | — | — | #842: 品質gateとasset同期の設計を復元する。#895との接点: quality gate discovery。V15/V17との適合確認だけ。 | 本文写し §2-4 |
| ISSUE-#835 | Issue本文の担当範囲：[Tracking / Architecture Discovery] 既存開発基盤のADR・PFD・DFDを発掘し、改修時のドリフトを防ぐ | 独立Issue #835の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 対象外：architecture discovery parentでありpipeline実装の行先ではない → #835 | — | — | #835: 既存基盤の設計記録を発掘するtracking。#895との接点: architecture discovery parent。既存設計の証拠を参照するのみ。 | 本文写し §2-4 |
| ISSUE-#368 | 欠陥混入率・効率のtrackingで、工程構造再設計とは別。 | 対象が別 | 再設計後の効果測定候補。製品工程修正は割り当てない | 適合確認のみ：導入前後の比較定義だけ確認。効果測定は#368が所有 → #368 | — | V-16 | #368: pipeline再設計後の欠陥混入率・効率を測る。#895との接点: 導入前後の共通計測だけを参照。P1-P6の実装には含めない。 | 本文写し §2-4 / Dependencies |
| ISSUE-#370 | Issue本文の担当範囲：merge 後に判明する「同時に処置すべきだった」欠陥の混入率を下げる | 独立Issue #370の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 対象外：merge後の欠陥混入率trackingで工程実装と別 → #370 | — | — | #370: 同時に直すべき欠陥の混入率を下げる。#895との接点: 統合後の不具合計測は別tracking。工程遷移は変更しない。 | 本文写し §2-4 |
| ISSUE-#376 | Issue本文の担当範囲：バックログのバッチ棚卸し運用を定める（オーナー処分のスループット向上） | 独立Issue #376の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 対象外：backlog棚卸しの運用で工程制御を変えない → #376 | — | — | #376: backlogをまとめて棚卸しする。#895との接点: backlog運用。工程記録・gateの変更対象ではない。 | 本文写し §2-4 |
| ISSUE-#521 | Issue本文の担当範囲：[トラッキング] issue-pipeline にオーナー判断のフィードバックループを導入する | 独立Issue #521の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 対象外：feedback loop trackingでRun状態の正本を持たない → #521 | — | — | #521: owner判断のfeedback loopを追跡する。#895との接点: feedback tracking。実行状態・工程判定の正本は持たない。 | 本文写し §2-4 |
| ISSUE-#891 | Issue本文の担当範囲：agy-delegate を別々の worktree から同時に依頼でき、各依頼の書き込みを依頼元 worktree の中に保てるようにする（#607 の続き） | 独立Issue #891の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：agy worktree isolationをV09/V16で照合し別実装を作らない → #891 | — | V-09, V-16 | #891: agy-delegateの並行worktreeを分離する。#895との接点: agy-delegate worktree isolationはP2の信頼境界に隣接する。 | 本文写し §2-4 |
| ISSUE-#831 | Issue本文の担当範囲：工程に乗らない低難度作業を主文脈から Codex へ渡す経路の方式を決める（spike） | 独立Issue #831の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 対象外：pipeline外の作業spikeで工程の入口/承認を変更しない → #831 | — | — | #831: 工程に乗らない低難度作業を主文脈から Codex へ渡す経路の方式を決める（spike）。#895との接点は担当欄の境界・適合確認に限る。 | 本文写し §2-4 |
| ISSUE-#543 | Issue本文の担当範囲：review_system側test-strategyに検査レベル（単体/結合/システム）のプレフィックスを導入する | 独立Issue #543の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：test-level prefixとP3-P5の検証artifactとの互換だけ確認 → #543 | — | — | #543: test-strategyへ検査levelのprefixを加える。#895との接点: test strategyの分類。P3/P4の検証成果物と互換確認のみ。 | 本文写し §2-4 |
| ISSUE-#703 | Issue本文の担当範囲：[ISO 25010 / 優先7] 成果物間のTrace link・orphan検査を導入する | 独立Issue #703の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：artifact trace linkとV17 evidence_refsの接点を確認 → #703 | — | — | #703: 成果物間trace linkとorphan検査を導入する。#895との接点: trace links/orphan checkは別Issue。#895のV17 evidence referenceと適合を確認。 | 本文写し §2-4 |
| ISSUE-#330 | #513に隣接するが対象外。持続STOP要件を先取りしない。 | scope境界 | stop policyは#513のowner判断待ち | 対象外：#513隣接のkarte loop改善でstop policyを先取りしない → #330 | — | — | #330: karteの指摘修正ループを改善する。#895との接点: #513のstop policyに隣接するが、そのpolicyは#895で先に固定する。 | 本文写し §2-4 |
| ISSUE-#691 | Issue本文の担当範囲：[トラッキング] レビュー指摘の自動仕分けとAdvisory中央台帳を導入する | 独立Issue #691の対象領域。#895の原因分類と混ぜない | 変更を割り当てない | 適合確認のみ：finding triage/advisoryとP4の独立review境界だけ確認 → #691 | — | — | #691: [トラッキング] レビュー指摘の自動仕分けとAdvisory中央台帳を導入する。#895との接点は担当欄の境界・適合確認に限る。 | 本文写し §2-4 |
| ISSUE-#426 | adopt-branch local-ref tip不一致拒否をdefense-in-depthとして維持する。一次根拠は2027-01-02に照合（J50）。 | 安全境界の既存判断 | 方式設計 §7.1。根拠と答えは J50 | P2 | — | — | #426: worktree解放後に残るlocal refを安全に処置する。#895との接点: P2のbranch/worktree recovery。stage 4の拒否は維持し、解放側を先に直す。 | README「関連Issueの決定」、as-is §10.3 |
| PR-#888 | 対象外隣接PRとして列挙。Issueではない。 | 実装原因なし | 対象外境界のみ | 対象外：PRに実装を割り当てない。#888は関連記録のみ | — | — | PR操作・修正を割り当てない | 本文写し §2-4 |


## 2. 境界と関連Issueから移した判断

### 2.1 隣接Issue・検索記録・Codex実行経路

**検索記録（2027-01-02 14:56）**：保存されたIssue Search結果のqueryは `repo:hiratashinnya/review-system "#895" is:issue is:open`。57件中#895を除く56件を本表に配置した。2026-12-13の検索と同じ56件で増減はない。2026-12-08以降に起票され検索へ出ないopen Issueは0件だった。これは保存検索の照合記録であり、以後のGitHub状態を示すものではない。

対象外隣接Issueも実物の題名・本文・ACを読んで担当を分けた。各行は、独自実装を持つ、P1〜P6への適合確認だけ行う、または#895では直さず具体的理由とIssue行き先を書く。#534は観測記録、#565はCodexの委譲指示競合、#833はSubagentStop receipt実装、#368/#370は計測tracking、#607は代行経路で、それぞれ本工程の実装先にしない。#375はpr-reviewer対象でplan-reviewerとはroleが違う。#838〜#840の設計復元、#652/#802/#848の実機検証、#869配下のclosure trackingは、実装後の適合確認として扱う。既存IssueのAC改訂・分割・統合は案の提示に留める。

**Codex実行者の経路**：確認対象はREADMEに記録されたissue-implementer経路である。callerのlinked worktree、profile pin、main checkout trust、source/artifact snapshot、prompt/output pathを検査し、同じworktreeをcwdとして起動する。直接の台帳writer呼出しは確認されていない一方、workspace内の書込範囲に台帳pathがあれば到達しうる。したがって「台帳へ到達できない」「OS層で全書込みが隔離される」とは言わない。read-only Codex経路、OS isolation、Codex PoCは未確認のため合格扱いしない。

### 2.2 預かった判断を一つずつ分けた一覧

「実装で決めてよい」は内部の関数名・保存形式等の実装詳細に限る。上位の安全条件、owner権限、手順、利用者の操作を変えない条件を同じ行に記した。J07の50遷移の最終採否だけが未決で、方式の採否と一緒に尋ねる（§6）。

| ID | 元Issue | 判断 | #895での答え | 決めた場所・そこからの導出 | 状態 | 担当・検証 |
|---|---|---|---|---|---|---|
| J01 | #875 | 工程別の完了証跡 | 完了した工程は別々のrecordとし、失敗・中断を成功証跡にしない。 | 2026-12-31のowner決定。JSON `record_envelope.record_isolation`、`execution_rules[id=resume]`、architecture §8.1.2。 | 決まっている | P1 / V-02, V-18 |
| J02 | #875 | 回収失敗と物理削除 | handoff回収・終了照合とworktreeの物理削除を分け、実装機構は#875で契約条件を満たす方法を選ぶ。 | #875の実物とarchitecture §8.10。成功を先に記録せず、終了不明はwaitに残す条件はJSON `waits[name=run_termination_reconciliation]`。 | 実装で決めてよい | P2 / V-03, V-18 |
| J03 | #662 | 工程順序 | 16工程を順番どおり実行し、前提記録のない工程へ飛ばさない。 | 2026-12-31 owner決定、architecture §12.2、JSON `steps`・`execution_rules[id=missing_start_condition]`。 | 決まっている | P1, P3 / V-11, V-14 |
| J04 | #662 | 差戻し先 | findingの原因成果物に対応する工程へ戻し、影響した後続recordだけを再評価する。 | JSON `steps[*].return`、`execution_rules[id=resume]`、`results`。#662の同一branch AC。 | 決定から一つに定まる | P1, P3 / V-12 |
| J05 | #662 | 中断後の再開位置 | 再開は合格recordのない最初の工程から行い、保存済みwaitと合格recordを残す。 | 2026-12-31 owner決定、JSON `execution_rules[id=resume]`、`record_envelope.execution_control_record.pause_or_block_does_not_erase_pass_records`。 | 決まっている | P1, P2 / V-02, V-13 |
| J06 | #662 | latest ownerと失敗entry | 同一Issue・branchの失敗entryをlatest owner扱いして後続を詰まらせる契約を解くが、#662の前進時同一branch継承と#426拒否を保つ。 | #694項目2の2026-12-07移管、#662 AC3（latest ownerがreleased・回収済みでない継承を拒否）、README安全境界。 | 決定から一つに定まる | P1, P2 / V-09, V-13 |
| J07 | #662 | 50遷移の最終区分 | 50行の通す／禁止／対象外案の最終採否は、この表では確定せず別段階でownerに確認する。 | `replay-cases.json`と`review-cases.md`の区分案。最終owner区分は別の認識合わせ工程。 | 本当に決まっていない | P3 / V-11–V-14 |
| J08 | #559 | 古いworktreeの誤利用 | reviewerを古い残留worktreeへ送らない。 | README「関連Issueの決定と安全・信頼境界」、#559の実物、method §7.1。 | 決まっている | P2 / V-09, V-16 |
| J09 | #559 | 対象不明dispatchの残留確認 | branchが分からないdispatchは無関係と確認できない残留を調べるが、全dispatchを一律拒否しない。 | #354/#559 owner boundaryを記録したREADME、JSON `execution_rules[id=start_gate]`。 | 決まっている | P2 / V-08, V-16 |
| J10 | #896 | worktree ledgerの最小形 | ledgerはdispatchとagent_idの対応を中心にし、worktree位置は信頼したcwd情報から導き、生存判定にlock/PIDを使わない。 | #859 AC9のowner決定、#896本文・コメント、architecture §8.10。 | 決定から一つに定まる | P2 / V-09, V-15 |
| J11 | #896 / #409 | 永続Run recordの所有者 | 実行の状態は進行役の耐久状態だけが持ち、その実装を #409 が担う。#896 の台帳は dispatch（Issue・役割・試行）と agent_id の対応だけを持ち、実行の状態を写さない。 | #859 AC9 のオーナー決定（2026-11-25、台帳の最小化）、#896 の「落とさない条件」（最小化を変えない）と AC4（二重の正本を持たない）、設計書 §8.3「状態の正本は実行基盤の耐久状態」。#896 に実行の状態を持たせる案と、#409 に台帳を統合する案は、最小化の決定か担当の分け方に反する。 | 決定から一つに定まる | P1, P2 / V-02, V-09 |
| J12 | #868 | 再開位置のworktree binding | 再開時にwork_location・branch・commitを照合し、不一致なら止める。 | method §5、JSON `waits[name=run_termination_reconciliation]`、`execution_rules[id=resume]`。 | 決定から一つに定まる | P2 / V-09 |
| J13 | #868 | worktreeが消えた後の扱い | 止まった AI を起こし直さない。記録した branch と commit から新しい作業面を作り、合格記録がない最初の工程を新しいRunとして始める。記録と照合できなければ止めて知らせる。自動で起きた古いRunは、作業場所がRunの記録と合わないので、main checkout への書込みと commit を拒否する。 | 2026-12-31 オーナー決定（合格記録がない最初の工程から再開）、設計書 §8.5「会話に頼らない再開」、方式設計 §5。#868 の実測では、自動削除されるのは未保存の変更も未 push の commit もない作業面だけなので、作り直しても成果は失われない。拒否の機構は #868 が選ぶ。 | 決定から一つに定まる | P2 / V-09 |
| J14 | #897 | 実機検証の担当範囲 | #897は固定SHAを対象にした独立live検証を行い、実装の作成担当にはしない。 | 2026-12-28 owner decision、#897本文、V08–V10/V16の検証目的。 | 決まっている | 適合確認のみ / V-08–V-10, V-16 |
| J15 | #409 | AgentRunを使う範囲 | 進行役が起動する全工程・全役割のRunを対象にする。例外の工程や役割を設けない。 | 2026-12-31 オーナー決定（工程を飛ばさない）、JSON `record_envelope.execution_control_record`、設計書 §8.3。 | 決定から一つに定まる | P1, P2 / V-02 |
| J16 | #409 | close gateと状態正本 | Issue を閉じてよいかは工程16の開始条件と終了条件だけで決め、別の close gate を作らない。入力は J11 の実行の状態、工程ごとの合格記録、外部操作の照合結果とする。 | 定義 JSON `steps[step=16]`、2026-12-31 オーナー決定（close は工程16で機械が行う）、J11。 | 決定から一つに定まる | P1, P2, P5 / V-02, V-18 |
| J17 | #810 | reviewer handoffのpath解決 | 検査した場所と実際に書く場所を必ず同じにし、一致を確かめられない書込みは拒否する。解決の規則は1か所に置き、書込み時と取込み時で共有する。相対 path を拒否するか、Runの作業場所を基準に解決するかは、#810 の実測の後に実装で選ぶ。 | 方式設計 §5・§7.2（cwd一致）、`karte/handoff_path.py` の規則を1か所に置く既存の契約。どちらの手段でも守られる条件は同じ。 | 決定から一つに定まる | P4 / V-16 |
| J18 | #810 | 変更されたreview reportのretry | 前の記録を上書きも削除もせず、新しい試行として追記する。採用するのは、現在のRun・round・対象版に結び付き、取込みが最後まで終わった試行だけとする。 | JSON `record_envelope.record_isolation`（追記のみ）・`version_binding`。置き換える案は追記のみに反し、内容が変わった報告を一律に拒む案は修復を止める。 | 決定から一つに定まる | P4 / V-01, V-12 |
| J19 | #810 | review originalとkarte binding | 原本をIssue/round/Run/phase/対象版へ結び、write guardとingestで同じpath規則を使う。 | architecture §8.10 2026-12-24境界、JSON `record_envelope.version_binding`・`actor_identity_binding`、#810の共有resolver AC。 | 決定から一つに定まる | P4 / V-01, V-15 |
| J20 | #793 | review envelopeと報告書式の正本 | 正本は一つとする。対象版・Run・指摘IDなど機械が照合する項目は型のある欄に置き、説明と証拠は散文や複数行のまま保つ。正本の外の書式は理由を付けて拒否する。 | #793 の「落とさない条件」（正本は1か所、散文と複数行 evidence を手直しなしで受理、外の書式は理由つきで拒否）。複数の書式を受ける案は正本が分かれ、全文を解釈規則で読む案は N8 と同じ拒否を起こしうる。 | 決定から一つに定まる | P4 / V-01, V-15 |
| J21 | #793 | run_id/target_keyの受入文法 | 使える文字の規則を1か所に置き、ID を作る側と取り込む側で共有する。合わない ID は、レビューを起動する前に理由を付けて拒否する。 | ID は進行役が作る値で、利用者の入力ではない。#793 の条件（受理する値の集合の定義を1か所にする）。変換して往復させる案は、照合する値が元の ID でなくなり、対応の誤りという新しい検査対象を増やす。既存の ID が規則に合うかは #793 AC2 で確かめる。 | 決定から一つに定まる | P4 / V-15 |
| J22 | #885 | stacked初回ac-designerの入口 | 最初の版では、まだ統合されていない PR の上に次の Change を積まない。前の結果が要る Change は、依存先が完了するまで始めない。#885 は閉じずに残し、新しい仕組みが動いてから、待ち時間が実際に問題になるかを見て検討する。 | オーナー決定 2027-01-02、設計書 §8.1「直列と複数のChange」。同時に進める未完了 Change を1件とする決定（2026-12-25）とも合う。 | 決まっている | P3（依存先が未完了なら始めない）。積む入口は今回作らない / V-15 |
| J23 | #663 | ST/IT test meansの工程role | step 9のauthor_aiがtest meansを作り、independent_review_aiが評価し、step 10はimplementation_aiが実装する。 | JSON `steps[step=9].roles`, `steps[step=10].roles`。Issue #655の既存role制約はこの抽象契約と両立する。 | 決定から一つに定まる | P3 / V-11, V-12 |
| J24 | #663 | repo固有role名への対応 | author_aiをどの既存role名で実行するかは実装で決めてよい。step 9著作・独立評価、step 10実装者分離を維持する。 | JSON `steps[step=9].roles`・`steps[step=10].roles`と#663本文。 | 実装で決めてよい | P3 / V-11, V-15 |
| J25 | #714 | SubagentStopと工程終端の判定 | 終端を確認できないRunは停止照合へ置き、確認前に後工程へ成功を渡さない。 | JSON `waits[name=run_termination_reconciliation]`, `stop_causes`, `execution_rules[id=execution_completion]`。 | 決まっている | P2 / V-02, V-17, V-18 |
| J26 | #714 | hook保留・receiptの具体機構 | receipt/holdをどのhookと保存adapterで実現するかは、上記の終端・readback条件を守って実装で選べる。 | #714実物と#875 recovery contract。機構名やファイル形式の細部は利用者の安全・操作を変えない。 | 実装で決めてよい | P2, P6 / V-03, V-18 |
| J27 | #513 | 一回deny後の持続STOP | 初回試行は同じSTOP事由に対する一度のdenyと強い停止指示とし、global persistent denyや自動解除台帳は追加しない。 | #513 owner decision 2026-11-19と本文/コメント。AskUserQuestionとtodoは残す。 | 決まっている | P1 / V-13, V-14 |
| J28 | #694 item 1 | phase targetとadopt local-ref検査 | #662がdispatch/gateとadoptのtarget契約を合わせるが、#426のstage 4 local-ref拒否は維持する。 | #694 ACの2026-12-10移管、#662、method §7.1で2027-01-02根拠照合。 | 決定から一つに定まる | P2 / V-09, V-15 |
| J29 | #694 item 2 | adopt失敗後のlatest owner | 失敗author entryの再dispatch処置は#662へ移管済み。 | #694現物と#662 AC。2026-12-07 owner移管。 | 決まっている | P1, P2 / V-02, V-13 |
| J30 | #694 item 3 | dispatch後のwork surface | 同一branch継承とdispatch後の作業面は#662のworkflow契約で扱う。 | #694 item 3の2026-12-10移管、#662 AC、JSON `steps`/`execution_rules`。 | 決まっている | P2, P3 / V-09, V-13 |
| J31 | #694 item 4 | advice/injection hookのcwd import | 信頼rootとPython起動条件は#893の範囲。 | #694項目4の移管記録、#893本文。#895は工程判定の失敗時方針を扱う。 | 決まっている | P2, P6 / V-10, V-15 |
| J32 | #694 item 5 | author worktreeからのCLI起動 | CLIが検査対象branchのコードをimportしない起動信頼境界は#893へ移管済み。 | #694項目5の移管記録と#893 Scope。 | 決まっている | P2, P6 / V-10, V-15 |
| J33 | #694 item 6 | Codex hookのtrust root | Codex hookの起動root観測は#694に残り、#895は移管先にしない。 | #694項目一覧・AC、2026-12-10移管範囲。 | 決まっている | 対象外（#694が保持） / V-16 |
| J34 | #694 item 7 | CLAUDE_PROJECT_DIR未設定時のfallback | hook/CLI起動のfallback信頼境界は#893で扱う。 | #694項目7の移管記録、#893 Scope。 | 決まっている | P2, P6 / V-10, V-15 |
| J35 | #694 item 8 | settings.jsonの環境変数quote | 設定登録のquote修正は#694に残る。 | #694 item 8のACと明示された除外範囲。 | 決まっている | 対象外（#694が保持） / V-16 |
| J36 | #694 item 9 | hook一覧とharness一覧 | 一覧の欠落・Codex記述の不一致は#694に残る。 | #694 item 9のAC。#899の文書移設とは別。 | 決まっている | 対象外（#694が保持） / V-16 |
| J37 | #694 item 10 (startup) | phase-tool-gateの起動方式・-P | Python起動口、`-P`対応と版guardは#893の担当。 | #694 item10のAC分割、2026-12-10 owner approval、#893 Scope。 | 決まっている | P2, P6 / V-10, V-15 |
| J38 | #694 item 10 (gate result) | 工程gateが判定前に失敗した場合 | 判定できなければ通さない。基盤の故障として記録し、復旧を確かめてから続ける。復旧しなければ、代わりの手段を使ってよいかを本人に聞く。 | JSON `stop_causes[name=infrastructure_failure]` → `waits[name=infrastructure_recovery]` → `waits[name=owner_fallback_approval]`。2026-12-25 オーナー決定（故障1件につき一度の承認）、2026-12-31 オーナー決定（工程を飛ばさない）。 | 決定から一つに定まる | P2 / V-17, V-18 |
| J39 | #694 item 11(a) | rtk command normalization | #694の実行環境摩擦項目として残し、#895がshell parser/normalizerを新設しない。 | #694 item11 AC。工程/role safetyを変える場合のみ#895適合条件を満たす。 | 実装で決めてよい | 対象外（#694、V-16で境界確認） |
| J40 | #694 item 11(b) | tool availabilityとisolation | tool可用性とworktree isolationの具体実装は#694。Run/target binding不一致を許さない。 | #694 item11 AC(a)(b)(e)(g)と#895 JSON `record_envelope.execution_control_record.fields`。 | 実装で決めてよい | P2の条件に適合する#694実装 / V-09, V-16 |
| J41 | #694 item 11(c) | untracked residue | 残留worktreeの同一guard分は#559で扱い、#694は一致・別経路の判定を記録する。 | #694 item11 AC2とRelated、#559観測1の残留検査。 | 決定から一つに定まる | P2 / V-09, V-16 |
| J42 | #694 item 11(d) | lock未解放とfalse-live | 生存をlock/PIDで推測しない残留判定は#559/#859境界へ寄せる。別のhook文書更新は#694に残す。 | #694 item11 AC2とREADME #859 AC9/#559安全境界。 | 決定から一つに定まる | P2 / V-09, V-16 |
| J43 | #694 item 11(e) | gh pr edit obsolete/REST経路 | GitHub CLI/API経路の選択は#694で扱い、#895は外部操作結果のreadbackだけを要求する。 | #694 item11 AC(a)(b)(e)(g)、JSON `operations`/`results`。 | 実装で決めてよい | P5との適合確認 / V-03, V-16 |
| J44 | #694 item 11(f) | public APIでHarness fieldを設定しない | 現行skillが本文の対象harnessを正本とするため、新規実装は不要。 | `.ai/skills/gh-create-issue/SKILL.md` §§2,4,5,7を#694 AC11(f)が現行規則として指定。 | 決定から一つに定まる | 直さない：現行契約で充足 → #694記録 |
| J45 | #694 item 11(g) | Bash gate read-only probes | read-only probeの許可実装は#694に残し、role/toolの権限を広げない。 | #694 item11 AC(a)(b)(e)(g)とREADMEの#517制約。 | 実装で決めてよい | 対象外（#694。role境界はV-15/V-16で確認） |
| J46 | #803 | 投稿責務の境界 | #895が原本受理・投稿主体/時点・隔離handoffを定義し、posting route・最小権限・拒否は#803が強制する。 | architecture §8.10 owner decision 2026-12-24。投稿の方式は、プログラムが検証済みの原本の全文をそのまま転送する（オーナー決定 2027-01-02）。レビューした AI に投稿の権限を渡さず、要約や書き換えを挟まない。 | 決まっている | P4, P5 / V-03, V-16 |
| J47 | #857 | reviewer/triager original binding | #895が原本受理・disposition handoff・stop/resumeを決め、authenticity/target bindingと承認済み自動処置は#857が強制する。 | architecture §8.10 owner decision 2026-12-24、#857 Scope。 | 決まっている | P4 / V-01, V-15 |
| J48 | #826 | actor/target/OID束縛 | #895がstart/work-surface/resume/integration遷移を定義し、verb authorizationと対象bindingを#826が強制する。 | architecture §8.10 owner decision 2026-12-24、#826 Scope。 | 決まっている | P2 / V-09, V-15 |
| J49 | #784 | suggest-only triage順序 | #895が原本受理→独立triage→提案/判断待ちと失敗時復帰を定義し、原本保護・独立性・無断更新拒否は#784が強制する。 | architecture §8.10 owner decision 2026-12-24、#784 Scope。 | 決まっている | P1, P4 / V-01, V-12 |
| J50 | #426 | local-ref tip mismatch拒否 | stage 4の拒否を保ち、worktree解放時のlocal ref削除を先に直し、両立時はadopt側変更も含める。 | #426 owner comment 2026-08-24、`.ai/rationale/gitgate-adopt.md` stage 4、PR #432を2027-01-02照合。 | 決定から一つに定まる | P2 / V-09, V-15 |

## 3. 実装のまとまりと順番（案）

これは担当を切り出す設計案で、着手認可やIssue/PRの分割決定ではない。各まとまりの最後に付けたV番号が、そのまとまりを終えたと言うために通す検証である。

| 順 | まとまり | 作るもの | 前提 | 完了条件と終わりを示すV | 対応表行の主な範囲 | 関連Issue |
|---:|---|---|---|---|---|---|
| 1 | P1 工程位置・record・差戻し・停止再開 | JSONを読む工程判定、工程ごとの分離record、原因成果物からの戻り先、最初の未合格工程からの再開、wait/stop/retry counter | JSONの工程名・owner判断を保つ。実行の状態の置き場は J11・J15・J16 に従う | 工程飛ばしなし、合格記録保持、対象外recordを巻き戻さず、finding・中断・例外結果を区別する。**V-01〜V-05、V-11〜V-14、V-17、V-18** | N1–N3/N8、B-1/B-3、F/R/Sの工程内動作、RC1–RC7/RC13、G1–G11、L-1/L-2、CMT-02/03b/04/05/07 | #662、#875、#409（state owner境界） |
| 2 | P2 Run・worktree・起動・handoff recovery | work location/branch/commit binding、終了照合、collectとrelease分離、対象限定残留検査、Codex起動trust root、snapshot/hook接続 | P1のRun identityと J11 の分担。#426拒否と#559 no-lock制約を維持 | 生きたworktreeを奪わず、誤った作業面へ再開せず、無関係dispatchを一律停止しない。receipt/terminal/readbackと外部結果を照合する。**V-02、V-03、V-08〜V-10、V-13、V-15〜V-18** | N4–N6/N9、R14、S1–S10/S12–S18、RC5–RC9/RC11/RC12、G6–G16/G22、D-3/D-4/D-5/D-7/D-9、L-2/L-3、CMT-01/03a/03b/03c/03d/06 | #875、#559、#896、#868、#810、#893、#694 item 10 gate、#426 |
| 3 | P3 目的から作業単位別テスト・実装まで | step 1–10の入力/出力と開始条件、work unit順、no-change根拠、test-means作成role、依存先が未完了なら始めない判定 | P1/P2のrecordとtarget binding。#885 の積む入口は今回作らない（J22） | 計画単位ごとにstep 9→10を順に実行し、step 9の著作・独立reviewとstep 10実装を分離する。**V-11、V-12、V-14、V-15** | B-1–B-3、F0/F1b/F3/F5/F7/F10/F10'/F11、R4–R7/R10/R11、G19/G20、D-1/D-6、CMT-03c | #662、#663、#873、#885 |
| 4 | P4 独立review・envelope・finding処置 | reviewer role分離、canonical envelope、review original binding、分割審査coverage、finding identity/処置/再review | P1/P2のrecord identity。#793/#810 の方式は J17〜J21 に従う | 対象版と原本を機械照合し、独立review・全範囲・横断点を覆う。**V-01、V-12、V-15、V-16** | N4/N8、F2/F4/F6/F8、R2/R3/R8/R9/R12–R14、RC9/RC10、G16/G17/G21、D-1/D-5/D-9、CMT-03e/04/06 | #793、#810、#803、#857、#784、#310、#714 |
| 5 | P5 merge・統合後検証・配備・受入・完了 | owner-only merge、step 13検証、step 14手動deploy/rollback、step 15独立受入、step 16 close、外部結果readback | P4全体合格、ownerの版束縛済み操作承認 | merge/検証/deploy/accept/closeを別recordで評価し、失敗・取消・未解決結果を成功扱いしない。**V-03〜V-07、V-14、V-15、V-18** | F9、CMT-07、#713、#803の投稿境界、#786/#871/#874の適合 | #713、#803、#875、#898 |
| 6 | P6 移行・起動入口切替・旧gate撤去 | 新入口の段階有効化、旧gate停止、migration record、失敗時に一経路へ戻す回復手順、既存文書/asset整合 | P1–P5の接続ができ、V15/V16を含む境界検証が通る。レビュー結果の投稿は、プログラムによる全文転送（J46）に従う | 対象入口・開始工程・戻し先を記録し、Run/receipt/worktreeを失わず切替できる。**V-07〜V-10、V-15、V-16、V-18** | D-4/D-6/D-7、N/G/Sの実装済経路、related Issue適合・移行境界 | #893、#858、#898、#897、#714。必要な子Issueは案として提示 |

V番号は「検証のまとまり」であり作成担当ではない。18個すべてを少なくとも一つのPへ結び、P1〜P6はすべて少なくとも一つのVを持つ。`895-conformance.md` §5に同じ対応を置く。

## 4. 代行から正規経路へ移す時点（案）

切替対象は工程番号で特定する。段階のentryを一括で暗黙に切り替えず、V番号の結果とmigration recordを揃える。

| 時点 | 切替対象の入口（工程番号）と確かめるV | 問題時に戻す条件 | 根拠 |
|---|---|---|---|
| T1 限定切替 | 最初は工程1の開始・再開入口と、最初のwork unitの工程9→10だけ。V-01/V-02/V-09/V-11/V-12/V-13/V-15が通り、別branch・旧worktree・対象版違いの拒否を再現してから切り替える。 | 保存record、location/branch/commit、receiptのどれかが合わないか、結果不明なら該当入口のみ旧方式へ戻す。旧方式の権限を広げない。 | P1/P2/P3の完了record、#897 fixed-SHA確認、migration record |
| T2 全面切替 | 工程1〜16の開始・評価・owner wait・merge観測・deploy・accept・close入口を順に切り替える。工程9/10は全work unitで反復し、差戻し・session resume・例外結果を含める。V-01〜V-18をすべて通す。 | 最後に合格した入口単位へ限定して戻す。rollback先とRun recordの読戻しを確認できなければSTOPしてownerへ知らせる。 | P1–P5、#897/#898の固定SHA検証とV全件readback |
| T3 旧gate停止 | T2の全入口で新guardとrecordが有効で、V-15/V-16/V-17/V-18を含む境界・終端確認が再現できた後に、工程1〜16の旧重複進行判定を停止する。工程9/10の再dispatch・owner操作も対象に含む。 | 停止後に再開・差戻し・安全guardが欠けたら旧gateを該当入口へ戻す。復元不能なら移行を止めowner判断を待つ。 | P6 migration record、V-01〜V-18、#897 live result、#893起動境界、#803のWrite/posting境界 |

## 5. 数の照合と残件

| 種類 | 母集合 | 対応表 | 差 | 備考 |
|---|---:|---:|---:|---|
| Issue本文の既知不具合 N | 9 | 9 | 0 | N1–N9 |
| 1b時点の追加不具合 B | 3 | 3 | 0 | B-1–B-3 |
| 前進・手戻り・中断再開の遷移 F/R/S | 50 | 50 | 0 | F15 / R16 / S19 |
| 根本原因 RC | 14 | 14 | 0 | RC1–RC14をK1–K47へ対応付け |
| GAP G | 22 | 22 | 0 | G1–G22 |
| 文書・コード差分 D（既存） | 8 | 8 | 0 | D-1–D-7、D-9 |
| 文書・コード差分 D（§10候補） | 2 | 2 | 0 | D-Candidate-1/2 |
| 契約欠落 L | 3 | 3 | 0 | L-1–L-3 |
| 関連Issue検索候補 | 56 | 56 | 0 | 2027-01-02 14:56取得。12-13と同一候補 |
| 本文対象外の検索外隣接Issue | 17 | 17 | 0 | 対象外隣接22件から検索重複5件を除く |
| #426の判断入力 | 1 | 1 | 0 | Issueとmethod §7.1の根拠を2027-01-02照合 |
| PR #888 | 1 | 1 | 0 | Issue件数には含めない |
| **母集合小計** | **186** | **186** | **0** | N/B/F-R-S/RC/G/D/L/Issue/PR |
| 補助追跡：review comment case | — | 11 | — | AC2母集合外 |
| **対応表合計** | — | **197** | — | **186＋11** |

行種別の再計数は、N=9、B=3、F/R/S=50、RC=14、G=22、D=10、L=3、関連Issue=74（検索56＋検索外隣接17＋#426）、PR=1で186。補助CMT=11を加えて197。関連Issue検索の外部候補と対象外隣接に重複する#534/#607/#375/#745/#869は一行ずつ。

対応表内の作成割当と検証割当は別物である。P1〜P6は6/6すべてにVを割当て、V-01〜V-18は18/18すべて少なくとも一つのPへ接続した。検証担当の詳細は `895-conformance.md` §5。C-55 は V-17 が確かめる。

50遷移の最終区分はowner確認待ちで、案のまま実装順の認可根拠にしない。#409/#896 の分担、#868 の作業面、#810 の path と再試行、#793 の書式と ID、#885 の積み上げ、#694 項目10 の故障方針、#803 の投稿方式は §2.2 に答えと根拠を書いた。

## 6. 聞くことと、聞いて決まったこと

**まだ聞いていないこと**は、過去の50の動きの最終区分（J07）だけである。方式の採否と一緒に尋ねる。

**聞いて決まったこと（オーナー決定 2027-01-02）**

| 聞いたこと | 決定 | 採らなかった案と、その不利な点 |
|---|---|---|
| 前の Issue の PR が統合待ちのとき、その上に次の Issue の作業を積むか（J22、#885） | 最初は積まない。#885 は残し、新しい仕組みが動いてから待ち時間を見て検討する | 積めるようにする案：下の PR が直るたびに上の検証とレビューをやり直し、同時に1件という決定も変える必要がある |
| レビュー結果を誰が PR に残すか（J46、#803） | プログラムが、検証済みの結果の全文をそのまま転送する | レビューした AI が書く案：外部へ書く権限をレビュー担当に渡す。要約だけ載せる案：PR から指摘の詳細が分からない |
