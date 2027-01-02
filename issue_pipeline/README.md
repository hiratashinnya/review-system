# Issue #895 設計基盤（2b WU-A / P2'）

## 現在の設計入口

このREADMEの後半は、2026-12-29時点のWU-A入力台帳を歴史記録として残したものです。現在の設計・工程・担当を確認するときは、次の資料を参照してください。

| 知りたいこと | 現在の入口 |
|---|---|
| 全体の方式、16工程の担い手、例外、配備と完了の分担 | `issue_pipeline/architecture/architecture_v0.9.6.md`。経緯・根拠は `architecture_v0.9.6_records.md`、Issue #895からの引継ぎは `handoff-895.md` |
| 唯一の工程定義と再生資料 | `issue_pipeline/transition/change-lifecycle.json`（`definition_version` 1.0.0。機械が読む正本）、説明は `change-lifecycle.md`、再生集合は `replay-cases.json`、照合資料は `review-cases.md` |
| 方式比較、原因と解消先の対応、適合チェックリストと製品検証案 | `issue_pipeline/design/895-method-design.md`、`895-resolution-map.md`、`895-conformance.md`、`design/README.md` |
| #895の作業計画・受入条件の検証設計 | `issue_pipeline/change_plan/CP-895.md` と `issue_pipeline/verification_design/VD-895.md` |

現行資料は同じ16工程定義 1.0.0 とarchitecture v0.9.6を参照します。CP/VD/READMEの追加更新と、まだ行っていない全体レビュー・オーナー判断・最終区分の検査状況は、各本文とPRの最新記録で確認してください。

## 当時の入力台帳（WU-Aの歴史記録）

以下はWU-Aの母集合とP2'の入力を固定した当時の記録です。現在の設計入口や進捗の説明ではありません。本文中の `tmp/issue-895/` は、このリポジトリに含まれない手元の作業記録を指します。

---

## 範囲と使い方

本書は `issue_pipeline/change_plan/CP-895.md` の P2'・WU-A だけを実施した入力台帳である。方式比較、to-be、データ構造、実装設計はここでは扱わない。#895 の AC、`issue_pipeline/verification_design/VD-895.md`、ChangePlan は変更していない。

WU-A の母集合は、本書の「固定した母集合」に列挙した Issue 本文・凍結 PFD/GAP・関連 Issue 再検索・承認済み制約を合わせたものとする。後続作業はこの母集合の ID と出典を参照する。新しい不具合を追加するときは独立レビュー開始前後の境界に従い、開始前なら本書を更新し、開始後なら CP の規則で子 Issue へ送る。P3の中間独立レビュー開始時刻は2026-12-29 15:42:45 +0900、対象HEADは`045e1d7101408abe0fb04aef05694c04f1a3481c`。

AC1 の判断結果は手元の作業記録（2026-12-11 の Issue #895 本文写し）の Scope 1 と §2「着手順」を正本とし、ここでは再決定しない。

### 入力資料

| 資料 | WU-A / P2' での使い方 |
|---|---|
| `issue_pipeline/change_plan/CP-895.md`、`issue_pipeline/verification_design/VD-895.md` | 範囲・順序・不変条件・AC の正本。両方とも変更しない。 |
| `tmp/issue-895/issue-895-body-live-20261211-acrev.md` | N1〜N9、Issue §2〜§4、AC1・owner decisions の母集合。SHA-256 は `71383208d9a900eba94fc3bf145c3fa913fb446ab0ad728d736e5be2f85e7ece`。 |
| `tmp/issue-895/pfd-gap.md` | 凍結 as-is、遷移 ID・GAP・D/L と §10 読み替え。SHA-256 は `1946e344e9d01b6ea8e23948b9b31d31cc0028277574a52fb275fcd0e6ab834d`。 |
| `tmp/issue-895/phase-a-execution-log.md`、`tmp/issue-895/consolidation-plan.md` | Phase A の既達成分と統廃合分類・責務境界を参照。実行記録は148操作を記し、WU-A で Phase A を再実行しない。 |
| `tmp/issue-895/owner-directives.md`、`tmp/issue-895/HANDOFF-main.md` | general-purpose 代行、独立レビューと著作・是正分離、上流粒度などの既決制約を確認。 |
| `tmp/issue-895/owner-directive-2b-pivot.md`、`tmp/issue-895/pivot-assessment.md` | 2026-12-13 の方針転換とその影響評価を入力にし、PoC で確認済み / 未実施の境界を読む。方式の中身は本書に持ち込まない。 |
| `tmp/issue-895/poc-result.md` | 既実施 PoC の結果と未確認項目の登録。再実施しない。 |

## 固定した母集合

### #895 本文の既知不具合と不具合追加の境界

本文写しの §1 にある N1〜N9 を固定する。定義と根拠は Issue 本文写しを参照する。

1. N1 継続検査が正当な工程遷移を拒否する。
2. N2 文書上の「再開」と継続検査が食い違う。
3. N3 change-planner を同じ branch へ再 dispatch できない。
4. N4 plan-reviewer の handoff Write が拒否されうる。
5. N5 台帳外の実行中 agent の worktree が他の gated dispatch を止める。
6. N6 `gh-create-issue` の SubagentStop hook が receipt を書かないことがある。
7. N7 `creation-stage-contract.md` の ADR 置き場が実際と異なる。
8. N8 `karte ingest-review` がレビュー報告書式を厳しく拒否する。
9. N9 同一 dispatch 内の2回目以降の Codex 起動が拒否される。

CP §2 の注にある1b時点の入力不具合3件も母集合へ含める。CP は (a)(b) に個別の判明日を記していないため、日付は「CP §2 注の1b時点（個別日付なし）」とする。(c) は注に記載されたとおり、2026-12-12 のオーナー指摘で判明したものとして記録する。

| ID | 判明日・出典 | 内容と現在の扱い |
|---|---|---|
| B-1 | CP §2 注の1b時点（個別日付なし）。`.ai/agents/creation-stage-contract.md`、`.ai/agents/issue-implementer.md`、`issue_envelope/schema.py` | 設計だけの Issue にも2a TestDesignの `red_evidence` / `ut_tc` と実装者入力契約が要求される工程型の不一致。#895 はオーナー判断で2aを行わない。是正先は対応表へ渡す。 |
| B-2 | CP §2 注の1b時点（個別日付なし）。CP §1.2・§10、`creation-stage-contract.md` の台帳参照契約 | 当初の repo 外移設案では ADR / envelope の台帳参照契約を守れない。現行の「台帳を commit しない間は参照を空にする」方針と補正2点は CP に記録済み。 |
| B-3 | 2026-12-12 のオーナー指摘。CP §1.2・§2 注・§5「WU-R の確認」、`adr/README.md` | ADR に plan / 工程の承認を記録させていた境界誤り。WU-R が同一設計 PR の是正として適用済みであり、解消済みの入力として残す。 |

### as-is 遷移・GAP・文書差分

凍結版を [as-is PFD/GAP](as-is-pfd-gap.md) にバイト同一で複製した。母集合は以下の ID とし、内容の正本は複製版の該当節である。

- 前進 F：`F0`, `Fa`, `F1`, `F1b`, `F2`–`F9`, `F10`, `F10'`, `F11`（PFD §3.1）。
- 手戻り R：`R1`–`R15` と `R5'`（PFD §3.2）。
- 中断・再開 S：`S1`–`S19`（PFD §3.3）。
- 根本原因 RC：`RC1`–`RC14`（PFD §6）。
- GAP：`G1`–`G22`（PFD §6）。
- 文書・コード差分：`D-1`–`D-7` と `D-9`。`D-8` は欠番で、欠落側 `L-1` に移された（PFD §4）。
- 契約欠落：`L-1`–`L-3`（PFD §4.2）。
- 凍結版 §10 の残件：`F-895-PFD-24`〜`F-895-PFD-28`。このうち D 表候補1（S18 の error code / 文書記述）と候補2（UNCLAIMED の claimed 集合）は、CP が指定する追加母集合として G21 の入力に含める。既存の表や図は書き換えない。

PFD §10 は本文の既存記述と矛盾するとき優先する。読み替え記録は次のとおり。

| PFD箇所 | 読み替え・未確認事項 |
|---|---|
| §10.1 / S12 | live の台帳外 agent は `worktree-release --force-uncollected` の対象外で、回復手順が文書にない。主文脈が解消できる孤児 UNCLAIMED と分け、live のものは STOP・報告側として読む。 |
| §10.2 / S18 | issue-fixer の旧 worktree 解放後はローカル ref の tip により通過または `BRANCH_ADOPT_LOCAL_EXISTS` 拒否となりうる。図に無い通過辺と tip 不一致時の拒否辺を追加した母集合として読む。どちらも実測でなく推定。 |
| §10.3 / D候補1 | 旧 worktree が branch を保持した場合のエラーは `BRANCH_ADOPT_ALREADY_CHECKED_OUT` ではなく `BRANCH_ADOPT_LOCAL_EXISTS` と読み替える。gitgate の先行検査と既存 troubleshooting が根拠。 |
| §10.4 / S18 | watcher が clean / push 等の条件で `running` を解放する経路、`stale`・`kept-locked` 等の分岐を読む。watcher が全ケースを解消するとは扱わない。`collect-worktree` による回収不可と `forget → release` による解放可能を区別する。 |
| §10.5 / D候補2 | `.claude/hooks/README.md` の UNCLAIMED 定義が `release_pending` を落とす一方、コードは `running | stopped | release_pending` を claimed とする差分を G21 に加える。docstring の差分とは別扱い。 |

凍結 PFD が本文以外に参照する手元資料（repo へ複製しない。PFD本文は改めない）：

- `tmp/issue-895/investigation-report.md`
- `tmp/issue-895/pfd-gap-review-r1.md`、`pfd-gap-review-r2.md`、`pfd-gap-review-r3.md`、`pfd-gap-review-r4.md`
- `tmp/issue-895/pfd-gap-fix-r1.md`、`pfd-gap-fix-r2.md`、`pfd-gap-fix-r3.md`
- `tmp/issue-895/pfd-gap-freeze-check.md`、`pfd-gap-freeze-fix.md`
- `tmp/issue-895/triage-r2.md`
- `tmp/issue-895/FBK-20261208-broken-gate.toml`

凍結版に明記された未確認範囲も母集合の限界として保持する：実行を伴わない静的調査、S1/S4/R9 等の未実測、`new-branch` の一部挙動、Codex executor と台帳の実行時効果、read-only Codex の遷移、N8 / `ingest-reviewer` / `karte_notify` の詳細、SubagentStart 再発火時、#426 の一次記録、#745 子の本文。#426 は CP §6 のとおり「根拠記録が見つからない」とし、照合済みとはしない。PFD §9「網羅できなかった範囲・未確認」を参照する。

### 関連 Issue の再検索

2026-12-13 に GitHub Issue Search API で `repo:hiratashinnya/review-system "#895" is:issue is:open` を検索した（state=open、返却上限100、結果57件、`incomplete_results=false`）。#895 本体を除く参照候補56件は以下。これは検索ヒット母集団であり、関連 Issue 集合と同義ではない。固定した分類は、手元の作業記録（Issue #895 本文写し `tmp/issue-895/issue-895-body-live-20261211-acrev.md`） §§2-1〜2-4 と凍結 PFD §7.2 を併用する。

`#310`, `#375`, `#409`, `#513`, `#534`, `#559`, `#562`, `#576`, `#578`, `#607`, `#652`, `#662`, `#663`, `#694`, `#699`, `#713`, `#714`, `#721`, `#724`, `#745`, `#750`, `#751`, `#752`, `#753`, `#756`, `#784`, `#785`, `#786`, `#792`, `#793`, `#802`, `#803`, `#810`, `#823`, `#824`, `#825`, `#826`, `#832`, `#838`, `#839`, `#840`, `#848`, `#857`, `#858`, `#863`, `#868`, `#869`, `#873`, `#875`, `#885`, `#893`, `#894`, `#896`, `#897`, `#898`, `#899`。

本文写しの区分は次のとおり固定した（重複分類あり）。

- 中核 §2-1：`#875`, `#662`, `#559`, `#896`, `#868`, `#897`, `#409`, `#810`, `#793`, `#885`, `#663`, `#714`。
- 設計後の書き直し §2-2：`#752`, `#753`, `#792`, `#713`, `#513`。
- 周辺 §2-3：`#694`, `#893`, `#803`, `#873`, `#310`, `#857`, `#863`, `#826`, `#784`, `#562`, `#894`, `#721`, `#750`, `#751`, `#756`, `#823`, `#825`, `#785`, `#832`, `#786`, `#824`, `#724`, `#576`, `#578`, `#699`, `#838`, `#839`, `#840`。
- 検証だけ §2-4：`#652`, `#802`, `#848`。設計復元：`#838`, `#839`, `#840`。
- 対象外隣接 §2-4：`#534`, `#565`, `#833`, `#871`, `#874`, `#869`, `#841`, `#842`, `#835`, PR `#888`, `#368`, `#370`, `#376`, `#521`, `#891`, `#831`, `#607`, `#543`, `#703`, `#330`, `#375`, `#691`, `#745`。
- tracking / dependency：`#858` は中核 tree の親・AC2 記録経路、`#898` は完了追跡として参照される。再検索候補から落とさず、§2-1〜2-4 の実装対象分類と区別する。
- 新規の照合候補 `#899` は open で、上記検索候補に含まれる。本文は「#895 の設計文書の中身と置き場の再決定」を明示的に out of scope としている。よって #895 の `issue_pipeline/` 選定を再判断せず、文書移設規則を扱う隣接候補として境界だけを記録する（[Issue #899](https://github.com/hiratashinnya/review-system/issues/899)）。

#### 関連 Issue の owner-judgment AC 入力

以下は関連 Issue 本文が owner 判断を求める入力として記録したもの。#895 が決めるか関連 Issue が決めるかは、下の OD-A 素材4件を除き、本書で判断しない。

| Issue | 判断を求めている内容（入力） |
|---|---|
| #409 | AgentRun の適用範囲・所有主体、session interruption 後の再開。 |
| #513 | 一回 deny の先に持続的 STOP を要求する範囲。 |
| #663 | ST/IT-TC の担当 role / phase。 |
| #793 | review envelope・報告書式の方式。 |
| #803 | PR コメント投稿責務と投稿経路。OD-A に送る。 |
| #810 | reviewer handoff / retry 時の経路・差分条件。 |
| #826 | gitgate / issue_start verb の actor・target・OID 束縛の目的。OD-A に送る。 |
| #857 | reviewer 原本・triager 原本の binding 目的。OD-A に送る。 |
| #868 | 再開時に worktree を保持・再作成する扱いと検知・拒否。 |
| #784 | review 原本・triager 原本の binding 目的。OD-A に送る。 |
| #885 | stacked 初回 ac-designer の入口。 |
| #426 | 凍結 PFD はローカル ref tip 不一致の拒否を defense-in-depth と記すが、#426 本文の一次理由は未確認。照合済みと扱わない。 |

#### 中核 Issue の「#895 が決める」入力

Issue 本文写し §2-1 の各行に明記された設計判断候補を、対応表の母集合に登録する。ここでは候補や方式を選ばない。

| Issue | 本文が #895 の設計へ送った判断候補 |
|---|---|
| #875 | 工程完了条件、証跡の正本・形、回収失敗 / 削除未了時に後工程を止めるか、#409 との分担。回収機構と失敗時に成功証跡を出さない条件は #875 側に残す。 |
| #662 | 継続・是正・反復・差し戻し・再開・失敗後 dispatch の方式、latest owner、失敗 entry、再開可否、1a 再著作範囲。N1〜N3 と #694 項目1・3を集約。 |
| #559 | 残留検査入口と生存証拠。#354 の対象限定化、古い作業面を対象にしない負例、対象不明 dispatch の扱いは制約。#694 項目11(c)(d) の観測が同一経路かは対応表で判定。 |
| #896 | 台帳の最小記録形と #409 との分担。 |
| #868 | 再開時の作業場所、worktree の保持 / 再作成、検知・拒否の案と再開可否。 |
| #897 | 実機検証の対象（#895 設計と #898 通し確認の割当てに追従）。 |
| #409 | AgentRun を採る範囲、記録・状態・close gate・正本の分担。 |
| #810 | handoff 書込先の判定、受け渡し手段、karte binding、Write 検査の排他（F-375-57 / F-375-62）。 |
| #793 | review envelope・報告書式の正本と方式。#792(3)、F-375-53、N8 を集約。 |
| #885 | stacked 初回 ac-designer の入口方式。 |
| #663 | ST / IT-TC の担当方式。 |
| #714 | SubagentStop の保留、停止ゲートの条件、設計で書き換える面の記述。 |

#### #694 の分担移管入力

Issue 本文写し §2-3 と CP §2 の対象整理を出典にし、#694 の番号付き項目を移管先別に固定する。ここでは判断を追加しない。

| #694 項目 | 本文で記録された移管・残置先 |
|---|---|
| 1・3 | #662 へ集約。 |
| 2 | 既決のため #662 へ。 |
| 4・5・7 と 10 の起動の仕組み | #893 が所有する起動方式。#895 は制約として守る。 |
| 10 の工程ゲート異常時方針 | #895 の設計範囲。 |
| 6・8・9・11 | #694 に残る（項目11(c)(d) の経路対応だけは #559 の母集合で照合する）。 |

### 関連 Issue の決定と安全・信頼境界

次の owner-confirmed constraints を設計の入力として固定する。説明の根拠は Issue 本文写し §3、凍結 PFD §5.2、各 Issue 本文・コメントおよび CP §1.1/§4 である。

- `FBK-20261017`：工程 role ごとの専用 worktree を使い、前進時は同一 branch を継承する。
- #829：上限の逐語を伴う STOP のみ、同 role を owner 再判断なしで再 dispatch する。品質・推論予算の降格を許さない。
- #859 AC9：台帳最小化と生存判定に lock を使わない。
- #354 / #559 の owner 判断：残留中に reviewer が古い worktree を掴まない。対象 branch が特定できない dispatch は検査し、無関係と証明できない残留では止める。全 dispatch 一律拒否を制約としない。
- #662 AC3：latest owner が `released`・回収済みでない継承の拒否を維持する。
- #858：#755 AC3 の廃止、#745 C01 の緩和、#755 AC1・2 の比較テストを #896 へ移すこと、「残す関数は一致・撤去 / 変更関数は対応表」、1 Issue＝1 PR と native 順は確定入力。tree の構成は AC2 の変更前後記録・実反映経路なしに変えない。
- #517 / #519：write / read-only role は Task/Agent を発行できない。frontmatter の `tools` 記載を防御層として数えない。
- `codex_worktree_exec/source_snapshot.py`：未承認 source 差分・未追跡 source を拒否する。N9 を理由にこの拒否を緩める判断は owner に残る。
- `.ai/skills/issue-pipeline/SKILL.md`：是正当事者は `karte ingest-review` 等を行わない。
- `FBK-20261110`：AC は1 PR で満たし、大きい Issue は着手時に分割する。
- `FBK-20261208`：壊れた gate は元 role の契約に従う general-purpose 代行を許す。著作・独立レビュー・是正は別文脈とし、binding / karte activate / 署名を代行の儀式として追加しない。
- 起点判断 `FBK-20261208-issue-pipelineは全面再設計してから直す` と `FBK-20261209-関連issueは再設計に沿うよう改訂統合する` は、AC1 / AC10 の根拠として入力に残す。
- 設計制約：profile pin (D1)、D5 cwd 一致、project trust、read-only profile、AI merge 禁止、独立レビューと owner 承認を省略しない、使用中 worktree を奪わない、collect/release を迂回しない。

## OD-A オーナーへの取り次ぎ素材（判断しない）

選択肢は「工程の決め事か、安全・信頼・外部影響の決め事か」を確かめる形にする。次の各項目について、何が実目的かは owner に確認する。本書は決定せず、推奨は責務境界を分けて扱うことである。

| 関連 Issue / owner prompt | 選択肢 | 理由付き推奨（判断は owner） |
|---|---|---|
| #803 P2：PR コメントの投稿経路・責務 | A. 投稿する role / 工程順 / handoff の責務が主目的なら #895 が決める。B. GitHub への投稿権限・外部影響の制限が主目的なら #803 が決める。C. 両方なら工程責務と権限条件へ分ける。 | C（目的に応じて分ける）を推奨する。工程の role 分担は #895 の Scope 3、安全な投稿権限と外部影響は関連 Issue の所有範囲という CP の境界を保てる。どの目的かは owner に問う。 |
| #857 AC：reviewer 原本 / triager 原本の束縛 | A. 改ざん防止・trusted provenance が主目的なら #857 が決める。B. どの工程で何を記録し、どう受け渡すかが主目的なら #895 が決める。C. 両方なら安全条件と工程の受理順を分ける。 | C を推奨する。信頼できる原本の条件を工程フローの決定と混ぜず、片方の owner が他方の責務を先取りしないため。実目的は未決。 |
| #826 Scope / AC1：gitgate・issue_start verb の actor / target / OID binding | A. trusted actor/target/OID を安全境界として強制するのが主目的なら #826 が決める。B. どの phase / role が verb を使うかの工程分担が主目的なら #895 が決める。C. 両方なら binding invariant と利用 role の割当を分ける。 | C を推奨する。安全な束縛条件は #826、工程上の呼出し責務は #895 という区分が CP の Scope 3 と両立する。実目的は未決。 |
| #784 AC：review artifact と triager の binding | A. 原本の改ざん耐性・provenance が主目的なら #784 が決める。B. triage の開始条件、失敗後の戻り先、phase gate の役割が主目的なら #895 が決める。C. 両方なら artifact safety と workflow transition を分ける。 | C を推奨する。同一の binding が安全属性と工程記録の両方を担うときも、決定の owner と対応表の行を目的別に分離できる。実目的は未決。 |

## P2' PoC 結果の登録

入力は手元の作業記録（`tmp/issue-895/poc-result.md`）の結果である。2026-12-13 に Claude Code 2.1.339 で4回実施。再実施せず、scratch や実験コードは設計 PR へ含めない。

| 主要項目 | 既実施結果 | WU-B へ渡す条件・限界（この段では設計しない） |
|---|---|---|
| 役割起動・tools制限 | 条件付きで通過。`StructuredOutput` を tools に含め、untrusted worktree で無視された project `permissions.allow` に代えて CLI `--allowedTools` を使う必要がある。 | 起動構成の条件として参照する。frontmatter の `permissionMode` / `skills` / `isolation` は未確認。 |
| settings hook | 通過。SessionStart / PreToolUse が発火し、`agent_type` と deny が観測された。 | hook 痕跡を結果受理の入力とする。`--bare` で実際に hook が外れるかは未実施。 |
| structured output | 条件付きで通過。`StructuredOutput` がないと `structured_output` 欄がないまま `success` / exit 0 になった。 | 成功 exit だけを十分な結果とみなさず、欄の存在と schema 適合が必要という既存 PoC 条件を渡す。長い agentic run では未確認。 |
| 主文脈の直接 dispatch 拒否 | 層の組合せで通過。`Agent(role)` / `Bash(claude *)` は拒否されたが `bash -c` は permission rule を迂回した。 | 既存 `agent-command-gate.sh` との併用に加え、オーケストレーター自身が起動した run の記録を持つ成果物だけを受理する。これは WU-B へ渡す受理条件であり、実装方式はここで定めない。迂回全般を試した結果ではない。 |

未実施 / 未確認：P5 別 cwd からの `--resume`、P6 上限の機械判別、P7 切り離し起動・停止、P10 Codex executor、frontmatter の `permissionMode`・`skills`・`isolation`、`--bare` による hook 脱落の実挙動、長時間 run、P9 の課金計測。P6 では `rate_limit_event` を1件見たが内容未読で、上限到達を実証した結果ではない。P9 は購読枠利用の owner 許可に従い追加課金を再確認していない。これらを確認済みと表現しない。

## Codex worktree executor の経路確認

確認対象は `codex_worktree_exec` の issue-implementer 経路である。確認した根拠：`codex_worktree_exec/README.md`、`cli.py::_launch`、`invocation.py`、`source_snapshot.py`、`untracked_policy.py`、`.codex/config.toml`、`tests/unit/test_codex_worktree_exec_binding.py`、`tests/unit/test_codex_worktree_exec_profile.py`、`tests/unit/test_codex_source_snapshot.py`。

- README は issue-implementer を write role とし、呼出元の linked worktree で `codex exec -C <worktree>` を起動すると記す。
- `cli.py::_launch` は caller の linked worktree 照合 → origin/main profile pin → main checkout trust → artifact / source snapshot 検査 → prompt/output path 検査 → `run_codex(..., cwd=worktree)` の順で進む。
- issue-implementer profile は `:workspace` を継承し、network を無効化し、credential / ssh / gh config の読取を deny する。前置きは依頼範囲の編集・テストだけを許し、network・commit/push・branch 操作・PR を禁止する。
- `source_snapshot.py` は caller が承認した path と SHA の集合外にある source 差分を拒否し、`untracked_policy.py` は未承認の untracked source を拒否する。指定テストは自分の linked worktree の受理、main / 別 worktree の拒否、origin/main と一致しない profile の拒否を検査している。
- 実装経路に `issue_start.worktree_ledger` または `feedback_ledger` の ledger writer 呼出しは見つからない。`compiled_cache.py` は `feedback_ledger.paths` の安全な committed-source 読取りを使うが、feedback ledger への書込み経路ではない。
- **範囲の結論**：wrapper が起動対象とする作業面は caller 自身の linked worktree。profile が `:workspace` を継承し、ledger path への個別 deny は確認できないため、その worktree 内に置かれたファイルは Codex の許可範囲に含まれうる。よって「台帳へは到達できない」「あらゆる実行時書込みを OS 層で隔離する」とは主張しない。直接 ledger write を行うコード経路が無いこと、事前の binding / snapshot 検査、広い workspace permission を区別して登録した。P10 の Codex PoC は未実施。

## as-is 永続化・同一性

`issue_pipeline/as-is-pfd-gap.md` は `tmp/issue-895/pfd-gap.md` を内容・見出し・参照を変えずに複製した。CP が指定する基準 SHA-256 は `1946e344e9d01b6ea8e23948b9b31d31cc0028277574a52fb275fcd0e6ab834d`。本書は副本を別に作らず、この永続化版自体を比較対象とする。凍結版にある参照切れや未確認項目は上記の読み替え記録で可視化し、凍結版は直さない。

## 規約の最小更新

`issue_pipeline/` はどちらの system にも含有されない汎用開発ハーネスの設計文書・ADR・工程 artifact の置き場として、`.claude/rules/02-decision-process.md`「起票先はプロジェクト区分で決める」の汎用開発ハーネス列挙へ追加する。配送用写し `.claude/hooks/governance-directives.md` は本文を変えず、`synced-from` marker だけを更新する。

## 類似箇所・副作用の点検記録

- `.claude/rules/02-decision-process.md` の判定表全体で `issue_pipeline/` の追加先と分類名を確認した。
- `.claude/hooks/governance-directives.md` 項7・項9には汎用 `issue-pipeline` 系の要約と、規約追従の宣言がある。正本の分類は本規則で引けるため項本文は変えず、marker のみ追従させる。
- `.claude/rules/04-test-data.md`・`.claude/rules/07-project-structure.md`、`.ai/skills/architecture-recovery/SKILL.md`、`.ai/rationale/gitgate-adopt.md`、`gitgate-worktree-safety.md`、`governance-directives.md`、`CLAUDE.md` / `AGENTS.md` / `.ai` / `.claude` / `.codex` / `.agents` / `.github` / `tests` を `issue_pipeline`・汎用ハーネス分類で検索した。置き場名を列挙する別規約は判定表以外に無く、04 / 07 の相互参照、architecture-recovery の規範リンク、rationale の既存分類理由、項9要約は分類ルールを参照する記述なので本文変更不要とした。
- `tests/unit/test_governance_sync.py` は正本集合の連結 hash、marker、generic harness 分類表の既存項目を検査する。規則変更後に同期 marker を更新し、同テストを実行する。テスト自体は変更しない。
- `maintainability_lint` は Python 実装のある root directory を対象とし、`issue_pipeline/` は文書のみ。`asset_parity` の対象 tree（`.claude` / `.github` / `.codex` / `.agents`）でもない。`issue_envelope` と `adr` の索引は root 全体から成果物を探索するため、置き場追加に伴う変更はない。
- 保護対象 `.ai/feedback/ledger/*.toml`、`audit/2026-09-21-pipeline-redesign/README.md`、`feedback_ledger/migration_allowlist.json` は読み書き対象から除外し、既存差分を保持する。VD・CP・Issue AC は変更しない。
