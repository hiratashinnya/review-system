# Issue #607 工程1b（ChangePlan）の改訂経緯

## 位置づけ

- 本ファイルは、2026-12-04 のオーナー承認による最小化改訂で計画書から取り除いた経緯を、改訂前の文のまま残す。
- 決定の正本ではない。決定は ST-TD-607・ST-TC-607・ADR（adr_refs）と、オーナー判断の台帳（FBK）が正本である。
- 改訂前の全文は commit 083d0a7d に残る（change_plan/CP-607.toml・agy_delegate/change_plan/CP-607.toml・verification_design/VD-607.toml）。本ファイルに写していない改訂前の本文（selected_solution の P1〜P8 と WU-2〜WU-6 の詳細、operational_verification の全文、interfaces・invariants・failure_behavior の詳細）も同じ commit に残る。
- 以下の各項目は、改訂前の文を逐語で写したものである。

## 1. 親 CP（CP-607）の verification から取り除いた項目（改訂前・逐語）

r10（オーナー判断 2026-12-02。gate 迂回。r2〜r9 と同じ方法）: 前回審査の (a)〜(g) を一度の書き直しで解消するため、試験手順（operational_verification）を全面的に書き直した。(a) 古い H_10 の結果は、判定規則を一つに統一し、§1.3 の 3 (b) を理由に判定から外して TR には残す（古い結果を合格に数えない規則と、残す規則の食い違いを解消）。(b) 一度の失敗で TC を永久に不合格にする規則を外し、設計書（§1.3・§1.4）どおり、原因を取り除いて再実行し、設計書の定める最新の有効な試行で判定する。設計書が「やり直しで合格に置き換えない」と定める不合格（§1.3 の 3 (c-2)、10-1 の台帳以外の理由による deny）だけは置き換えない。(c) 作業場所の照合の基準を worktrees.tsv から外し、PR の commit 列（gh pr view --json commits）に依る。W は照合から明示的に除く。(d) (b) の柱書に、(b) の中のどの停止点でも TR の I の path を commit・push し、(c) の detach と (d) の確認を済ませてから報告すると一度に書いた。(e) W を除く理由は、journal を持たず、checkout は運用上 H_10 の OID と一致しうるため、とした（ADR のとおり H_10 に合わせるとは書かない）。(f) 停止後のやり直しの起点として、07-3 からやり直す条件（07-3 から24時間を過ぎた、generator source の変化、G の意図的な変更 (c-1)）を 8a に明記した。(g) 11-3 の C の是正で issue-fixer を使う前に、食い違いを karte の finding として台帳に入れ、処置方針 fix-here を主文脈が決定として記録する手順を、(b-3) の停止経路に明記した。検証設計（VD・ST-TD・ST-TC）・AC・work unit・invariants・ADR 参照・子 CP は変えていない。unresolved_owner_decisions は空のまま、status は ready のまま。

r11（オーナー判断 FBK-20261202・FBK-20261203・FBK-20261203（食い違い）。gate 迂回・r2〜r10 と同じ方法。主文脈が迂回の事実を handoff と #607 に記録する）: r10 の指摘 F-607-55〜62 を解消した。(55) 手順7・8 で止まったときの記録経路を、手順8 の H_10 のセッション内の書込み禁止として限定し、手順8 は (a)・(b-2)・(b-4)・(c)・(d) を、手順7 は (b-1)・(b-3) を省いて行うと書いた。(56) (ii) の柱書に (iii) の不合格は (イ)・(b-3)(5) で外さないと明記した。(57) 設計書が定めない一般の失敗は再実行せず不合格とし、(ウ) と (iv) の再実行の規則を削った（FBK-20261203）。(58) owner_decisions と判定原則に FBK-20261202（経緯）と FBK-20261203（現行）の ID を書いた。(59) (c-2) を ST-TD-607 §1.3 の 3 (c-2) の定義どおりに戻した。(60) 8a(ii) を、08-1 で G を変え終えた後に止まった場合だけ 08-1 を省き、G を変える前は 08-1 から再開して既存の B を確かめて使うと改めた。(61) 8a(i)(α) を、09-2 か 10-1 を行う時点で24時間を過ぎている場合に限り、pending の明示再校正（ST-TC-607-07-2 (d)）を列挙に加えた。(62) 11-3 の食い違いは pr-reviewer に照合させ、issue-pipeline SKILL.md ②-c の手順1〜4（activate・ingest-reviewer・decide）で台帳に入れると書き、「G と C の是正」を「試験の食い違いの是正」に直した。子 CP の failure_behavior の not_started の再実行の文言を (A) に合わせた。検証設計（VD・ST-TD・ST-TC）・AC・work unit・invariants・ADR 参照は変えていない。unresolved_owner_decisions は空のまま、status は ready のまま。

r12（オーナー判断 FBK-20261204・FBK-20261203・FBK-20261202。gate 迂回・r2〜r11 と同じ方法。主文脈が迂回の事実を handoff と #607 に記録する）: r11 の指摘 F-607-63〜68 と後始末の通読に基づき、計画書を設計書（ST-TD-607・ST-TC-607・docs/methods/agy-runtime-cohort-628.md）の範囲に収めた。(1) pending の明示再校正による 07-3 の再実行を削り、pending は不合格として止めると改めた（手順 7・8a(i)・9(b-2)(ii)・子 CP の failure_behavior）。(2) not_started のうち §1.4 の E の前提の崩れによるものだけ未判定とし 8a(ii) で再開する。判別の reason 値は既存の文書に定めが無いので新しい値を作らず、判別できない not_started は不合格とした（8a の冒頭）。(3) 8a(ii) の既存 B の再利用の記述を削った。G を変える前に止まった場合は §1.3 の 3 (c-1) の範囲外なので書かず、止めて報告する。(4) 申告記録は §1.6 P7 のとおり、08-1 の再確認と同じ機会に得た現在の申告を 07-3 が束縛すると書き、前の記録の保全や時刻付きの名前の規則は書かなかった。(5) 手順 8 の停止経路を (a)・(b-1)・(b-2)・(b-4)・(c)・(d) とし、手順 7 の (b-1) を省く記述と矛盾しないようにした。(6) owner_decisions から置き換え済みの FBK-20261202 を外し、FBK-20261204 を加えた（子は FBK-20261203 と FBK-20261204）。(7) 11-3 の前回の不合格を C の変更後に判定から外すかは設計書に定めが無いので規則を作らず、unresolved_owner_decisions に1件の未決として記録し、status を stop にした。あわせて、9(b-2)(iv) に 11-3 の扱いが未決である旨を注記し、設計書に無い「2b を2回以上重ねない」の文を手順 5 から削った。検証設計（VD・ST-TD・ST-TC）・AC・work unit・invariants・ADR 参照は変えていない。

r13（オーナー判断 FBK-20261204「設計書に無い規則は計画書に書かない」。gate 迂回・r2〜r12 と同じ方法。主文脈が迂回の事実を handoff と #607 に記録する）: 設計書（ST-TD-607・ST-TC-607）に定めの無い計画上の仕組みを削った。(a) tmp/_journal/issue-607-10/ の回の番号と回ごとの置き場、worktrees.tsv と、その追記・照合を削り、10-* の記録は設計書の語で tmp/ の記録（ST-TD-607-10 の前提 1）とし、O_a の後に TR へ写すと書いた。(b) 9(b-1) の PR commit 列との照合を削った。判定に使う H_10 が PR の head であることは §1.3.1 と §1.1 の H' のとおり、9(b-2) の判定規則で残した。(c) 9(b-2)(v) の試行識別（時刻による識別）を削った。(d) 1b-records の細則（追記のみ・固定の置き場）を削り、WU-4・WU-5 の記録は tmp/ の記録から TR へ写すとだけ書いた。(e) 上の削除に伴い、手順 6〜9、8a、interfaces の参照と停止経路を揃えた。残した規則（§1.3 の 2・3・3 (b)、§1.4、10-* の除外、11-3・08-7 の順序）は変えていない。not_started の判別に使う reason の値は未決（f）として記録し、値を作らなかった。11-3 の前回の不合格は未決のまま残した。検証設計（VD・ST-TD・ST-TC）・AC・work unit・invariants・ADR 参照・子 CP は変えていない。status は stop のまま。

r3（F-607-29・30・31）: 手順9の経路 A の verb を gitgate のソースで確認した。adopt-branch は cli.py の分岐・adopt.py・adopt_parse.py・adopt_checkout.py（git switch --create）、add・commit・push・fetch は cli_argv_basic.py（push は引数を取らず git push -u origin HEAD）。detach の verb は gitgate に無いため、手順9(c) は既存の生 git 手順（SKILL.md:94）を主文脈が行う形として残し、verb としては未確認と明記した。unresolved_owner_decisions は空のまま、status は ready。

r4（F-607-33）: 手順8と手順9で TR を書く作業ツリーと adopt する作業面が一意になるよう文言を直した。手順8の H_10 の作業ツリーは途中記録を `tmp/_journal/issue-607-10/`（Git 管理外）にだけ置き、TR・ログは書かない。TR とログを書いて commit するのは手順9の主文脈の linked 作業面（adopt-branch 後）だけで、手順9(b) が唯一の TR の Git 管理下への書込みである。AC・WU・invariants・ADR 参照は変えていない。

r5（F-607-34・35）: 10-* の途中記録を回ごとに分けた。置き場は作業ツリーごとの tmp/_journal/issue-607-10/<回の番号>/ で、回は 1 から連番に振り、やり直しでも前の回を上書き・削除しない。手順 9(b) は全作業ツリーの全回（未判定を含む）を、どの作業ツリーの何回目かを明記して回の順に TR へ写す。作業ツリーを作り直して旧い方を捨てるときは、9(b) の転記が終わるまで旧い journal を消さない。F-607-35 は手順 8 の文を言い換え、手順 8 では TR・ログを Git 管理下に書かず、書くのは手順 9(b) の主文脈の linked 作業面だけと明記した。VD の文言・AC・WU・invariants・ADR 参照は変えていない。

r6（F-607-34 の残差・F-607-36）: F-607-34 の残差として、H_10 の作業ツリーの一覧と作成順の記録元を定めた。手順 8 で作業ツリーを作るたびに、path・作成時の UTC 時刻・H_10 の OID を主文脈の linked 作業面の tmp/_journal/issue-607-10/worktrees.tsv に追記する（追記のみ）。手順 9(b) はこの一覧から作業ツリーを作成順に列挙し、各作業ツリーの journal を全て TR に写し、TR に一覧（path は <user> に置換）と各作業ツリーの回数を載せる。F-607-36 として、WU-4・WU-5 の実機記録の保持先を主文脈の linked 作業面の tmp/_journal/issue-607-1b-records/（追記のみ）と定めた。手順 6・7 と K・R の「TR に記録する」はこの置き場への記録と、手順 9(b) での TR への転記を意味する。9(b) の転記元に、この置き場と 10-* の journal の両方を挙げた。AC・work unit の ac_refs・invariants・VD の文言・ADR 参照・F-607-22〜35 の是正箇所は変えていない。unresolved_owner_decisions は空のまま、status は ready のまま。

r7（F-607-37〜40）: F-607-37 は、10-1 の直前の K と R の記録先を H_10 の作業ツリーの途中記録だけに定め、WU-4・WU-5 の 1b-records の対象から外した（手順 8 の K と R の段落、WU-4・WU-5 の実機記録の項、interfaces の記録の項）。F-607-38 は、08-7 と 11-3 の記録を H_10 の途中記録に、H_10 直前の参照確認の結果を 1b-records に置くと定め、9(b) の転記元（1）（2）に両方を明記した。F-607-39 は、9(b) で判定に使う回と H_10 の OID を指定し、ほかの回は判定に使わない理由付きで TR に記すと定めた。F-607-40 は、worktrees.tsv の作業面か journal が無い・読めないときの欠落記録と、10-* を合格にせずオーナーへ報告して止める扱いを 9(b) に加えた。gate 迂回（オーナー判断 2026-12-02、r2〜r6 と同じ方法）で改訂した。AC・work unit・invariants・VD・ST・ADR・台帳・子 CP は変えていない。unresolved_owner_decisions は空のまま、status は ready のまま。

r8（F-607-40〜42。gate 迂回・オーナー判断 2026-12-02、r2〜r7 と同じ方法）: F-607-41 は、9(b) の判定の規則を ST-TD-607 §1.4 と §1.3 の 3 の定めに合わせた。不合格と判定した回は後の回があっても判定から外さず、TR に不合格のまま残す。判定から外してよいのは未判定の回（理由：未判定）と、§1.3 の 3 (a)(b)(e) が古い結果を合格に数えないと定める合格の回だけ（理由：その定め）で、外した回も TR に理由とともに残す。F-607-42 は、11-3 を H_10 のセッションから外し、9(b) で TR に 09-*・10-* の結果を書いた後、commit の前に、同じ linked 作業面で行う順に直した。11-3 の比較結果と 08-7 の結果は TR に書き、TR の commit と同じ1回の commit に入れる（別 commit を作らない）。順序は ST-TD-607 §1.3 の 2 の 8・9 のまま変えず、場所と時点だけを変えた。11-3・08-7 の記録先から H_10 の途中記録を外した（F-607-38 の r7 の記述を改めた）。F-607-40 の残差として、9(b) の前に worktrees.tsv と git worktree list（H_10 の OID で detached のもの）を双方向に照合し、欠落は TR に記録して 10-* を合格とせず止める。AC・work unit の ac_refs・invariants・VD（ST-TD・ST-TC・ST-TR を含む）・ADR 参照・子 CP は変えていない。unresolved_owner_decisions は空のまま、status は ready のまま。

r9（F-607-43〜47。gate 迂回・オーナー判断 2026-12-02、r2〜r8 と同じ方法）: F-607-43 は、9(b) の照合の対象を、worktrees.tsv の OID 列に現れるいずれかの OID で detached になっている作業場所（W・主文脈の linked 作業面・primary checkout を除く）に改め、古い H_10 の作業場所も対象に入るようにした。W を除く理由は (b-1) に書いた。F-607-44 は、11-3 で C の変更が要ると分かったときの停止経路を、TR の書込みを I の path だけで commit・push し、detach し、C を是正し、新しい H_10 からやり直す順に書き換えた（未 commit のまま残す案は、adopt-branch が fail-close するため採らない）。F-607-45 は、照合を (b-1) として転記の前（(b) の冒頭）へ移し、11-3・08-7 と commit・push の段落を (b-3)・(b-4) として (b) の下に番号を付けて並べた。F-607-46 は、WU-5 の試行（07-3・08-3・08-4・09-1・09-2 のやり直しを含む）にも (b-2) の (i)〜(iv) と同じ規則を、記録時刻を試行の識別として適用する (v) を加えた。F-607-47 は、H' の定義を ST-TD-607 §1.1 に合わせ、commit は H' の候補で、merge 判定の時点の head を H' とすると書いた。検証設計（VD・ST-TD・ST-TC）・AC・work unit・invariants・ADR 参照は変えていない。unresolved_owner_decisions は空のまま、status は ready のまま。

審査指摘の吸収: F-607-22 は P2 と operational_verification の O_s・O_b・O_a の規則、F-607-23 は P3（C 側）と参照の確認、F-607-24 は .claude/rules・.ai/guidance/common.md を変えないこと（VD の scope と一致）、F-607-25 は generator source を 07-3 の前に確定する順序、F-607-26 は 10-* を PR の後段に置き H_10 の後の C の変更の扱いを決めたこと、で扱う。

## 2. 観察事項（改訂前の verification から移した。いずれも解消していない）

観察: ADR の置き場。ST-TD-607 §1.7 の 1 と ST-TC-607-08-6 は ADR を agy_delegate/adr/607-<slug>.toml に置くと書くが、adr/store.py の load は file 名と id（ADR-<YYYYMMDD>-<slug>）の一致を要し、issue_envelope の索引は adr という名の全 directory を読むので、その名では置けない。本 CP の ADR は agy_delegate/adr/ に id の名で置いた（[[source]] の issue は 607）。VD の記述を改めるかは主文脈が判断する。

観察: DD-AGY-628（docs/methods/agy-runtime-cohort-628.md:20）は明示再校正だけが pending marker を処置すると書くが、cohort_publication.publish_calibrated_cohort は marker を O_EXCL で作るので、marker が残ると以後の発行は marker_create で not_started になり、処置の経路が現行コードに無い。WU-1 の publish --clear-pending で扱う。

観察: 主文脈は .claude/settings.json の permissions.deny で python3 -c を使えないので、07-3・08-3・08-4・08-7 の比較と、TR に記録する generator source の hash には repo の CLI が要る。WU-1 の expected-global・check-global・source-fingerprint で扱う。

## 3. 親 CP の stop_reason（改訂前・逐語）

未決の unresolved_owner_decisions が2件あるため、status を stop とし、ready にしない（11-3 の前回の不合格の扱いと、not_started の判別に使う reason の値。r13）。

（改訂後は「。r13」を取り、「（11-3 の前回の不合格の扱いと、not_started の判別に使う reason の値）。」とした。）

## 4. 子 CP（CP-607-agy-delegate）の verification から取り除いた項目（改訂前・逐語）

r12（オーナー判断 FBK-20261204。gate 迂回・r2〜r11 と同じ方法）: failure_behavior の not_started と pending の文を親 CP の operational_verification 8a に合わせ、pending の明示再校正を試験の再実行から外した。owner_decisions に FBK-20261203 と FBK-20261204 を加えた。WU-1 の範囲と interfaces は変えていない。

## 5. 子 CP の failure_behavior（改訂前・逐語）

publish:
- 引数・申告記録・S・X の検査に失敗したら、何も起動せず、固定の理由と終了コード 1 で終わる。
- 既存の pending marker があり --clear-pending が無ければ、発行せず固定の理由（pending marker の存在）と終了コード 1 で終わる。
- 観測が1つでも偽か取れない、generator source が途中で変わった（cohort_generator_mismatch）、binding・files が baseline と変わった、G が受理条件を満たさない、のどれでも proof と index を作らず、固定の理由と終了コード 1 で終わる。
- publication の結果が not_started なら marker は無い。E の前提の崩れによるものは未判定とし、それ以外は不合格とする（判別は親 CP（CP-607）の operational_verification 8a の定めに従う。FBK-20261203-設計書が定めない一般の失敗は再実行しない）。pending なら marker が残り、通常 run は agy を起動しない（IT-TC-607-AD-02-2）。pending は不合格として止める（FBK-20261204-設計書に無い規則は計画書に書かない）。--clear-pending は、手順文書が定める明示再校正の操作（ST-TC-607-07-2 (d)）として残すが、試験の再実行には使わない。
- committed で durability_confirmed が false なら、警告を stdout の JSON と stderr の固定文で示し、終了コードは 0 とする（DD-AGY-628 の commit 後の durability 警告）。
write-template: S が既にある、または W が不正なら、書かずに固定の理由と終了コード 1 で終わる。
expected-global・check-global・source-fingerprint: 読取りや strict JSON の解釈に失敗したら、部分的な結果を出さず、固定の理由と終了コード 1 で終わる。
例外は入口で固定の理由に写し、Traceback を出さない。想定外の例外も固定の理由にして終了コード 1 とする。理由の一覧は agy_delegate/README.md の校正手順の節（WU-2）に書く。

## 6. VD-607 の経緯の括弧書き（除去前・逐語）

AC-10 の該当部分: C は不活性 path の一覧 I（agy_delegate/verify/・agy_delegate/adr/・docs/methods/・.ai/rationale/・tests/ の接頭辞）に入らない全 path（r7。除外リスト型）。

AC-11 の該当部分: （AC 文言は変えない。README:36 と cohort-628:59 は「恒久設定変更 0」を述べる現行手順で、r4 で ST-TC-607-11-6 に加えた）。
