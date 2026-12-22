# UT-TD-607-managed の経緯

Issue #607 の work unit **WU-607-managed** の単体テスト設計 [UT-TD-607-managed](UT-TD-607-managed.md)（工程2a）について、2a 審査の round ごとの著作の担当・是正・測定・洗い出しの経緯を記録する。2b 審査の指摘の是正は、round 45 が 10.、round 46・47 が 11.、round 48 が 12.、round 49 が 13.。

- 位置付け: `.claude/rules/01-principles.md`「PR8「消さない」の適用範囲」の区分1（何をなぜしたかの記録）。現在の試験・入力・測定の事実（区分2）は UT-TD の本文が正本で、この file と食い違えば本文が正しい。
- 移した時点: round 43 の是正（2a 審査 round 43 の指摘 F-607-109・110 の是正）で、UT-TD（fb6a7fc7 の版）の本文と TestDesign の verification から round ごとの経緯を移した。見出しの行番号は fb6a7fc7 の UT-TD のもの。
- 文言: 元の文言を変えずに写した（写した節の中の見出しだけを1段下げた）。例外は F-607-109・110 で誤りと分かった記述で、写した先で正しい記録に直し、その箇所に「［訂正（round 43、…）］」か「［補記（round 43、…）］」と書いた（一覧は 7.）。写した文中の「上の段落」「この表」「(1)」などは元の UT-TD の中の位置を指す。
- round の番号は 2a 審査の round。「round N の是正」はその審査の指摘を直した commit を指す。作業ツリー外の道具の置き場（`/tmp/claude-1000/-home-hiras-ws-claude-review-system/1fab2f31-0aab-41de-a793-abf90537b06f/scratchpad/` の `r36/`・`r37c/`・`r38/`・`r38base/`・`r39c/`〜`r43c/`）も同じ番号を使う。各 round が測った変異の範囲は 8. の表にまとめた。

## 1. 著作の担当（UT-TD 冒頭の「著作」の箇条。fb6a7fc7 の :12〜:46）

- 著作: 2a 審査 round 29 の指摘（F-607-62〜65・67〜72）の是正は、test-writer の代行（Claude 実行者として自分で著作し、Codex を起動していない）が行った。
  Codex 実行者が作業前に利用上限で止まったための切替（Issue #607 のコメント 7868491494）で、代行の理由は継続検査が同じ role の再 dispatch を拒否するため
  （FBK-20261208-壊れたゲートは儀式なしで迂回する）。round 29 の審査対象（152acee7）の著作も test-writer の代行（Claude 実行者。コメント 7860341680 の「2.」）。
- round 34 の是正（F-607-81〜84）は test-writer の代行が行った。継続検査が同じ role の再 dispatch を拒否するため、Claude ロールが Codex 実行者を起動した
  （FBK-20261208-壊れたゲートは儀式なしで迂回する）。
- round 35 の是正（F-607-85〜88）ではテストと既存成果物を Codex 実行者が更新した。入力束縛・承認・葉 CP の SHA-256・着手時 HEAD `15091162` を照合した。
- 未決判断6点（J3・J11 の2点・J13・J23 の2点）の解消は test-writer の代行が行った（Claude 実行者として自分で著作し、Codex を起動していない。着手時 HEAD `dabbcbe0`）。
  代行の理由は継続検査が同じ role の再 dispatch を拒否するため（FBK-20261208-壊れたゲートは儀式なしで迂回する）。Claude で著作した理由は、Codex 実行者の起動前に
  `codex_worktree_exec` がリポジトリ全体に issue_envelope の check をかけ、直す当の TD-607-managed が status stop のため必ず拒否されるから
  （逐語「codex_worktree_exec: CODEX_EXEC_BINDING_INVALID: repository artifact validation: STOP/未解消finding/未決owner decision: TD-607-managed」）。
  壊れたゲートの迂回として、主文脈が Claude（opus・推論予算 xhigh。Codex の指定と同等以上）での著作を認めた。
  主文脈の判断で、6点を FBK-20261208-ロック待ちの細部は実装で決める の当てはめにより試験の作り手の判断とし、前の担当の推奨の読みをそのまま採った（4.）。
  試験・支援 module・Red ログは変えていない。
- round 36 の是正（F-607-89〜92）と、同じ種類の欠陥の全体の洗い出し（4b）は、test-writer の代行が行った（Claude 実行者として自分で著作し、Codex を起動していない。
  着手時 HEAD `6bb078b7`）。代行の理由は継続検査が同じ role の再 dispatch を拒否するため（FBK-20261208-壊れたゲートは儀式なしで迂回する）。Claude で著作した理由は、
  前の担当の Codex 実行者（gpt-6.2-sol・推論予算 xhigh）が作業前に利用上限で止まったため（逐語「ERROR: You’ve hit your usage limit. ... try again at 2:11 PM.」。
  未 commit の変更なし。Issue #607 に記録済み）で、`.claude/rules/03-operational.md` の切替に従い opus・推論予算 xhigh で著作した。
- round 37 の是正（F-607-93〜95）と 4b の洗い出しは、test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して始めた。
  代行の理由は継続検査が同じ role の再 dispatch を拒否するため（FBK-20261208-壊れたゲートは儀式なしで迂回する）。Codex は作業の途中で利用上限に達した
  （逐語「ERROR: You’ve hit your usage limit. ... try again at 8:13 PM.」。Issue #607 に記録済み）。残した変更は代行が確かめて引き継ぎ commit `f4bf0599` にした。
  続き（試験の追加の確認、洗い出しの残り、4b・7.〜10.・TestDesign の更新）は、別の test-writer の代行が Claude 実行者（opus・推論予算 xhigh。Codex を起動していない）
  として著作した。`.claude/rules/03-operational.md` の切替に従う。
- round 38 の是正（F-607-96〜98）と 4b の (D)〜(F) は、test-writer の代行（継続検査が同じ role の再 dispatch を拒むため。FBK-20261208-壊れたゲートは儀式なしで迂回する）が起動した
  Codex 実行者（gpt-6.2-sol・推論予算 xhigh）が著作した（着手時 HEAD `cc005319`）。代行は差分と試験を確かめ、M62〜M142 の測り直しで見つけた2件の検出の後退（M79・M116）を直し、
  4b(1) の固定しない点を round 37 の扱いに戻し（Codex 実行者は主文脈へ返す案を出した）、個別 Red ログ・SHA-256・7.・8. を最新にした。
- round 39 の是正（F-607-99・100）と 4b の (G)〜(I) は、test-writer の代行（継続検査が同じ role の再 dispatch を拒むため。FBK-20261208-壊れたゲートは儀式なしで迂回する）が
  Claude 実行者（opus・推論予算 xhigh。Codex を起動していない）として著作した（着手時 HEAD `18cd2107`）。Claude で著作した理由は、前の担当の Codex 実行者（gpt-6.2-sol・
  推論予算 xhigh）が作業前に利用上限で止まったため（逐語「ERROR: You’ve hit your usage limit. ... try again at 2:03 AM.」。変更なし。Issue #607 に記録済み）で、
  `.claude/rules/03-operational.md` の切替に従う。
- round 40 の是正（F-607-101・102）と 4b の (J)・(K)・(I) は、test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させた
  （着手時 HEAD `d600b8f4`）。
- round 41 の是正（F-607-103〜106）と 4b(11) は、test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させた
  （着手時 HEAD `26ac08afd2a01163ffce45bc3bbcd741d86c7b25`）。
- round 42 の是正（F-607-107・108）と 4b(12) は、test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させた
  （着手時 HEAD `00e98a58eb243c42f62f201f1b4394e4af71eda6`）。
- round 43 の是正（F-607-109・110）と、UT-TD の本文から round ごとの経緯をこの file へ移す整理は、test-writer の代行が Claude 実行者（opus・推論予算 xhigh。Codex を起動していない）として著作した
  （着手時 HEAD `fb6a7fc70db636a78f6c16f287fdc15e7f3d2124`）。代行の理由は継続検査が同じ role の再 dispatch を拒否するため（FBK-20261208-壊れたゲートは儀式なしで迂回する）。
  Claude で著作した理由は、前の担当の Codex 実行者（gpt-6.2-sol・推論予算 xhigh）が作業前に利用上限で止まったため（逐語「ERROR: You’ve hit your usage limit. ... try again at 12:41 PM.」。
  変更なし。Issue #607 に記録済み）で、`.claude/rules/03-operational.md` の切替に従う。

## 2. 判断 J（UT-TD 4.）の確定の時点と、本文から外した経緯の語句

本文の 4. は現在の読みだけを書く形に直した。外した経緯の語句を元の行ごとに写す。

- 4. の冒頭の段落（:146）の一文: 「同じ当てはめで、J3・J11・J13・J23 は 6bb078b7、J32〜J35 は round 36、J37 は round 37、J38・J39 は round 38、J40 は round 39 で確定した。」
- J2（:153）の影響の列: 「この是正で両 workflow に step を足した（9.）」（round 29 の是正 615291fa）。
- J15（:166）の代替案の列: 「欠落から false への向きを試験しない（前の版。CP の挙動が未検証のまま残る）」。
- J21（:172）の選んだ読みの列: 「round 38 は、前後とも同じ値の重複を各位置に足し、permissions 外のトップレベルと入れ子でも同値の重複を試す」。
- J23（:174）の選んだ読みの列: 「（W の規則を鍵にした object も含む。round 39）」。
- J26（:177）の影響の列: 「前の版は黙って捨てたので、`nice python3 -m <package>` の package が閉包から落ちて E の不足を見逃した。」（F-607-69 の是正の前の版）。
- J27（:178）の選んだ読みの列: 「（round 38 で N 自体の字種を 12c から 13d へ移した）」。
- J36（:187）の選んだ読みの列: 「（round 39 で `contextlib.chdir` を `working_directory.py` に替えた）」。
- J39（:191）の影響の列: 「19d・22a・24g も同じ入力を使う」。［訂正（round 43、F-607-110）: 19d・22a・24g は同じ生成関数（`permissions_shape_documents` の中の `malformed_group_cases`）で同じ種類の入力を作るが、元にする form が違う。19d は別の P の管理形で60件と `useG1Credits` の6件、22a は W の管理形で60件、24g は baseline の form（deny が空）で59件。本文の J39 はこの区別で書き直した。根拠は `r43c/input-counts.json`］

## 3. 4b の洗い出しの経緯（UT-TD 4b。fb6a7fc7 の :217〜:661 のうち (5)〜(7) の表を除く）

### 3.1 観点の導入と round 35〜42 の位置付け（:217〜:277）

同じ種類の指摘（ある入力や性質を、一部の関数や位置でだけ試す）が続いたので、round 36 で成果物の全体を次の4観点で洗い出した。
対象は `tests/agy_delegate/` の19 TC と支援 module、この UT-TD、TestDesign。(1)〜(4) に確かめ方と結果を、(5)〜(8) に理由・字種 S・RE2・波及の照合表を書く。
round 37 は、F-607-93（形は正しいが中身が違う入力を、ある判定で試していない）・F-607-94（試していない場合を試したと書く）・F-607-95（変異の表の番号の抜け）と
同じ種類を、次の3観点で洗い直した。結果は (1) の表と段落、(5) の表、8. に反映した。
- (A) 判定・照合をする処理ごとに、葉 CP の定義で区別される誤った入力の全種類を試しているか。処理は、依頼元の判定（WR）、コマンド規則の生成と照合（RC と
  `command_rule_case.py` の評価）、分類（CL）、切替の「既に W の管理形か」「ある依頼元の管理形か」（SW）、書込・切替の読み直し、baseline の照合と記録（BR・RB）。
  処理ごとに、試験と支援 module の入力の一覧を読み、形の違いに加えて形は正しいが中身が違う入力（別の依頼元の規則、規則の追加・除去・置換、群の省略・余分な群、
  path の文字列の前方一致、入れ子、層ごとの追加・削除・変更、記録の各欄の食い違い）を CP の定義と1つずつ突き合わせた。足した試験は参照実装で通ること、
  その入力だけを見逃す変異で失敗することを 8. で確かめた。
- (B) この UT-TD と TestDesign の「試してある」「覆う」「〜と同じ」「代表で足りる」が、試験と1件ずつ一致するか。2. の表、3. の TD 一覧、4. の J、(1) の各セル、
  (5)・(6) の表、6.・7.・9.・10. を、試験の呼出しと期待値、支援 module の入力に照らして読んだ。
- (C) 8. の変異の番号の連続、表の件数と TestDesign の verification の件数、括弧のサブケース数。

round 38 は F-607-96〜98 と同じ種類を、19 TC と支援の自己検査を含む `tests/agy_delegate/` 全体で次の観点から洗い直した。

- (D) 理由・例外・書かないこと・失敗を期待する各試験から、`*_cases.py`・`*_inputs.py`・`settings_fixtures.py`・`worktree_layouts.py` などの入力元までたどった。正常な対照と比べ、別の違いだけで同じ結果になる入力には観測したい差だけを残した。複数理由や複数条件を一緒に見る入力には、個別の試験があることも照合した。
- (E) 葉 CP の interfaces・failure_behavior と、2.・J14・J16・J33・J35 の定義から baseline と global の構造を鍵・値・層ごとに列挙し、欠落・型・値の形を試験の入力と1件ずつ突き合わせた。project・shared の設定 file は bytes として扱い、その fingerprint を持つ baseline の欄と分けて確かめた。
- (F) 全 `subTest(` の呼出しを読み、同じ試験の別の入力と名前が重ならず、関数や object のアドレス、切り詰めた値に頼らず入力を指せるか見た。参照実装でも全 subTest の完全な表示名を採り、重複とアドレスの有無を突き合わせた（8.）。

round 39 は F-607-99・100 と同じ種類を、次の3観点で洗い直した。道具とログは作業ツリー外（`/tmp/claude-1000/-home-hiras-ws-claude-review-system/1fab2f31-0aab-41de-a793-abf90537b06f/scratchpad/r39c/`。commit しない）。

- (G) 組合せの入力（記録や設定のある欄の違反を、別の欄の状態と組み合わせた入力）が観測する違いが1つだけかを、述語の族の変異で機械的に数えた。
  対象は、結果が1つの理由か例外に畳まれ、欄どうしを照合する判定: baseline の読取（25b）、permissions・群・要素の形（16d・17g・17i・20c・22a）、
  環境の distro と N の distro・`..`・依頼元 P の字種（17j・20c）、`.git` の marker と前提（03c・05a）、コマンドの規則（12a〜12f。許可の 11a〜11c も流し、どの変異も許可を狭めないことを確かめた）。
  参照実装の判定を原子的な述語に分け、述語ごとに、外すか値の読み方を変える変異を137件作った（真偽値として読む・`is True`・`== True`・`"true"`/`"false"` を許す・`int` として読む・
  偽なら空とみなす・object の鍵を列として読む・文字列に変える・別の理由で断る・欠けた鍵を既定値で補う・root 名だけを検査する・前方一致や祖先を許す 等）。
  実際の試験を subTest ごとの結果つきで流し（`g_matrix.py`・`g_run.py`・`g_analyze.py`）、次の2つを数えた。
  (1) 名前から族に写せる入力（5,942件のうち5,596件）が、名前の族の変異の少なくとも1つで結果が変わるか。(2) 各変異が、自分の族の入力で検出されるか。
  - round 38 の試験（`18cd2107`）で baseline の43変異を測ると、exists を `is True` で読む変異、不在の層の sha256 を `if entry["sha256"]:` の形で判定する変異、
    不在の層の sha256 を「64桁でなければ通す」「null か空文字列なら通す」とする変異の4件が、どの入力でも検出されなかった（F-607-99 とその同類）。
    このとき (1) は全入力で満たしていた。入力ごとの見方だけでは読み方による重なりが見えず、読み方ごとに自分の族の入力で検出されるか（(2)）が要る。
  - 直した入力: 25b は層の違反（非 object・鍵の欠落・余分・重複・exists の型・sha256 の型と形）を、両層が実在する記録と両層が不在の記録の両方に入れた。
    exists の型には `"false"` を、SHA-256 の3欄の違反には偽と読める空文字列・0・false を足した（F-607-99）。群の形には W の規則を鍵にした object を足した
    （allow を鍵の列として読む実装は 17i・20c・22a で、deny を鍵の列として読む実装は 22a で検出されていなかった）。存在しない P の字種の違反は root の要素だけだったので、
    既存の P と同じ祖先・中間・root の3位置にした（P の root 名だけを字種 S で検査する実装が検出されていなかった）。12d に、最後の1文字だけが違う同じ長さの兄弟と N の親を足した
    （N の最後の1文字を任意の1文字にする規則と、N の祖先も許す規則が検出されていなかった）。
  - 直した後: 137変異のうち132件を検出し、検出した132件はすべて自分の族の入力でも検出した。検出しない5件は、単独の違反の入力ではどれでも結果が参照実装と同じになる等価な変異である。
    allow が list でないとき空か1要素の list とみなす3件は、read と write に共通する N が無いので J11 の `unrecognized` になる。allow・deny の文字列でない要素を `str()` で
    文字列にする2件は、JSON の文字列でない値から管理形の規則は作れず、未知の規則の `unrecognized` になる。どれも管理形と分類しない。
    (1) で名前の族の変異で結果が変わらない入力は16件で、22a の読み直しの allow・deny が list でない入力（`'x'`・`{}`・`{'rules': []}`・`''` を書込と切替で）である。
    22a は W の管理形でなければ一律に `write_unverified` なので、どの読み方でも W の管理形にならないこれらは 22a では違いを観測しない。17i・20c と共有する入力で、そちらでは
    別の理由で断る読み（M70 と同じ種類）で検出される。22a で読み方の違いを観測するのは、鍵の列として読むと W の管理形になる object と、文字列でない要素を捨てると W の管理形になる入力。
  - 族に写さなかった346件は、許可の入力（11a〜11c の46件）、読めない global（構文・符号化・重複 key・トップレベルの型・不在・directory・symlink。17g・20c・22a）と分類の理由の入力（22a）、
    安全でない baseline の置き場（25c）、壊れた JSON（25b の1件）、空の permissions（16d）。どれも1つの欄の違反か受理の確認で、M56〜M58・M87・M91・M152・M160 などで個別に測る（8.）。
  - round 38 の (D) で漏れた理由: (D) は各入力を正常な対照と比べ、違いが1つかを参照実装の読み方（exists の型を先に確かめてから食い違いを見る）を前提に読んで判断した。
    exists を `is True` で読むような別の読み方では、実在の層に入れた exists の型の違反が「不在なのに sha256 がある」食い違いにもなることを、読み方を変えて確かめていなかった。
    不在の層の入力も食い違いを試すための3件だけで、層の違反を不在の状態にも入れる観点が無かった。4b(1) の「25b の exists と sha256 の組…は各単独入力で確認する」も読み合わせの判断だった。
    round 39 は読み方を変えた変異を実際に流して数えたので、同じ種類の見落としが残れば (2) の数に出る。
- (H) 試験と支援の全56 module（`working_directory.py` を含む）について、import 時に評価される式（module の最上位・class の本体と基底・関数の decorator・既定値・注釈。
  `from __future__ import annotations` を使う module は無い）を AST で挙げ、各 module を Python 3.12.3・3.10.20・3.9.25 で個別に import した（`h_import_scan.py`・`h_loaded.py`）。
  3.12・3.10 は56件すべて import できた。import 時に読み込まれる agy_delegate の module は `agy_delegate`・`cohort_paths`・`image_source`・`permission_rules` の4つ。
  3.11 で入った機能は `contextlib.chdir` だけで、round 39 で除いた（F-607-100）。3.10 を要するのは9 file・11か所の注釈の `X | None` などと既存の `image_source.py`、
  3.9 を要するのは組込み型の generic（`list[str]` 等）。環境に依るのは `pwd`（`private_home.py`）と `_posixsubprocess`（`managed_support.py`）で、6. の POSIX の行に足した。
  import 時の呼出しは `re.compile`・`frozenset`・`Path(__file__).resolve()` などで、file system の書込・環境変数・locale を読む式は無い。3.9 では41 module が TypeError で import できず、版の境界は J40 に決めた。
- (I) 2. の表、3. の TD 12・17・25、4. の J23・J36・J40、(1)・(3)・(5)・(6) の表と段落、6. の前提の表、7.〜10.、TestDesign の verification を round 39 の試験に合わせた。

round 40 は F-607-101・102 と同じ種類を (J)・(K) で調べ、(I) で成果物を照合した。方法と結果は (8)〜(10)。
round 41 は F-607-103〜106 と同じ種類を (L)〜(O) で洗い直した。方法と結果は (11)。
round 42 は F-607-107・108 と同じ種類を (P)〜(R) で照合した。方法と結果は (12)。

### 3.2 (1) の表（round の印を付けた元の版）と結果（:279〜:360）

確かめ方: 2. の公開関数ごとに引数の種類（W・native・global・project と shared・環境）を挙げた。入力を作る支援（`permission_reason_cases.py`・`permission_shape_cases.py`・
`classification_reason_inputs.py`・`global_settings_cases.py`・`worktree_layouts.py`・`outside_s_cases.py`・`settings_fixtures.py`）の各関数を grep し、どの関数の試験が使うかを突き合わせた。
ある入力を1つの関数で試していれば、同じ引数を取る他の関数でも CP の期待どおりに試しているかを見た。表の「—」はその関数がその入力を取らないこと、**太字**は round 36 で足した試験、
〔37〕は round 37 で足した試験（4b 冒頭の (A)）、〔38〕は round 38 で直した入力（(D)〜(F)）、〔39〕は round 39 で足した入力（(G)）。
関数の略: WR=`workspace_reasons`、MP=`managed_permissions`、RC=`read_only_command_rules`、CL=`classify_global_permissions`、WM=`write_managed_permissions`、
SW=`switch_managed_permissions`、RB=`record_baseline`、BR=`baseline_reasons`。

| 入力の種類 | WR | MP | RC | CL | WM | SW | RB・BR |
|---|---|---|---|---|---|---|---|
| 正しい linked root の W | 01a・01b・01d（∅） | 14a〜15a | —（N は 11〜13） | —（P は 16a〜16b） | 19a〜19d（∅） | 20a・20b・20d（∅） | — |
| 本体・root でない directory・内包の W | 02〜04（理由。〔37〕03c に `gitdir:` の半角空白の欠落・大文字の `Gitdir: `。〔38〕同じ登録済み root の marker だけを変える） | **29a**（ValueError） | — | 17b（その完全形は allow_too_broad。〔37〕内包する linked root も） | **29a** | **29a**・〔37〕20f（17b と共有） | — |
| 相対・不在・symlink の別名・`..` の W | 05a（ValueError。〔38〕相対は cwd の下に存在する root） | 15b（同） | — | 17j（`..` の P） | **29a**（同） | **29a**（同） | — |
| 祖先・中間・root に字種 S の外の文字を持つ W | 05b | 15b | 〔38〕13d（N 自体の各要素。12c は P の N より下） | 17j（既存の P は allow_too_broad、**存在しない P は unrecognized**。〔39〕存在しない P も祖先・中間・root の3位置） | **29a** | **29a**・20c（〔39〕同） | — |
| distro の不在・空・S の外 | —（distro を使わない） | 15c（**空**を追加） | **13d**（N の distro。不在は N の文字列に表れない） | 17j（**空**、〔37〕不在。J37。〔38〕環境と N の両方を変える形に、環境だけを変える形を足した） | **29b**（ValueError） | 20c（分類の理由。**空**、〔37〕不在。J37。〔38〕同） | — |
| N として正しくない native（S の外・`.`・`..`・path の無い N・別の接頭辞・相対） | — | — | **13d**（ValueError） | 17j（束縛できず unrecognized） | — | — | — |
| W・別の P・存在しない P の管理形 | — | — | — | 16a〜16c | 21a・22a（初期値。〔37〕読み直しで別の P・存在しない P の完全形）・〔37〕22b | 20a（**存在しない P**）・20b（〔37〕ask の省略と deny の並び・重複）・20d・〔37〕22a（読み直しで別の P・不在 P）・22b | 24a・24b（permissions は比べない） |
| permissions の欠落・空 object・全群が空 | — | — | — | 16d | 19b・19d | 20c | 24b（BR）・**24g**（RB と BR） |
| permissions が object でない | — | — | — | 17g | **19d** | 20c | **24g** |
| 群が list でないか、文字列でない要素を持つ | — | — | — | 17i（〔38〕要素の型違い、J39。〔39〕W の規則を鍵にした object） | **19d**（〔38〕・〔39〕同） | 20c（〔38〕・〔39〕同） | **24g**（〔39〕型の種類は同じ。既定の deny が空なので deny の規則を鍵にした形は生成しない。4b(12)） |
| 読めない・JSON でない・UTF-8 でない・重複 key・トップレベルが object でない global | — | — | — | 17g（〔38〕構文・符号化・重複を個別に変更、トップレベルの非 object 5種類は構造の照合表） | 19c・22a（読み直し） | 20c・22a（読み直し） | 24e（BR）・26b（RB） |
| 分類の各理由（ask・too broad・command・corpus・E・G・未知の差・複数） | — | — | — | 17a〜17f・18a（〔37〕allow 群や read/write の片方の欠落は 17f） | 19a（ask）・**19d**（余分な allow） | 20c（ask・command）・**20f**（全部） | 24b（permissions は比べない） |
| W の command・corpus・E・G の deny を別の依頼元の N のものに替えた形 | — | — | 〔37〕13b（一覧・検索の各規則が自分の N の対象だけを許す） | 〔37〕17c〜17e | 19a の代表（中身を見ずに置き換える） | 〔37〕20f | 24b の代表（permissions は比べない） |
| 別の操作・W の中の部分 path の allow | — | — | — | 17b・17h | **19d** | 20e | **24g** |
| 読み直しで観測する不正な global | — | — | — | — | 22a（**形の違い・余分な allow**、〔37〕別の P・存在しない P の完全形と 17a〜17f・18a の全入力。〔38〕別の P は他メンバを保つ。F-607-93・96） | 22a（同） | — |
| useG1Credits の欠落・false・true・0・"false"・null | — | — | — | **20a**（切替後の分類） | **19d**（値を変えない） | **20a**（値を変えない） | 24c・24f |
| global の permissions 以外のメンバ（値・入れ子・追加・削除・鍵の順） | — | — | — | — | 19a・19b・**19d**（値を変えない） | 20a（値を変えない） | 24b（鍵の順。〔37〕入れ子の鍵の順）・24c（〔37〕入れ子の値）・26a |
| project・shared の有無と中身 | — | — | — | — | — | — | 23c・24d（〔37〕各層の追加・削除・同じ長さの変更、3層同時）・**24i**（非 JSON の bytes・空白の違い。〔37〕project 層も） |
| project・shared が directory・symlink | — | — | — | — | — | — | **24j**（BR）・**26d**（RB） |
| baseline の不在・破損・安全でない置き場 | — | — | — | — | — | — | 25a〜25c（BR。〔37〕25b に exists と sha256 の食い違い。〔38〕全必須鍵・型・SHA-256 の形、両層の食い違い。〔39〕層の違反を不在の層にも入れた）・26b（RB。〔38〕安全な移動先に向けた祖先 symlink） |
| 時刻の経過・worktree の追加 | 01b（〔37〕path の文字列が W で始まる兄弟） | — | — | 18c | 分類に従う | 分類に従う | **24h**（BR） |

結果（見つけて直した欠陥）: (a) permissions の形の違う global を WM・RB・BR で試していなかった（F-607-89。19d・24g）。
(b) 不正な W を MP の一部（15b）でしか試さず、本体・root でない directory・内包の W を MP で、どの不正な W も WM・SW で試していなかった（29a）。N を作れない distro を WM で試していなかった（29b）。
(c) 空の distro と、字種 S の外の文字を持つ存在しない P を試していなかった（15c・17j・20c・29b・13d）。(d) N として正しくない native を RC で試していなかった（13d・J34）。
(e) 分類の各理由のうち ask と command 以外を SW で試していなかった（20f。入力は 17a〜17f・18a と共有にした）。(f) 存在しない P からの切替と、useG1Credits の各値を、書込と切替で試していなかった（20a・19d）。
(g) 読み直しで permissions の形の違いと余分な allow を試していなかった（22a）。(h) project・shared の非 JSON の bytes と、読めない層を試していなかった（24i・24j・26d・J35）。
(i) 時刻の経過を照合で試していなかった（24h）。
round 37 の結果（(A)・(B) で見つけて直した欠陥。(j)・(k) は指摘そのもの）: (j) 読み直しの照合で、形は正しいが W の管理形と違う permissions（別の P・存在しない P の完全形、
17a〜17f・18a の全入力）を試していなかった（F-607-93。22a。同じ集合なら並び・重複・空の ask の省略を成功とする 22b も足した）。(k) `WSL_DISTRO_NAME` の欠落を CL・SW で
試していないのに、この表と下の段落は試したと書いていた（F-607-94。17j・20c・J37）。(l) WR で、`.git` の `gitdir:` の半角空白の欠落と大文字の `Gitdir: `（03c。git は
「gitdir: 」を大文字小文字を区別して読む）と、path の文字列が W で始まる兄弟の worktree（01b。path の要素でなく文字列の前方一致で内包とみなす実装を検出）を試していなかった。
(m) RC で、2つの規則がそれぞれ自分の N の対象だけを許すことを確かめていなかった（13b）。(n) CL で、W の command・corpus・E・G の deny を別の依頼元の N のものに替えた形
（17c〜17e。規則の種類や末尾だけを見て N を比べない実装を検出）、内包する linked root の完全形（17b）、allow 群や read/write の片方の欠落（17f）を試していなかった。
SW（20f）と読み直し（22a）は同じ入力を共有するので、同じ形を切替と読み直しでも確かめる。(o) SW の「既に W の管理形か」で ask の省略と deny の並び・重複を試していなかった（20b）。
(p) BR で、入れ子の値の変更（24c）と入れ子の鍵の順（24b。J14 の「鍵の順」が入れ子を含むのに、試験はトップレベルだけを並べ替えていた）、各層の追加・削除・同じ長さの変更と
3層同時の変更（24d）、project 層の bytes の差（24i）、baseline の exists と sha256 の食い違い（25b。有るのに null・無いのに SHA-256。J16 の形の違反）を試していなかった。
(j)・(k)・03c の半角空白・13b・17b・17f・20b・24c・24d・24i は Codex 実行者が足し、01b・03c の大文字・17c〜17e・24b・25b は続きの代行が足した。どの試験も参照実装で通り、
その入力だけを見逃す変異で失敗する（8. の M121〜M142）。

round 38 の結果（(D)〜(F)）

- (D) 22a の別の P の2件は `model` も変えていた。書込時の他メンバを保ち、permissions だけを替えるようにした（F-607-96）。05a・15b・29a の相対 path はその名前の linked root がある一時 directory を cwd にした。03c は登録済みの同じ root の `.git` の接頭辞または entry の種類だけを変えた。12a は空白の無い path と1語の検索語で引用符だけを外す入力を足し、N 自体の字種違反は、固定 N と一致しない command を 12c に渡す形から、N の各要素を一つずつ変えて生成を試す 13d に移した。12c の旧入力が字種 S の検査と一緒に検出していた N の中間要素の束縛（M79。N の1要素を任意の要素に一致させる）は、移した後に検出されなくなっていたので（代行が M62〜M142 の測り直しで見つけた）、N の distro より下の要素を1つだけ字種 S の中の別名 `z` にした path の一覧・検索を 12d に足した。
- (D) 17j・20c の空・不正 distro には、環境と N の両方に同じ不正な distro を入れる形（別 distro の不一致と区別し、不正な distro を受け付ける M116 を検出する）に加えて、正常な管理形のまま環境だけを変える形を足した（固定の distro で補う M154 を検出する）。Codex 実行者は前者を後者に置き換えていたが、代行が M116 の検出が失われたことを測り直しで見つけ、両方を残した。20b は ask の省略、allow・deny の並びと重複を個別でも試す。24b のトップレベルの順序と JSON の空白を分けた。25b の `exists:false` と SHA-256 の食い違いは、両層が実際に不在の記録に SHA-256 だけを足して試す。26b の祖先 symlink の先は必要な directory を 0700 で揃え、権限の違いでも拒める入力を直した。global の UTF-8 違反は有効な JSON の文字列の中の1バイトだけを不正にし、重複は値を変えない形も足した。
- (E) 下の表のとおり、25b の baseline の全必須鍵の欠落、各層の object・exists・sha256 と3つの SHA-256 欄の形を個別に試す（F-607-97）。23c は記録した `exists` が厳密に真偽値であることも見る。17i・20c には allow・ask・deny の各 list に文字列でない要素を1つ足した入力を追加した（J39）。同じ形を 19d・22a・24g でも使う。
- (F) 24b・25b は変更箇所を示す固有の名前にした（F-607-98）。24c の削除用 sentinel のアドレスも名前に出さず、28d は短い値を全部表示し、長い `a` の列を反復数で示す。27c は試験入力の違いを `outside-temporary-home`・`bound-getpwuid` で示す。ほかの `subTest` は試験名と引数の組で入力を特定できる。

| 構造と欄 | 葉 CP・UT-TD の約束 | 照合した試験 |
|---|---|---|
| baseline の最上位 | JSON object。鍵は `protocol`・`recorded_utc`・`global_other_sha256`・`project`・`shared`（J14・J16・J38） | 23c は記録を確認。25b は非 object（配列・文字列・整数・真偽値・null）、5鍵の個別欠落、余分・重複、構文・UTF-8・大きさ |
| baseline の `protocol`・`recorded_utc` | `protocol` は整数の 1。`recorded_utc` は記録に UTC の ISO8601 を出し、照合で時刻を比べない（I7・J14・J38） | 23c・24h。25b は鍵ごとの欠落、protocol の別版と誤った型（真偽値・実数・文字列・null・配列・object）。時刻の値の検査は読取の期待に含めない |
| baseline の `global_other_sha256` | permissions を除き、厳密な `useG1Credits:false` を欠落と同じに扱った canonical JSON の SHA-256（J14・J15・J33） | 23c・24b・24c・24f・24g。25b は欠落、型の違反（整数・真偽値・null・配列・object。偽と読める `0`・`false`・`null`・`[]`・`{}` を含む）、文字列の形の違反（空文字列・大文字・非16進・63桁・65桁・末尾改行） |
| baseline の `project`・`shared` | 各欄は `exists`（bool）と `sha256` を持つ object。実在する層は小文字16進64桁、不在の層は null（J14・J16） | 23c。25b は両層ごとに、実在の層（設定 file も実在）と不在の層（設定 file も不在）の両方の記録で、非 object、余分・重複、両鍵の欠落、exists の誤った型（真偽値として読むと真・偽になる値と `"true"`・`"false"` を含む）、sha256 の違反を一欄ずつ変える。実在の層では sha256 の型（整数・真偽値・配列・object）と文字列の形（空文字列も含む）の違反を試し、不在の層では同じ非 null 値を null の要件で拒むことを試す。実在の層の null と不在の層の正しい64桁は exists と sha256 の両向きの食い違い（〔39〕不在の層の違反を足した。F-607-99） |
| global の最上位と他メンバ | UTF-8 の JSON object。重複 key を全階層で拒む。`permissions` 以外に一般 schema は置かない。`useG1Credits` は記録・照合の正規化と、書込・切替での値の保持を検査する（J13〜J15・J21・J33） | 17g・19c・20c・22a・24e・26b は不在・directory・symlink、構文・符号化・重複、非 object（配列・文字列・整数・真偽値・null）。24b・24c・24f・24g と 19d・20a はメンバの追加・削除・値・正規化の扱い |
| global の `permissions`・`allow`・`ask`・`deny` | 分類は `permissions` が object、その各群が文字列の list。省略された群は空。管理形では allow・deny に所定の規則、ask は空（J11・J23・J39） | 16c・16d・17a〜17i・18a・20b・20c・20e・20f・22a・22b。permissions の欠落・非 object、各群の省略・型違い・要素の型違い、未知の群・各規則の差。19b・19d・24g は setup apply の書込と baseline での扱い（J13・J33） |
| project・shared の設定 file 自体 | あるか、読める通常 file か、bytes の SHA-256 は何かを確かめる（J35） | 23c・24d・24i・24j・26d。非 JSON・空でも記録し、空白だけの差も変更とする。鍵・内部の型・値の形を解釈する層は WU-607-setup |

欠陥でないと判断したもの（round 36 の3件と round 37 の2件）: WM は現在の permissions の中身を見ずに置き換えるので、不正な P（別 distro・`..`・S の外）の global は
19d の代表（別の操作・部分 path・形の違い）で足りる。別の N の command・deny を持つ global も同じ理由で 19a の代表で足りる。
RB・BR は permissions を比べないので、分類の各理由の permissions は 24b・24g の代表で足りる。RB が useG1Credits の欠落でも false でもない global を記録するかは固定しない（setup apply がその前に断る。WU-607-setup）。
round 37 で固定しなかった `recorded_utc` の読取時の値の形は引き続き固定せず、鍵の有無は J38 で固定した。
round 38 で意図を確かめた組合せは、02c・04a・04b・18a・24d の全理由、12a の葉 CP 指定の複合入力、20b・22b の正規化の併用である。
同じ組に含まれる個別の理由・条件は各単独入力で確認する。round 38 は 25b の exists と sha256 の組もここに含めていたが、exists の型の違反を実在の層にだけ入れていたので、
exists を `is True` で読む実装では食い違いの検査と重なり、単独入力になっていなかった（F-607-99。round 39 の (G) で、層の違反を実在・不在の両方の状態に入れて直した）。`..` や S の外の N は J34 の規則生成で拒まれるので、17j・20c は正常な command 規則を残し、規則の照合より前に N を拒む理由を求める。別 distro の完全形、環境と N の両方が同じ空・不正 distro、環境だけが違う空・不正 distro はそれぞれ独立した入力にしている。

round 37 から固定しない読み直しのケースは、W の管理形が保たれ、置換の直後に他の書き手が permissions 以外だけを変えた場合である（round 38 も固定しない）。葉 CP の `settings_global_write_unverified` の説明からは管理形だけを照合する読みがあり、I3 の「読み直して照合する」からは書いた他メンバも照合する読みがある。
どちらの読みでも設定は W の管理形のままで、それ以上書かない。run は、成功なら版照会の後の baseline 再照合（I1）で他メンバの変化を `settings_global_other_members_changed` として止まり、依頼を渡す起動には進まない。
setup apply（baseline を記録してから書く。9.）は、成功と読めば記録と違う設定を残して成功を返しうるが、次の run は同じ再照合で止まるので、安全側の挙動（依頼元や設定を受け付けず、書かない）は変わらない。
round 38 の Codex 実行者はこの点を主文脈へ返す案を出したが、上の理由で安全側が変わらないので、FBK-20261208-ロック待ちの細部は実装で決める の当てはめとして固定しない点のまま残した（試験の代行が確かめた）。22a が確かめるのは、W の管理形と異なる形を読んだ場合と、global を読み直せないか解釈できない場合である。別の P の完全形は permissions だけを替える（F-607-96）。

SW の distro の不在・S の外は、round 36 は分類の理由になるから欠陥でないとしていたが、不在を試していなかった（(k)）。20c が不在（J37）と S の外を試すようにしたので、この一覧から外した。

### 3.3 (2)〜(4) の確かめ方と結果（:362〜:392）

#### (2) CP の不変条件 × それが掛かる関数

確かめ方: 葉 CP の invariants I1〜I10 を読み、この WU の関数に掛かるものを挙げた。各関数の試験の呼出しと確かめ方（`no_child_processes`・`tree_snapshot`・`file_state`・置換の差替え）を突き合わせた。

| 不変条件 | 掛かる関数と試験 |
|---|---|
| I2 子プロセスを起動しない・W の中に作らない | WR・MP・CL・WM・SW・RB・BR の各関数を `no_child_processes` の下で呼ぶ試験がある（RC は文字列だけを取る関数で、分類と管理形の生成の中でもこの下で呼ばれる）。W の中に作らない: WR 06a、MP・WM・SW **29c**、WM **19d**、CL 18b（**依頼元 P と W を含む配置の木**に強めた） |
| I3 permissions だけ・同じ directory の一時 file からの置換・読み直し | WM 19a・19b・**19d**（useG1Credits の各値）・21a・21b（**WM を追加**。F-607-90）・22a・〔37〕22b。SW 20a（**useG1Credits の各値**）・21a・21b・22a・〔37〕22b。書く先は settings.json の置換だけ: **29c** |
| I4 書込範囲は1つの linked root・corpus と E と G の deny・値は字種 S | MP 14・15・**29a**、RC 11〜13・**13d**、CL 17b・17j、WM・SW **29a** |
| I7 時刻・worktree の追加だけでは止めない | WR 01b、CL 18c、BR **24h**（SW・WM は分類に従う） |
| I8 記録は設定を変えない | RB 26c。照合も書かない（葉 CP の inspect の「書込をせず」）: BR **24h** |
| I1・I5・I6・I10 | run・lock・継続の印の順序で、この WU の関数には掛からない（1. の範囲外。WU-607-lock・WU-607-flow） |
| I9 | 2b の実装の形（9.） |

結果: I3 の置換の性質を WM で試していなかった（F-607-90）。I2 の「W の中に作らない」を MP・WM・SW で、I7 を BR で試していなかった。上の太字の試験で直した。

#### (3) 試験が暗黙に置いている実行環境の前提

確かめ方: 試験と支援 module が使う OS・file system・Python の機能（`tempfile`・symlink・置換・`pwd`・`git`・`unittest.TestCase.enterContext`・`sys.stdlib_module_names`・
非 ASCII の file 名）を挙げ、満たさないときに何が起きるかを見た。結果と扱いは 6. の表。F-607-91 の TMPDIR の字種は、前提の確認を足して直した（J36）。
round 39 は、import 時に評価される式（前提の確認より先に失敗しうるもの）を全 module について機械的に挙げ、各版で import した（4b の (H)。F-607-100）。`contextlib.chdir` を除き、版の境界を J40 に決めた。
round 40 は、収集時と実行時に読む agy_delegate の module も 3.10 の import で確かめ、2b と後続 WU に引き継いだ（4b の (J)・9.）。

#### (4) 確定した判断と食い違う記述

確かめ方: `grep -rn "暫定\|未決\|owner 判断\|判断待ち\|stop"` を `tests/agy_delegate/`・この UT-TD・`test_design/TD-607-managed.toml` にかけた。
結果: `permission_reason_cases.py` の docstring の「暫定の読み」を、J11・J23 を確定した読みとして参照する表記に直した（F-607-92）。J7 の表の「入れ子は上記の暫定的な制限」は、
作り手の判断ではなく RE2 の知識の確かさを述べていたが、紛らわしいので「安全側の制限」に直した。4. の冒頭の段落、7. と TestDesign の verification の「未決判断」の記述は、
round 36 の現在の内容に書き換えた。残る「未決」と「stop」は、冒頭の著作欄の「未決判断6点の解消」とその逐語（過去の経緯と拒否の記録）と、TestDesign の `stop_reason = ''` だけで、
どれも現在の状態（解消済み・status ready）と食い違わない。round 37 も同じ grep をかけ、新しい食い違いは無かった（J37 は確定した読みとして書いた）。round 39 も同じで、J40 は確定した読みとして書いた。
(B) の読み合わせで見つけた記述と試験の食い違いは、(1) の結果の (k)（distro の欠落）と (p) の J14（入れ子の鍵の順）で、どちらも試験を足して直した。

### 3.4 (6) の round の記述（:452 の一部）

- 17j・20c の行の括弧: 「S の外の文字を持つ存在しない P を、既存の P と同じ祖先・中間・root の3位置で615件（round 39。前は root の205件だけ）。」の「（round 39。前は root の205件だけ）」。

### 3.5 (8) 成果物間の波及（:465〜:483）

- 2. の戻り値・例外・依存の約束、3. の TD 13・15・17〜22・24・26・29、4. の J13・J23・J31〜J36 と (5) の表を、試験の呼出しと期待値に照合した。
- round 36 に 17a〜17f・18a の入力を `classification_reason_inputs.py` へ移した。20f と共有し、22a でも置換後の読み直しに使う。移す前の入力（集合と期待）は変えていない。移した後も、過去に 17b・17d・17f・18a を検出した変異（M62・M73・M81 と同じ種類の M119・M120）が検出されることを 8. で確かめた。
- 6. の合成配置・distro・設定・一時 home・実行環境の前提を書き直し、7. の各 TC・通過する支援と専用 suite の件数、8. の参照実装と変異、9. の引き継ぎ、10. の物理行数を更新した。
- TestDesign の `ut_tc` に新しい3件（`test_managed_baseline_inputs.py`・`test_managed_requester_inputs.py`・`test_managed_switch_reasons.py`）を足し、19件の `red_evidence` の TC・実行コマンド・ログ名・終了コード・理由を対応づけ、TC とログの SHA-256 を実ファイルと照合した。 `verification` は round 36 の内容に書き換えた。TestDesign に未決の owner 判断は無い。
- 葉 CP と承認入力、ルート CP・VD・ADR は読み取りの範囲。WU-607-flow の run/inspect の統合、WU-607-setup の setup apply の検査順、WU-607-docs の一覧、PR の実 CI は既存の担当範囲を 1.・9. で確認した。
- round 37: 2. の分類・切替の行（J37）、3. の TD 01・03・13・17・20・22・24・25、4. の J37、(1)・(2)・(5)・(6) の表、6. の distro と前提、7. の件数、8. の変異、9.・10. を更新した。
- round 38: 3. の TD 12・22・24・25、4. の J21・J38・J39、(1) の表と結果・構造の照合表、(5)・(6) の表、8. の変異、9.・10.、TestDesign の verification と TC の記述を同期した。TC ごとの試験数は round 37 と同じ。
  22a の入力は `readback_cases.py` が組み立て、17a〜17f・18a の入力（`classification_reason_inputs.py`）を共有するので、17c〜17e に足した別の N の形は 20f と 22a にも入る。
  `permission_shape_cases.py` と同じ名前で bytes も同じ入力だけを 22a の重複から外す（同じ名前でも deny の `read_file` のように bytes の違う入力は残す）。
  TestDesign の `red_evidence` の19組の SHA-256 を採り直したログと TC に合わせ、`verification` を round 37 の内容に書き換えた。
- round 39: 冒頭の著作欄と支援の一覧、3. の TD 12・17・25、4. の J23・J36・J40、4b の (G)〜(I)・(1)・(3)・(5)・(6) の表と段落・構造の照合表、5.、6. の前提の表、7.〜10.、
  TestDesign の verification と `red_evidence` を同期した。TC ごとの試験数は round 38 と同じ（増えたのは subTest）。共有入力の追加は次の試験に入る:
  W の規則を鍵にした object（`malformed_group_cases`）は 17i・20c・19d・22a の allow・deny と 24g の allow、［訂正（round 43、F-607-110）: `malformed_group_cases` が規則を鍵にした object を作るのは、渡した form の空でない群だけで、鍵はその form の規則。17i・20c・22a は W の管理形の allow・deny（W の規則）、19d は別の P の管理形の allow・deny（別の P の規則）、24g は baseline の form の allow（`read_file(x)`。deny が空なので deny の形は無い）。round 39 の記録（00e98a58 までの版）は「17i・20c・19d・22a・24g」で、round 42 が「の allow・deny と 24g の allow」と書き足した。根拠は `r43c/input-counts.json`］存在しない P の3位置（`invalid_requester_cases`）は 17j・20c、層の違反の不在の状態（`baseline_corruptions.py`）は 25b。
- round 40 の (I): 2. の公開境界13行と依存の約束3項、3. の TD 29行、4. の J1〜J40、4b の表と段落、6. の前提9行、7.〜10. と TestDesign の verification を照合した。
  試験の AST で公開名と TD が指す file を、実行ログで7. の件数・FAIL の理由を、実ファイルで10. の56 file の物理行数と Red の19組の SHA-256 を照合した。
  2. の書込が受け付ける入力、3. の TD 19・20・25、J1 の失敗条件、7. の遅延 import の説明を現行コードに合わせた。版条件と入力分類の是正は (9)・(10)。
  8. は変異の記録を引き継ぎ、9. に後続工程の確認を記した。TestDesign に verification を追加し、canonical bytes と `red_evidence` の19組を照合した。

### 3.6 (9) 約束が依る file と後続工程の照合（J）の道具・方法・元の表・F-607-101 の recheck（:485〜:574）

round 40 の道具とログは作業ツリー外（`/tmp/claude-1000/-home-hiras-ws-claude-review-system/1fab2f31-0aab-41de-a793-abf90537b06f/scratchpad/r40c/`。commit しない）。
- AST の集計は `audit_design.py`、出力は `audit-design.log`・`public-api-index.json`・`handoff-index.json`。入力表の行索引は同じ道具の `input-table-index.json`（(10)）。
- `imports.py` は収集・公開 module の明示 import を記録した（`imports-worktree.log`・`imports-reference.log`）。専用 discover の前後は `observe_imports.py` で観測し、
  Python 3.10 の `observed-py310.json`・`observed-py310.log`、3.12 の `observed-py312.json`・`observed-py312.log` を保存した。
  `observed-imports.json` と `observe-imports.log` にも 3.10 の観測が残っている。参照実装を動かした置き場は同じ directory の `reference/`。
- 版ごとの実行のログは `py312.log`・`py310.log`・`py39.log`・`reference-py312.log`・`reference-py310.log`。両 lint は `maintainability_lint.log`・`time_fixture_lint.log`。
  タイムアウトした初回の記録は同じ directory の `first-run/` にある。初回の `imports.py` と `imports-worktree.log`・`imports-reference.log`、
  `red-py312.log`・`red-py310.log`・`collection-py39.log` を確認した。以下の集計は上の再実行分を参照する。

期待する挙動や数を、J1〜J40 の40件、6. の fixture 5項と前提9行、7. の結果と9. の引き継ぎを合わせた8件、2. の fixture との依存3項の計65件に分けた。
試験の公開名への参照を AST で集計し、J の欠落・重複と、葉 CP の work unit の scope、baseline の流用先、ルート CP の削除15件・docs・ST の経路を照合した。
収集時の依存は Python 3.10.20 で試験と支援の56 module を import して `sys.modules` を記録した。実行時の依存は round 39 の参照実装の一時コピーで
7つの公開 module を import して差を取り、専用 discover の収集直後と試験終了後の差でも照合した。収集時は4 module。実行時の追加は 3.12.3 で13 module、
3.10.20 で12 module。3.10.20 の切替試験は前提違反で止まり `managed_switch` を読み込まない。既存の依存6件は参照実装での観測値で、2b では実際に採用した経路を確認する。
表の「managed」等は WU-607- の接尾辞。試験名と支援名は `tests/agy_delegate/` の file 名（拡張子 `.py`）。「保持」は既存の引き継ぎを確認した箇所。「追記」は round 40 の是正。J の行は 4. が明示する試験の file も載せる（round 41 の再照合は (11)）。

| 約束 | 依る file・module | 作成・変更しうる工程 | 引き継ぎ |
|---|---|---|---|
| J1 公開名 | 2. の `managed_*.py` 7件、`managed_support` | managed 2b、flow・setup・docs の呼出し | 保持（2.・9.） |
| J2 収集方法 | `tests/agy_delegate/`、9. の両 workflow | managed 2b、後続2aの試験追加 | 保持（9. と葉 CP の CI 観測） |
| J3 W の前提違反 | `managed_workspace`、`permission_paths`、`test_managed_workspace_preconditions` | managed 2b、flow の組込み | 保持（2.・4.・9.） |
| J4 登録先と複数理由 | `managed_workspace`、`worktree_layouts`、`test_managed_workspace_not_root`、`test_managed_workspace` | managed 2b、flow の組込み | 保持（2.・3.・9.） |
| J5 .git の種類と marker | `managed_workspace`、`test_managed_workspace_not_root` | managed 2b、flow の組込み | 保持（2.・4.・9.） |
| J6 案内 | `managed_workspace`、`test_managed_workspace`、`agy_delegate/cli.py` | managed 2b、flow の組込み | 保持（2.・9.） |
| J7 正規表現の評価 | `managed_commands`、`command_rule_case`、`re2_fullmatch`、`re2_lexemes`、`test_managed_commands`・`test_support_re2` | managed 2b、後続の試験・Python 版 | 保持（4.・6.・9.） |
| J8 wildcard と path 要素 | `managed_commands`、`test_managed_commands_rejected` | managed 2b、docs の一覧・用法 | 保持（4.・9. と葉 CP の command） |
| J9 許可コマンドの定数 | `managed_commands`、`test_managed_commands`、`agy_delegate/README.md` | managed 2b、docs | 保持（2.・9.） |
| J10 分類の属性と bytes の SHA-256 | `managed_classification`、`settings_file_read`、`test_managed_classification_unrecognized` | managed 2b、flow の inspect | 保持（2.・9.） |
| J11 欠落と比較先 | `managed_classification`、`managed_switch`、`permission_reason_cases`、`classification_reason_inputs`、`test_managed_classification`・`test_managed_classification_reasons`・`test_managed_switch` | managed 2b、flow の組込み | 保持（2.・4.・9.） |
| J12 deny と未知の差 | `managed_classification`、`managed_surfaces`、`classification_reason_inputs`、`test_managed_classification_reasons`・`test_managed_classification_unrecognized` | managed 2b、flow の組込み、docs の照合 | 保持（3.・4.・9.） |
| J13 事前読取・置換・読み直し | `managed_switch`、`managed_classification`、`settings_file_read`、`strict_json`、`test_managed_switch_write`、`test_managed_switch_replacement`、`test_managed_classification_unrecognized`・`test_managed_switch`・`test_managed_switch_reasons` | managed 2b、flow・setup | 保持（2.・4b(1)・9.） |
| J14 baseline の形と正規化 | `managed_baseline`、`native_paths`（参照側）、`test_managed_baseline_record`、`test_managed_baseline` | managed 2b、flow・setup の組込み | 保持（2.・4b(1)・9.） |
| J15 credits の対称な照合 | `managed_baseline`、`test_managed_baseline`、`settings_fixtures` | managed 2b、flow・setup | 保持（4.・4b(5)・9.） |
| J16 安全でない baseline | `managed_baseline`、`cohort_paths`、`cohort_private_io` とその依存、`test_managed_baseline_unsafe` | managed 2b の流用、flow の校正経路削除 | 保持（4.・9. とルート CP の残す検査） |
| J17 passwd home | `managed_baseline`、`cohort_paths`、`private_home`、`test_managed_baseline_record` | managed 2b、setup 2a の再利用 | 保持（2.・6.・9.） |
| J18 閉包計算の不明な形 | `test_managed_surfaces`、`test_support_hook_closure`、`python_reach`、`managed_surfaces`、hook・gate の起動口 | managed 2b の定数、起動口を変える後続工程 | 09a・09b の検査を保持。起動口からの経路を9. に追記 |
| J19 shell と Python の起動 | `hook_launch_forms`、`python_launches`、`test_support_hook_closure`、`.claude/hooks/install_pkgs/install_pkgs.sh` | 起動口・閉包を変える後続工程 | 09b の検査を保持。起動口からの経路を9. に追記 |
| J20 TD の置き場 | `test_design/TD-607-managed.toml`、`issue_envelope/schema.py`・`issue_envelope/README.md` | 後続2a の TD | 保持（4. と envelope の配置） |
| J21 UTF-8 と重複 | `strict_json`、`managed_classification`・`managed_switch`・`managed_baseline`、`global_settings_cases`、`test_managed_baseline`・`test_managed_baseline_record`・`test_managed_classification_unrecognized`・`test_managed_switch`・`test_managed_switch_replacement`・`test_managed_switch_write` | managed 2b、flow・setup の読取 | 保持（4.・4b(1)・9.） |
| J22 非通常 file の読取 | `settings_file_read`、`managed_classification`、`global_settings_cases`、`test_managed_classification_unrecognized` | managed 2b、flow・setup の読取 | 保持（4.・9.。書込と baseline は J31） |
| J23 群と N の不正 | `managed_classification`、`managed_switch`、`permission_reason_cases`、`test_managed_classification_unrecognized`・`test_managed_switch` | managed 2b、flow の組込み | 保持（4.・4b(5)・9.） |
| J24 部分 path の追加 | `managed_classification`、`managed_switch`、`permission_reason_cases`、`classification_reason_inputs`、`test_managed_classification_reasons`・`test_managed_switch` | managed 2b、flow の組込み | 保持（4.・4b(5)・9.） |
| J25 別操作の書式 | `agy_delegate/settings_decoders.py` の RULE（書式の根拠）、`managed_classification`、`managed_switch`、`permission_reason_cases` | managed 2b、flow の読取経路改訂 | 保持（4.・4b(5) の入力と理由） |
| J26 shell の前置き | `shell_prefixes`、`hook_launch_forms`、`test_support_hook_closure`、hook・gate の起動口、`test_managed_surfaces` | 起動口・閉包を変える後続工程 | 09b の検査を保持。起動口からの経路を9. に追記 |
| J27 字種と検査位置 | `outside_s_cases`、`worktree_layouts`、`permission_rules`、`managed_workspace`・`managed_permissions`・`managed_commands`・`managed_classification`・`managed_switch`、`test_managed_classification_unrecognized`・`test_managed_commands`・`test_managed_commands_rejected`・`test_managed_permissions`・`test_managed_requester_inputs`・`test_managed_switch`・`test_managed_workspace_preconditions` | managed 2b、flow・setup の組込み、後続の試験 | 保持（4b(6)・6.・9.） |
| J28 区切りと option 位置 | `managed_commands`、`command_rule_case`、`test_managed_commands_rejected` | managed 2b、docs の用法 | 保持（4.・9. と葉 CP の command） |
| J29 支援の自己検査 | `test_support_hook_closure`・`test_support_isolation`・`test_support_re2`、両 workflow、`issue_envelope/schema.py` | 後続2a、managed 2b の CI 観測 | 保持（7.・9.） |
| J30 module の行数 | `tests/agy_delegate/` 全56 file、`managed_*.py` 7件 | managed 2b、後続2a・2b の file 追加 | 保持（9.・10.） |
| J31 各段階の読取失敗 | `managed_switch`、`managed_baseline`、`settings_file_read`・`strict_json`、`global_settings_cases`、`test_managed_baseline`・`test_managed_baseline_record`・`test_managed_switch`・`test_managed_switch_replacement`・`test_managed_switch_write` | managed 2b、flow・setup の組込み | 保持（2.・4b(5)・9.） |
| J32 W の拒否と書かない条件 | `managed_workspace`・`managed_permissions`・`managed_switch`、`test_managed_requester_inputs`、`test_managed_switch` | managed 2b、flow・setup の事前検査 | 保持（2.・9.） |
| J33 permissions を除く baseline | `managed_baseline`、`permission_shape_cases`、`test_managed_baseline_inputs`、`test_managed_classification_unrecognized` | managed 2b、flow・setup の組込み | 保持（2.・4b(1)・9.） |
| J34 不正な native の拒否 | `managed_commands`、`permission_rules`、`test_managed_commands`、`permission_reason_cases` | managed 2b、flow の組込み | 保持（2.・4b(6)・9.） |
| J35 project/shared は bytes | `managed_baseline`、`settings_file_read`、`test_managed_baseline_inputs` | managed 2b、setup と flow | 保持（2.・4b(5)・9.） |
| J36 前提違反の案内 | `environment_preconditions`、`workspace_case`・`classification_case`・`switch_case`・`test_managed_permissions`、`working_directory`、`permission_rules` | managed 2b、後続の試験と実装 | 追記（J40 と9. の版の条件） |
| J37 distro の欠落 | `native_paths.py`、`managed_classification`、`managed_switch`、`settings_fixtures`、`test_managed_classification_unrecognized`・`test_managed_switch`、`test_managed_permissions`・`test_managed_requester_inputs` | managed 2b、flow の組込み | 保持（2.・4.・9.） |
| J38 baseline の必須鍵と時刻 | `managed_baseline`、`baseline_corruptions`、`test_managed_baseline_record`・`test_managed_baseline_inputs`、`test_managed_baseline_unsafe` | managed 2b、flow・setup の組込み | 保持（4.・9.） |
| J39 群の要素の型 | `managed_classification`・`managed_switch`・`managed_baseline`、`permission_reason_cases`、`permission_shape_cases`、`test_managed_baseline_inputs`・`test_managed_classification_unrecognized`・`test_managed_switch`・`test_managed_switch_replacement`・`test_managed_switch_write` | managed 2b、flow・setup の組込み | 保持（4.・4b(1)・9.） |
| J40 収集時の Python 版 | 試験と支援56 module、`agy_delegate/__init__.py`・`permission_rules.py`・`cohort_paths.py`・`image_source.py` | managed 2b の `cohort_paths` 流用、後続 WU の試験と依存の改訂 | 追記（J40・6.・9.、F-607-101） |
| 6. fixture の配置 | `worktree_layouts`・`workspace_case`・`managed_support` | managed 2b、flow・setup 2a の再利用 | 保持（2.・6.・9.） |
| 6. fixture の distro | `settings_fixtures`・`native_paths`、生成・分類・切替を担う新規 module | managed 2b、flow・setup 2a の再利用 | 保持（J32・J37、6.・9.） |
| 6. fixture の global と期待の管理形 | `settings_fixtures`・`command_rule_case`・`test_managed_surfaces`・`test_managed_permissions`、`managed_commands`・`managed_surfaces` | managed 2b、flow・setup 2a の再利用、docs の一覧照合 | 保持（2.・6.・9.）。期待の組立てに使う定数を明記 |
| 6. fixture の一時 home | `private_home`・`baseline_case`、`cohort_paths.py`・`image_source.py`・`managed_baseline` | managed 2b の流用、flow・setup 2a の再利用 | 保持（2.・6.・9.）。外す検査の範囲を明記 |
| 6. fixture の時刻 | `test_managed_classification`・`test_managed_baseline_inputs`、`managed_classification`・`managed_baseline` | managed 2b、flow 2a・2b で I7 を確認 | 保持（TD 18・24、6. と葉 CP I7） |
| 6. TMPDIR の字種 | `environment_preconditions`・`outside_s_cases`、`permission_rules.py`、両 workflow | managed 2b、後続の試験・CI 環境 | 保持（J27・J36、6.・9.） |
| 6. file 名の UTF-8 | `environment_preconditions`・`outside_s_cases`・`worktree_layouts`、両 workflow | 後続の fixture・CI 環境 | 保持（J36、6.・9.） |
| 6. Python の版 | `environment_preconditions`・`test_managed_permissions`・`working_directory`、両 workflow、J40 の収集時の4 module と実行時の依存 | managed 2b、後続の試験・依存・CI 環境 | 追記（J40・9.） |
| 6. symlink の作成 | `global_settings_cases`、03c・05a・15b・17g・19c・20c・22a・24e・24j/26d・25c・26b・29a の fixture、`cohort_paths.py`・`image_source.py` | managed 2b、flow・setup 2a の再利用、実行環境 | 保持（2.・6.・9.）。6. に 03c と 26d を補記 |
| 6. 置換時の inode | `test_managed_switch_replacement`・`switch_case`、`managed_switch` | managed 2b、flow・setup が呼ぶ置換 | 保持（2.・6.・9.） |
| 6. 実行 UID | `private_home`・`global_settings_cases`、`cohort_paths.py`・`cohort_private_io.py` | managed 2b の流用、flow・setup の一時 home の再利用 | 保持（2.・6.・9.）。6. の欄名を実際の前提に合わせた（K） |
| 6. 実 git | `worktree_layouts`・`test_managed_workspace`、両 workflow | 後続の fixture・CI 環境 | 保持（6.。01c が対象） |
| 6. POSIX の API | `private_home`・`managed_support`、`cohort_paths.py`・`cohort_private_io.py`、両 workflow | managed 2b、flow・setup の隔離支援の再利用、CI 環境 | 保持（2.・6.・9.） |
| 6. 環境変数の隔離 | `settings_fixtures`・`private_home`、`native_paths.py`・`cohort_paths.py` | managed 2b、flow・setup の生成・一時 home の再利用 | 保持（J17・J37、2.・6.・9.） |
| 7. 結果の Red と証拠 | `managed_support`、19 TC、個別 Red ログ、TestDesign | managed 2b の Green 化、後続2a の Red | 保持（7.・9.。今回再確認） |
| 7. 結果の専用・全体・支援の件数 | 全56 file、両 workflow、`tests/conflict_repair/test_verification_check.py` | managed 2b の CI 観測、後続2a で試験増加 | 保持（7.・9.。CI では同じ OID の件数を照合） |
| 7. 結果の版ごとの失敗（実行時の依存） | 公開の `managed_*.py` 7件と、参照側が読む `cohort_private_io.py`・`cohort_fields.py`・`native_paths.py`・`permission_paths.py`・`settings_file_read.py`・`strict_json.py` | managed 2b で作成・流用、flow・setup に組込み | 追記（9.。3.10 でも到達する import と、版の確認後の import を照合） |
| 7. 結果の検査と SHA-256 | `maintainability_lint`、`time_fixture_lint`、TestDesign、19 TC とログ | managed 2b、後続2a の結果 | 保持（7.） |
| 9. managed の実装、CP の理由と型 | 2. の7 module、`managed_support`、`baseline_case`、`private_home` | managed 2b | 保持（2.・4.・9.） |
| 9. flow の組込みと IT | `runner.py`・`runtime.py`・`cli.py`、2. の公開名、`cohort_paths.py`・`cohort_private_io.py`、共有の試験支援 | flow 2a・2b とその前の承認済み削除 | 保持（1.・9. とルート CP の改訂・削除一覧） |
| 9. setup の検査順・書込先 | `managed_workspace`・`managed_switch`・`managed_baseline`、`baseline_case` と `private_home`、setup の CLI | setup 2a・2b | 保持（2.・9.） |
| 9. docs の一覧と CI の観測 | `managed_surfaces`・`managed_commands`、`agy_delegate/README.md`、両 workflow | docs 2a・2b、managed 2b の独立レビュー、必要なら葉 CP が指定する後続 2b の独立レビュー | 保持（9. と葉 CP の operational_verification） |
| 2. passwd と directory 検査の引き方 | `private_home`・`baseline_case`・`test_support_isolation`、`cohort_paths.py`・`managed_baseline` | managed 2b、setup 2a の書き先確認 | 保持（2.・9.） |
| 2. 子プロセスの検査範囲 | `managed_support`・`test_support_isolation` と、検査対象を読み込む7つの新規 module とその依存 | managed 2b、flow・setup の呼出し・隔離支援の再利用 | 保持（2.・9.） |
| 2. 置換 API の引き方 | `test_managed_switch_replacement`・`switch_case`、`managed_switch` | managed 2b、flow・setup の書込・切替の呼出し | 保持（2.・9.） |

F-607-101 の recheck: J40 と9. に現行の4 module を明記し、この WU の `cohort_paths.py` の改訂と後続 WU の変更を同じ版条件に結んだ。追加の漏れは、収集後に初めて
import される新規 module とその推移的な依存にも、3.10 の条件が引き継がれていなかったこと。9. は 3.10 で到達する経路を対象に加え、条件を変える場合の文書と期待の同期を明記した。
ルート CP の削除15件と、収集時4件・参照側で追加された既存6件に重複は無い。対象になる 2b の実物は 2b で確かめる。
J18・J19・J26 は起動口や import の変更を 09a・09b で検査できる。9. の E の引き継ぎにも、定数と README の照合に加え、閉包の入力が変わる経路を明記した。

### 3.7 (10) 入力の型と検査段階の照合（K）（:576〜:598）

4b(1) の入力表21行と構造表7行、4b(5) の入力×理由44行、4b(6) の字種表6行、6. の前提表9行の計87行を、試験から fixture へたどって照合した。
入力×理由は既存の43行を照合し、24e の baseline 照合を1行補った。
(9) の作業ツリー外 `r40c/` にある `classify_inputs.py` で実際の入力関数を読み込んだ。出力は `input-types.log`。道具とログは commit しない。
初回の `first-run/classify_inputs.py` と `first-run/input-types.log` も確認した。不在層の SHA-256 を null の条件として分けた集計は再実行分を使う。
JSON の原 bytes・file の状態と、読めた値の `type` を集計した。構文・UTF-8・重複・file 種別を先に分け、
object になった値は鍵の有無・欄の型・文字列の形・欄どうしの条件に分けた。`bool` と `int` は別に数え、欠落と `None` も区別した。
検査の期待は、分類・切替前の読取・書込前の読取・置換後の読み直し・baseline の記録または照合で、各 TC が求める理由・例外・成功を読み合わせた。
配置・OS・版などの行は、fixture の生成箇所、前提の確認、実行ログから照合した。

- 25b の151入力。うち `global_other_sha256` は欠落1件、文字列以外7件、文字列の形6件。文字列以外7件は整数2・真偽値2・null・配列・object。
  空文字列は文字列の形の6件に含まれる。実在と不在の層で `exists` の型違いは計28件。層の `sha256` は、実在なら文字列以外の型12件と文字列の形12件、不在なら null の要件で24件を拒む。
  実在の null と不在の正しい64桁の4件は、片方の欄だけを変える両向きの食い違い。protocol の型違いは6件。整数の `2` は別版1件。
- 読めない global の20入力は、不在・directory・symlink が3件、構文と UTF-8 が2件、重複が10件、非 object が5件。baseline の最上位も非 object は5件。
  数値の入力はいずれも整数で、JSON number の代表。表の「各 JSON 型」を実際の5種類の列挙に直した。permissions の形の60入力のうち、非 object は5件、
  群が list でないのは29件、list の要素の型違いは15件。残る11件は欠落1件、空の object または全群が空の2件、余分な規則8件。［訂正（round 43、F-607-110）: この60件は `permissions_shape_documents` に管理形を渡した場合の集計で、19d（別の P の管理形）と 22a（W の管理形）の入力に当たる。24g は baseline の form（deny が空）を渡すので59件で、群が list でないのは28件。根拠は `r43c/input-counts.json`］
  `useG1Credits` の6入力は欠落・bool 2件・int・str・NoneType。切替の20a は切替後に分類して形を確かめるので、入力表の「切替の前後の分類」を「切替後の分類」に直した。
  読めない global の行は、事前の読取と置換後の22a、baseline 照合の24e を明示した。
- 6. の UID の行は実行 UID を制限しない試験を「root で実行しない」という前提として掲げていた。通常 file・安全な権限など、実際の検査を維持して行名を改めた。
  symlink の行に 03c と 26d を補い、fixture の説明は、管理形の組立てに E・G の定数も使うことと、home の差替えが `ancestor` policy の `_check_directory` に掛かることを明記した。
- F-607-102 の recheck: 構造表の `global_other_sha256` 行で空文字列は文字列の形に、`0`・`false`・`null`・`[]`・`{}` は型の違反に入っている。
  project・shared の行でも空文字列と型違いを分け、不在の層に非 null を入れたときは null の要件で拒むことを明記した。照合した試験と入力の bytes は同じ。

### 3.8 (11) 説明・対称箇所・試験参照・保存先の照合（L〜O、round 41）（:600〜:630）

道具とログは作業ツリー外（`/tmp/claude-1000/-home-hiras-ws-claude-review-system/1fab2f31-0aab-41de-a793-abf90537b06f/scratchpad/r41c/`。commit しない）。
`audit.py` は Python の AST と tokenize で docstring・コメント・試験の識別子を取り出す。`source-prose.tsv`・`case-index.tsv`・`references.tsv`・`j-dependencies.tsv` と集計の `audit.log` を保存した。
`check_assets.py` の保存先照合は `artifacts.tsv`・`artifacts.log`。文書の初回の是正には `update_design.py` を使った。試験と lint は `run_checks.py`、
`checks-summary.log`・`red-summary.log` と各出力（`discover.log`・`discover-py310.log`・`support.log`・`maintainability.log`・採り直した個別 Red 6件の控え・`time-fixtures.log`）。

- **(L)** 全56 file の module docstring 56件、class 2件、関数・メソッド175件、コメント4件の計237件を列挙し、本文を宣言・呼出し・assert と UT-TD に照らした。
  F-607-103 の再確認では、`settings_fixtures.py` と 6. は、コマンドの正規表現が `managed_commands.read_only_command_rules`、E・G が
  `managed_surfaces.EXECUTION_SURFACE_PATHS` と `AGENT_INSTRUCTION_PATHS` に由来する点で実際の `require_attr` と一致した。独立の検査を 11〜13・07〜09・14b で確認した。
  14a の module 説明も出所を明記した。共有理由の 22a での利用、Red 支援の公開属性欠落、global fixture の同値重複と型、13c・17g・17i・19b・19d・20b・22a・22b・24g の説明を実際の入力や期待に合わせた。
  round 40 の (I)・(K) は章・表と入力生成を起点とし、支援 module の説明とメソッドの docstring・行内コメントを独立に列挙しなかったため、節の修正がソース内の説明まで届かなかった。
- **(M)** `git log` で round 37 の引き継ぎから round 40 の是正完了までの7 commit を確認した（`history.log`）。UT-TD を変えた5 commit の親との差を
  `git diff --unified=0` で保存した（`ut-td-f4bf0599.diff`・`ut-td-cc005319.diff`・`ut-td-954a83a7.diff`・`ut-td-d600b8f4.diff`・`ut-td-26ac08af.diff`）。
  計195 hunk（追加580行・削除233行）を読み、同じ入力と扱いを記す 2.・3.・4.・4b を試験まで結んだ（`symmetry.tsv` の13項目）。
  F-607-104 の再確認では、書込の2. と J13、記録・照合の2. と J33、J39 の参照先、TD 17・19・20・22・24・26、4b(1)(5)(10) を突き合わせた。
  `shapes.py` で共有 fixture の60入力を再集計した（`shapes.log`）。管理形から作った入力は欠落1、空2（空 object と全群が空）、非 object 5、非 list の群29、文字列でない群の要素15、余分な規則8。
  この集計は管理形を渡した場合で、19d・22a の共有入力に対応する。24g は既定の deny が空なので、非 list の群は28件、全体は59件（4b(12)）。
  分類・切替で群の型や群の要素の型を拒む 17i・20c と、書込・記録・照合でそれを受け付ける契約を対応させた。
  ほかに、2. のコマンド生成の相対 native、4b(1) の切替側の別 P の読み直し、4b(5) の18a・20f が4理由を検査する説明を実試験に合わせた。
  代行が差分を確かめた際、4b(5) の 19d の行だけが欠落・空 object・全群が空を挙げていなかった（19d は `permissions_shape_documents` を使い、24g・22a と同じ入力の種類）ので、代行が同じ列挙に直した。
  round 38・39 は追加した入力の試験経路を追い、round 40 は変更する表の行を個別に照合したため、同じ入力を受ける公開関数・判断・TD の列挙を一組として比較できていなかった。
- **(N)** UT-TD 全文から file 名と試験番号付きの行を抽出し、TD 29件・22 file・106メソッドと突き合わせた。番号は107件（24j と 26d は同じメソッド）。
  3. の各 file と番号、module docstring の TD、メソッド docstring の番号とメソッド名が対応する。番号の範囲、TD だけの参照、file 名だけの表や段落も読んだ。
  F-607-105 の再確認では、4. の J1〜J40 が名指す試験を 3. と AST で引き、4b(9) の40行と照合した。J4 は02cの file を加え、J6 は02a・02bの file に訂正した。
  J7・J11〜J13・J21〜J24・J26〜J27・J31〜J33・J37〜J39 にも、本文が名指す試験 file を補った。6. を引く4b(9) の symlink の行は、6. の前提表と同じ試験番号にそろえた。
  round 40 は公開名から依存を逆引きし、章の件数や file の存在を確認したため、存在する別の file を指した場合や同じ判断の複数 file の抜けを検出できなかった。
- **(O)** 文書中の path と file 名を抽出し、repo 内の支援・道具、Red ログ19件、作業ツリー外の道具・ログ・directory 93件を実在照合した。
  F-607-106 の再確認では、round 40 の初回と再実行分を読み、4b(9) に AST 集計・import 記録・実行ログ、4b(10) に入力分類の道具とログを、同じ `r40c/` の保存先と対象 file を添えて記した。
  8. には保存されていた過去の参照実装・変異の道具・結果の置き場を補った。実行中の fixture と 2b 以降に作る成果物の path は用途を記し、保存済みの証拠の一覧と区別した。
  round 39 は自分が使った scratchpad の置き場を明記したが、round 40 は AST や実行結果の値を成果物に移す際に、各 file と保存先の対応を記録していなかった。

### 3.9 (12) 件数・変異測定・説明範囲の照合（P〜R、round 42）（:632〜:661）

道具とログは作業ツリー外の `/tmp/claude-1000/-home-hiras-ws-claude-review-system/1fab2f31-0aab-41de-a793-abf90537b06f/scratchpad/r42c/` に置いた（commit しない）。
`audit_documents.py` は着手時と是正後の全件を `before-P.tsv`・`after-P.tsv`、`before-Q.tsv`・`after-Q.tsv`、`before-Q-table.tsv`・`after-Q-table.tsv`、
`before-R.tsv`・`after-R.tsv` と `before-audit.log`・`after-audit.log` に出す。`count_reference.py` の出力は `reference-counts.json`。
`r40c/classify_inputs.py` を `r42c/reference/` の現行の試験で再実行した出力は `fixture-counts.log`。`scope_evidence.py` は `docstrings.log`、`evidence.py` は `evidence.log` を出す。
`recheck_findings.py` は是正後の件数・範囲・検出と TestDesign の差分を確かめる（`recheck.log`）。
`run_checks.py` の終了コードは `commands.log`、各出力は `r42-discover.log`・`r42-support.log`・`r42-maintainability.log`・`r42-time-fixture.log`。

- **(P)** UT-TD 全文と TestDesign の TOML を読み、数と表の列を位置付きで抽出した。着手時は5,324数値トークンで、入力83・変異測定159・実行結果162・道具出力131・過去の記録108・その他4,681に分類した。
  その他は章・試験・変異の番号、版・仕様値、hash など。生成関数と参照実装の `subTest`、変異結果、個別 Red と実行ログ、(G)・(J)〜(O) の保存出力、実ファイルの物理行数を照合した。
  F-607-107 の再確認では、現行の試験を入れた一時コピーで、13d の添字3〜6の各205件と短い native の205件を実測した。字種 S の外1,025件と固定7件で計1,032件となり、M111 の 13d(1032) と一致する。
  13d の記述を直し、J27 にも distro の2つの形を明記した。round 38 の820件は添字3〜6の置換だけを数えており、round 39〜41 は短い native も含む総数と 4b(6) を照合していなかった。
  また、`permissions_shape_documents` の生成と実行を突き合わせた。19d は共有入力60件と `useG1Credits` 6件、22a は共有入力60件を含む168件を書込・切替ごとに使う。
  24g は基準の deny が空なので、deny の規則を鍵にした object を生成せず、非 list の群は28件、共有の種類を試す入力は計59件となる。
  baseline は permissions を除いて照合する（J33）。24g に管理形の deny を使って入力を追加する案は、群が非 list の既存の入力で J33 の扱いを確かめられるため採らなかった。
  round 40・41 は管理形を渡した fixture の集計を 24g にも当てはめていた。TD 22・4b(1)(5)(8)(11) を実際の入力範囲にそろえた。［補記（round 43、F-607-110）: round 42 が書き足した 4b(8) の「24g の allow」は 24g の object の鍵が W の規則であると読めるままで、4b(10) の60件と J39 の「19d・22a・24g も同じ入力を使う」も対称箇所として残っていた］
- **(Q)** 着手時の変異番号・検出・等価・recheck の記述230箇所を抽出し、現在の測定との対応と履歴の時点を確認した。8. の M62〜M173 は M100 を除く111変異・157試験別結果。
  M162 までは `r39c/remeasure-results-all.json`、M163〜M168 は定義修正後の `r39c/remeasure-163.json`、M169〜M173 は round 39 の UT-TD を使い、FAIL と ERROR の合計を表の括弧と往復で照合した。
  M62・M73・M81 の各変異の行に 20f の FAIL（順に2・1・2）が無かったため補った。20f の検出は、round 36 の是正（d9a377ce）から表の「M62・M73・M81 の測り直し」の行に載っていた。round 36〜39 は入力を共有へ移した後の 20f も測ったが、各変異の行には共有へ移す前の試験の記録だけが残っていた（round 39 は記載済みの括弧の更新で見落とした）。［訂正（round 43、F-607-109）: 元の文は「M62・M73・M81 では 20f の FAIL（順に2・1・2）が表から漏れていたため補った。round 37 は共有入力で20fも測ったが、表には旧記録の試験だけが残り、round 39 は記載済みの括弧の更新で見落とした。」で、20f が表のどこにも無かったと読めた。漏れていたのは各変異の行だけで、round 42 の照合（`r42c/before-audit.log` の Q の差、`r42c/before-Q-table.tsv`）も変異番号の行だけを比べていた。根拠は `git log -S "M62・M73・M81 の測り直し |"`（d9a377ce）、`r36/mutations-result-refactor.txt`、`r37c/mutations-result.txt`、`r38/final37.txt`、`r39c/remeasure.txt`］
  F-607-108 の再確認では、15b の M65 が round 39 で FAIL・ERROR とも0件で、J34 と検査が重なる等価な変異であることを表・段落・TestDesign の verification で照合した。
  408件は J34 を加える前の round 35 の測定と明記した。round 36 以降は表とその近くの説明を更新し、表の後の旧記録を残していた。［補記（round 43、F-607-109）: M65・M72 の行とその近くの説明を更新したのは、J34 を足した参照実装で M65・M72 を初めて測り直した round 38 から（round 37 の是正 cc005319 の表の M65 の行は round 35 の値 15b(408) のまま）］M01〜M61、F-607-70、F-607-98 の9,863件にも時点を明示した。
- **(R)** `git show 00e98a58 -- tests/agy_delegate` の変更を AST で引き、docstring 16件を照合した。着手時の UT-TD と TestDesign から、指定の14対象と同じ差分にあった20bを含む15対象の候補300箇所（延べ647対応）を抽出した。
  F-607-107 の再確認では、13c の3入力と2種類の照合を読み合わせ、4b(6) の12c の参照・TD 13・6. を、ホスト名・distro・path 要素の `.` の置換にそろえた。
  17g の読取・解釈失敗と SHA-256、17i の型違い、19b・19d・24g の形、22a の共有入力と読取・解釈失敗、22b の差の併用、20b の個別・併用は、2.・3.・4.・4b 各表・6. と照合した。
  TD 14 と 6. に `settings_fixtures` と `test_managed_permissions` の期待の出所を示し、`classification_reason_inputs` の22aでの再利用、`global_settings_cases` の同値・異値の重複と型、`managed_support` の module・公開属性の取得を冒頭・4b・6.・7. に照合した。
  7.・8. の実行結果と検出の記述も対応する試験に照らした。round 41 は docstring と 6. を主に照合し、同じ試験を指す TD・別行の参照・各呼出し元での生成範囲まで追っていなかった。

round 42 の変更は UT-TD と TestDesign。試験と支援の全56 file は着手時と同じ bytes で、docstring を除いた AST は round 39 と一致した。
個別 Red ログは着手時の bytes を使い、TestDesign の19組の SHA-256 と一致した。変異の検出は round 39 の実測を引き継ぐ。

## 4. 5.〜7. の測定の時点と round ごとの再確認

- 5. の冒頭（:665）の測定の時点: 「branch `issue-607-agy-daily-use` の round 39 の是正後の作業ツリー（着手時 HEAD `18cd2107` に round 39 の変更を足したもの。09b が通る）で、起動口から求めた閉包は CP の19件と集合として一致した」。
  :669 の「F-607-69 の是正（既知でない前置きの後の起動を辿る。J26）の後も、実リポジトリの hook にその形は無く、閉包は変わらない。」。
- 6. の実行環境の前提の Python の行（:715）の括弧: 「（round 39 で `contextlib.chdir` を `working_directory.py` に替えた。試験と支援の全56 module と、収集時に読む agy_delegate の4 module を 3.10 で確認した。4b の (H)・(J)）」。
- 9. の CI の項（:998〜:1000）の「…`Run agy_delegate test suite (Issue #607)`（…）を足した。」（round 29 の是正 615291fa）。

### 4.1 7. の round ごとの結果（:725〜:727、:751〜:768）

round 39 の是正後、19 TC すべてのログを `python3 -B -m unittest tests.agy_delegate.<TC の stem> -v`（repo root、Python 3.12.3）で採り直した
（TC の bytes を変えていない TC も、作業ツリーの path と支援 module の行番号が traceback に出るので採り直した）。各終了コードは1。失敗の理由はすべて
`implementation_missing: agy_delegate.<対象の module>` の AssertionError。

TC 19件で92試験のうち FAIL 91件、通る1件（09b）。ERROR・収集失敗・skip は0件。
`python3 -B -m unittest discover -s tests/agy_delegate` は終了コード1。106試験のうち FAIL 91件・ERROR 0件・収集失敗0件・skip 0件。
Python 3.10.20 で同じ discover を実行すると、106試験のうち FAIL 91件（`environment_precondition_unmet` 55件、残りは `implementation_missing`）・ERROR 0件・収集失敗0件（J40）。
round 40 でも Python 3.12.3 と 3.10.20 で上の件数と失敗理由を再確認した。3.9.25 では収集失敗19件（J40）。
通る15件は 09b と、`test_support_hook_closure.py` の7件、`test_support_isolation.py` の3件、`test_support_re2.py` の4件（`-p 'test_support_*.py'` で14件 OK）。
本体を使う試験は対象を遅延 import する。明示的な取得や fixture の共通呼出しがあり、commands と置換の試験は setUp で取得する。この Red では未実装の FAIL は試験ごとに1件だった。
`require_module` は `ModuleNotFoundError` の名前が対象と一致するときだけ変換する（対象が在って import の中で別の例外が出れば、そのまま ERROR になる）。`require_attr` は取得した module に公開属性が無い場合も `implementation_missing` にする。
round 39 の既存の agy_delegate の試験は `python3 -B -m unittest discover tests -p 'test_agy_delegate_*'` で251件 OK。CI の検査は `python3 -B -m unittest tests.conflict_repair.test_verification_check` で8件 OK。
`python3 -m time_fixture_lint check` は違反0件。いずれも終了コード0。
`python3 -B -m unittest discover -q tests` は3694試験 OK（skip 0件、942.997秒、終了コード0。round 39 の試験の変更の後に実行）。tests/agy_delegate はこの discover には入らない（J2）。手元の結果であり、PR の CI の結果ではない。

`python3 -m maintainability_lint check` は違反0件・既存の受け入れ済み負債44件（終了コード0）。
round 42 の専用 discover は Python 3.12.3 で106試験、未実装の FAIL 91件（終了コード1）。ERROR・収集失敗・skip は0件。支援の自己検査14件は通過し、両 lint は違反0件（終了コード0）。19組の TC・Red ログの SHA-256 と TestDesign の canonical bytes を照合した（4b(12)）。
round 41 の専用 discover は106件。既定の Python では未実装の FAIL 91件、3.10.20 では未実装36件と前提違反55件。双方とも ERROR・収集失敗・skip は0件。支援の自己検査は14件通過し、両 lint は違反0件。
docstring を変えた6 TC は個別 Red を採り直した。6組の TC とログの SHA-256 を更新し、TestDesign の19組を実ファイルと再照合した（4b(11)）。
round 40 でも両 lint は違反0件。TC と個別 Red ログは round 39 のまま使用し、実ファイルから再計算した SHA-256 は19組すべて TestDesign と一致した。
`python3 -m issue_envelope --repo . check` は、UT-TD に HEAD の bytes との一致を求めるので、この是正を commit した状態で実行して確かめる。その結果は同じ commit のこの節には書けず、
test-writer の完了報告に記録する。

## 5. 8. の参照実装と測り直しの経緯（:772〜:808、:950〜:966）

過去の参照実装・道具・ログは 4b の `r39c/` と同じ作業ツリー外の scratchpad に置いた（commit しない）。
round 36 は `r36/reference/`・`r36/mutations.py`・`r36/mutation-logs/`・`r36/mutations-result.txt`（改訂後は `mutations-result-refactor.txt`）。
round 37 は `r37c/reference/`・`r37c/mutations.py`・`r37c/mutation-logs/`・`r37c/mutations-result.txt`。
round 38 は `r38/reference/`・`r38/mut35.py`・`r38/mut37.py`・`r38/mut38.py`・`r38/m38-mutation-results.json`（旧試験の比較は `r38base/`）。
一時 directory の字種の確認で使った TMPDIR は `r37c/tmp+plus/`、出力は `r37c/ref-tmpdir-plus.txt`。
実行中に fixture が作る directory は `tempfile.TemporaryDirectory` が実行時の TMPDIR 配下に割り当て、試験の cleanup で片付ける。
round 36 は作業ツリー外の一時コピーで、round 35 の最小の参照実装（依頼元、実行面と指示文、コマンド、管理形、分類、切替、baseline）に2点を足して動かした:
`read_only_command_rules` の native の検査（J34）と、baseline の照合を層ごとに行い読めない層にその層の理由を返すこと（J35）。
round 37 は、round 36 の参照実装（参照実装の module は変えていない）を作業ツリー外の新しい一時コピーに写し、round 37 の `tests/agy_delegate/` を入れて動かした。
参照実装の `python3 -B -m unittest discover -s tests/agy_delegate` は106試験がすべて通った（Python 3.12.3 と 3.13.14。終了コード0）。
M95 以降は1件ずつ参照実装に適用し、指定した試験だけを実行した。round 37 では M95〜M99・M101〜M120 と M62・M73・M81 も round 37 の試験で測り直した。
round 36 の値と違うのは、入力を共有する 20f・22a のサブケースが増えた M118〜M120 だけで、表は round 37 の値にした。
表の括弧は FAIL か ERROR になったサブケース数（通常の FAIL も1件と数える）。round 37 の時点では M01〜M94 と F-607-70 に先行 round の実測記録を使っていた。
M100 は欠番である。round 36 の変異の道具の変異の定義（M62・M73・M81・M95〜M99・M101〜M120）に M100 は無く、M100 のログも結果の行も無い
（2a 審査 round 37 の後に、道具の定義・ログの directory・結果の file を読んで確かめた）。番号を飛ばしただけで、測っていない変異や検出できなかった変異ではない。
round 37 で足した変異は M121 以降の番号にし、M100 は使っていない。
round 38 は round 37 の参照実装（module は変えていない）を作業ツリー外の新しい一時コピーに写し、round 38 の `tests/agy_delegate/` を入れて Python 3.12.3 で実行した。106件すべてが通った。M143〜M162 は、変異ごとに対象 module の一箇所を書き換えた一時コピーを使い、表の試験で20件すべてを FAIL として検出した。ERROR は0件。
round 38 は、試験の入力を変えたので M62〜M99・M101〜M142 も round 35 と round 37 の変異の道具で測り直した（M01〜M61 と F-607-70 は過去の実測記録のまま）。round 38 の時点の M62〜M142 の括弧のうち round 37 の値から変わった行は M74・M77・M78・M79・M87・M91・M111・M113・M118・M122・M134・M141（入力の追加と名前付けでサブケース数が変わった）と M65・M72。［補記（round 43、F-607-109）: M65・M72 の「round 37 の値」は round 37 の時点の表の値で、round 35 の実測（round 37 は M65・M72 を測っていない）。round 38 の測り直しで 15b・15c では検出しない等価な変異と分かり、括弧を変えた］
測り直しで、Codex 実行者の変更により2件の検出が失われていたことが分かり、代行が試験を直した: M79 は 12c から N の字種の入力を 13d へ移したことで検出されなくなり、12d に N の1要素だけを別名にした path を足して検出に戻した。M116 は 17j・20c の不正な distro を環境だけの変更に置き換えたことで検出されなくなり、環境と N の両方を変える形を戻して両方を残した（4b(1) round 38 の (D)）。
15b の M65 と 15c の M72 は、round 38 の測り直し（round 38 の試験と、比べるために同じ参照実装へ入れた round 37 の試験（`r38base/`）の両方）と round 39 の測り直しで検出しない。round 37 は M65・M72 を測っていない（上の段落の round 37 の測定範囲）。round 37 の試験でも同じ結果なので、round 38 の試験の変更による後退ではない。［訂正（round 43、F-607-109）: 元の文は「round 37・38・39 の測定で 15b は M65 を、15c は M72 を検出しない。」で、round 37 が M65・M72 を測ったと読めた。round 42 がこの段落を書き直す前の文（00e98a58 の :756「round 37 の試験でも同じ結果で（同じ参照実装で round 37 の試験を入れて測った）、round 38 の変更による後退ではない」）の測定の時点と根拠に戻した。根拠は `r38base/M65-15b.txt`・`r38base/M72-15c.txt`（round 37 の試験で ok）、`r38/M65-15b.txt`・`r38/M72-15c.txt`（round 38 の試験で ok）、`r39c/remeasure.txt`（round 39 の試験で 15b・15c は未検出）］round 36 で参照実装に足した `read_only_command_rules` の native の検査（J34。distro の字種と native の全体の字種 S を見る）が、変異で外した検査と同じ入力を断るため、この参照実装では結果の変わらない等価な変異になっている。M65・M72 の 17j・20c は同じ検査の `ValueError` による ERROR で検出される（round 35 は FAIL だった）。
round 39 は round 38 の参照実装（module は変えていない）を作業ツリー外の新しい一時コピー（`/tmp/claude-1000/-home-hiras-ws-claude-review-system/1fab2f31-0aab-41de-a793-abf90537b06f/scratchpad/r39c/reference`）に写し、
round 39 の `tests/agy_delegate/` を入れて実行した。Python 3.12.3 で106件すべてが通った。Python 3.10.20 では、依頼元を一時 directory の下に作る55試験が `environment_precondition_unmet` で失敗し、
他の51試験は通った。ERROR・収集失敗は0件（round 38 の試験では、`contextlib.chdir` を import する3 TC が収集失敗の ERROR 3件になり、実行した97件のうち43件がこの理由で失敗していた）。
Python 3.9.25 では収集失敗の ERROR が19件（J40 で約束しない）。
M62〜M99・M101〜M162 を round 39 の試験で測り直した。round 35・37・38 の道具の定義を読み、置換は import せずに file から作り、最初に現れた順に import して当てる道具（4b の `r39c/` の `remeasure.py`・`remeasure_child.py`、定義は `defs/`、出力は `remeasure-results-all.json`・`remeasure-163.json`。commit しない）で測った。
下の表の M01〜M61 は round 35 までの実測記録、8. の末尾の F-607-70 の段落は round 29 の実測記録。M62〜M99・M101〜M162 は round 38 で検出した変異をすべて round 39 でも検出した。M65 の 15b・M72 の 15c・M79 の 12c を検出しないのは round 38 と同じ（上の段落と M79 の行）。
表の M62〜M162 の括弧は round 39 の測り直しの値で、round 38 の値から変わった行は、入力を足した M65・M70・M77・M97・M113・M115・M118・M150・M151（サブケース数が増えた）。
M163〜M173 は round 39 で足した変異で、表の試験ですべて検出した（ERROR で検出するのは M171 だけ）。round 38 の試験（`18cd2107`）で同じ変異を測ると、M163〜M166・M169・M171・M172 は検出されず、
M170 は 22a で検出されなかった。M167・M168・M173 は round 38 の試験でも検出した（読み方を変えた変異として (G) の族から採った）。4b の (G) の137変異の結果は 4b に書いた。
作業ツリーの専用 discover・既存の試験・lint の結果は 7.。
round 42 は現在値の照合に M62〜M162 は `remeasure-results-all.json`、M163〜M168 は定義確定後の `remeasure-163.json`、M169〜M173 は round 39 の表を用いた（4b(12)）。
round 41 は UT-TD・TestDesign と docstring の是正。支援5件と TC 6件を、着手時と docstring・コメントを除いた AST で比較して一致を確認した。
試験入力・期待・assert は同じなので、変異 M62〜M173 は round 39 の実測記録を引き継ぐ。
round 40 は文書の是正で TC・支援 module の bytes を維持した。M62〜M173 の検出記録は round 39 の実測を引き継ぐ。M174 以降の追加と変異の測り直しは行っていない。
round 39 の参照実装の一時コピーで専用 discover を再実行した。Python 3.12.3 は106件 OK、3.10.20 は106件中55件が `environment_precondition_unmet`、51件 OK、ERROR・収集失敗・skip は0件。
変異を当てる道具は、同じ module に複数の書換えを当てると最後の書換えだけが残る作りだった。round 36 では同じ module の書換えをまとめて当てるよう直してから測った
（直す前に測った M98・M99 は、書換えの食い違いによる TypeError・NameError で失敗していた）。round 35 の M62〜M94 は1つの module に書換えが1つだけなので、この影響を受けない。

round 37 の F-607-93 の recheck: M121（読み直しで write_root を W と比べない）と M122（allow の群の集合だけを比べる）の両方で 22a が失敗した（上の表）。
round 37 の F-607-94 の recheck: M123（分類が `os.environ["WSL_DISTRO_NAME"]` を引く）で 17j と 20c の distro の欠落の subTest が `KeyError` の ERROR になった。
F-607-95 の recheck: M100 の扱いを上の段落と表の行に書き、TestDesign の verification も同じ書き方にした。
round 38 の F-607-96 は M143 で再確認した（round 39 も同数）。別の P（既存・不在）の2入力を、書込・切替それぞれで見逃すため 22a の4部分ケースが FAIL になった。
round 38 の F-607-97 は M144 の `missing-protocol` と M145 の `missing-global_other_sha256` でそれぞれ 25b が FAIL になった。M146〜M151 も対応する欠落・型・値の部分ケースで FAIL になった。
round 38 の F-607-98 では 24b・25b の名前が変えた入力を示すことを読み合わせた。全75か所の `subTest(` を確認し、参照実装の106試験で採った9,863件の名前は、同じ試験内で重複0件、アドレスの表示0件だった。
round 39 も全75か所の `subTest(` の名前を見直した（足した入力は変えた欄・状態・位置を名前にした）。参照実装の106試験で採った11,179件の名前は、同じ試験内で重複0件、アドレスの表示0件（4b の `r39c/` の `subtest_names.py`。commit しない）。
F-607-99 の recheck: M163（exists を `is True` で読み型を確かめない）と M164（不在の層の sha256 を `if entry["sha256"]:` で判定する）の両方で 25b が失敗した（上の表）。
round 38 の試験ではどちらも検出されなかった。
F-607-100 の recheck: 3つの TC（permissions・requester_inputs・workspace_preconditions）に `contextlib` の import は無く、相対 path の試験は `working_directory.py` で cwd を変える。
UT-TD 6. の Python の行・J36・J40・4b(3) は、3.10 と 3.9 以下の現れ方を書く。Python 3.10.20 の実行は上の段落のとおり（収集失敗0件）。
F-607-91 の recheck（round 37 で測り直した）: TMPDIR を `+` を含む directory にして参照実装で `discover -s tests/agy_delegate` を実行した。依頼元を一時 directory の下に作る55試験
（workspace 15・permissions 6・classification 17・switch 14・requester_inputs 3）が `environment_precondition_unmet: 一時 directory の path ... が字種 S の外の文字を含む。TMPDIR を ... にして実行し直す`
で失敗し、他の51試験は通った。`ValueError` など前提の不成立以外の理由で失敗した試験は0件。
F-607-92 の recheck: `permission_reason_cases.py` の docstring と 4. の J11・J23 の行に「暫定」の語は無い（4b(4)）。

round 35 の参照実装では 15b が M65 を408件で検出した。round 36 で J34 を参照実装に追加した後に 15b で M65 を測ったのは round 38（round 38 の試験と round 37 の試験）と round 39 で、どれも M65 が等価となり、検出は0件。［訂正（round 43、F-607-109）: 元の文は「round 36 で J34 を参照実装に追加した後、round 37・38・39 の 15b では M65 が等価となり、検出は0件。」。round 37 は M65 を測っていないので、上の等価な変異の段落の訂正と同じに直した］11〜13 と 28a〜28d では許可する入力が通ることを確かめた。

8. の表（:810〜:948）は本文に残し、round の経緯を述べる語句だけを外した。外した語句と行を写す。

- M65 の行（:839）の括弧: 「17j・20c は ERROR（round 39 で存在しない P の祖先・中間の位置を足し410から増えた）、15b は等価な変異で検出しない（上の段落）」。
- M72 の行（:846）の「（上の段落）」は、本文では等価な変異を表の前の段落に書いたので「（表の前の段落）」にした。
- M79 の行（:853）: 「12d(2)（round 38。12c は N の字種の入力を 13d へ移したので検出しない）」。
- M87 の行（:861）: 「round 38 で不正な UTF-8 の入力を有効な JSON の文字列の中の1バイトに替えたので、どれも配列の global の1件で検出する。」。
- M109 の行（:883）と M111 の行（:885）の「（round 35 の参照実装の挙動）」。本文は「J35 を足す前」「J34 を足す前」の参照実装の挙動と書いた。
- M119 の行（:893）: 「余分な deny を見逃す（17f の入力を共有へ移した後の測り直し。M19 と同じ種類）」。
- 「M62・M73・M81 の測り直し」の行（:895）: 「| M62・M73・M81 の測り直し | 同じ壊し方を、入力を共有へ移した 17b・17d と 20f で測り直した | M62: 17b(2)・20e(2)・20f(2)。M73: 17d(1)・20f(1)。M81: 17b(2)・20f(2) |」。
  round 36 の是正（d9a377ce）が足した行で、round 42 の是正が M62・M73・M81 の各行に 20f を補った後は各行と同じ値になったので、round 43 で本文の表から外した。

## 6. TestDesign の verification の元の項（fb6a7fc7 の `test_design/TD-607-managed.toml`）

round 43 の整理で、verification を現在の検証の事実だけに書き換えた。元の20項を並びのまま写す。

1. E の Python package は起動口から求めた閉包が葉 CP の19件と一致（09b が通り、19件を定数に持つ参照実装で 09a が通る）。CI 自体の観測は葉 CP の operational_verification に従い、2b の独立レビューで行う。
2. TC 19件・92試験。round 39 の是正後に個別 Red ログをすべて再採取し、TC とログの SHA-256 を照合。専用 discover は106試験、FAIL 91件はすべて implementation_missing: agy_delegate.managed_*、ERROR・収集失敗・skip は0件。09b と支援の自己検査14件が通過。Python 3.10 でも収集失敗・ERROR は0件（FAIL は environment_precondition_unmet 55件と implementation_missing 36件）。
3. round 37 の F-607-93〜95 を是正。F-607-93: 22a の読み直しに、別の依頼元 P（既存・不在）の完全な管理形と 17a〜17f・18a の全入力を書込と切替の両方で足し（readback_cases.py）、同じ集合なら並び・重複・空 ask の省略を成功とする 22b を足した。F-607-94: WSL_DISTRO_NAME の欠落を 17j・20c で試し（J37。空と同じ unrecognized で書かない）、UT-TD 4b(1) の表と段落を試験に合わせた。F-607-95: M100 は round 36 の変異の道具で定義していない欠番（ログも結果の行も無い）で、測っていない変異ではないことを UT-TD 8. の段落と表の行に書いた。
4. round 37 の作り手の判断 J37 は WSL_DISTRO_NAME の欠落を空と同じに扱う。round 38 は J38 で recorded_utc の鍵を要求し、読取時の値の形は固定しない。J39 では文字列でない群の要素を unrecognized で断る。作り手の判断の根拠は FBK-20261208-ロック待ちの細部は実装で決める と UT-TD 4.。読み直しで permissions 以外だけが変わった場合は固定しない（UT-TD 4b(1)。どちらの読みでも設定は W の管理形のままで、run は baseline 再照合で止まる）。TestDesign に未決の owner 判断は無い。
5. round 37 の参照実装による実測は UT-TD 8.。106試験は Python 3.12.3 と 3.13.14 で全件通過し、M95〜M142（M100 は欠番、残る47件）と M62・M73・M81 の再測定をすべて検出した。TMPDIR に + を含めた実行は55試験が environment_precondition_unmet で止まり、他の理由の失敗は0件。
6. round 37 の洗い出し (A)〜(C) の結果は UT-TD 4b(1) の (j)〜(p) と 8.。round 38 の洗い出し (D)〜(F) は、全否定試験を支援 module までたどり、baseline・global・project/shared の構造を一欄ずつ照合し、全 subTest の名前を確認した。入力の独立化、群の要素の型、global の UTF-8 と重複、25b の baseline 形式、名前の詳細は UT-TD 4b(1)。
7. round 38 の F-607-96 は 22a で他のメンバを保ち、別の P（既存・不在）の permissions だけに替える。F-607-97 は 25b に baseline の全必須鍵の欠落、型、3つの SHA-256 欄の形と両層の exists と sha256 の食い違いを追加した（baseline_corruptions.py）。F-607-98 は 24b・25b の各入力を固有名で表示する。24c・27c・28d も入力を指せる名前にそろえた。
8. round 38 の参照実装は Python 3.12.3 で106試験が通った。M143〜M162 は20件すべてを FAIL として検出し、ERROR は0件。M62〜M99・M101〜M142 も round 38 の試験で測り直し、すべて検出した（M65 の 15b と M72 の 15c は J34 の native の検査と重なる等価な変異で、round 37 の試験でも同じ。UT-TD 8.）。全75か所の subTest を読み、参照実装が実行した9,863件に、同じ試験内の同名とアドレス表示は0件。
9. round 39 の F-607-99 は、25b の層の違反（非 object・鍵の欠落・余分・重複・exists の型・sha256 の型と形）を、両層が実在する記録と両層が不在の記録の両方に入れ、exists の型に "false" を、SHA-256 の3欄に偽と読める空文字列・0・false を足した（baseline_corruptions.py）。F-607-100 は3 TC の contextlib.chdir を working_directory.py に替え、版の境界を作り手の判断 J40（Python 3.10 まで environment_precondition_unmet を約束し、3.9 以下は収集失敗）に決めた。
10. round 39 の参照実装は Python 3.12.3 で106試験が通り、Python 3.10.20 で55試験が environment_precondition_unmet で失敗して ERROR・収集失敗は0件。M62〜M99・M101〜M162 を測り直して検出の後退は無く（M65 の 15b・M72 の 15c・M79 の 12c を検出しないのは round 38 と同じ）、M163〜M173 をすべて検出した（M163・M164 は F-607-99 の recheck。round 38 の試験では M163〜M166・M169・M171・M172 を検出しない）。subTest 11,179件の名前に、同じ試験内の重複とアドレス表示は0件。
11. round 39 の是正後、全体 discover（3694件 OK。UT-TD 7.）、既存 agy_delegate 251件、CI step の検査8件が通り、time_fixture_lint・maintainability_lint は違反0件。tests/agy_delegate の全 Python file が100物理行以内（UT-TD 10.）。issue_envelope check はこの是正を commit した状態で確かめる（結果は test-writer の完了報告）。
12. round 39 の洗い出し (G) は、組合せの入力が観測する違いを述語の族の変異137件で機械的に数えた（UT-TD 4b）。round 38 の試験では baseline の4変異がどの入力でも検出されなかった。群の形に W の規則を鍵にした object、存在しない P の字種の違反を祖先・中間・root の3位置、12d に最後の1文字だけ違う兄弟と N の親を足し、132件を検出した。残る5件は単独の違反では結果が変わらない等価な変異。(H) は全56 module の import 時に評価される式を AST で挙げ、3.12・3.10・3.9 で個別に import した（3.11 の機能は contextlib.chdir だけで、除いた）。(I) は UT-TD と TestDesign を試験に合わせた。
13. round 40 の F-607-101 は J40 と UT-TD 9. の版条件を、試験と支援に加え、収集時に読む agy_delegate/__init__.py・permission_rules.py・cohort_paths.py・image_source.py と、実行時に読む新規 managed_*.py 7件およびその依存のうち 3.10 で到達する経路へ引き継いだ。参照実装の専用 discover では収集時4件、実行時の追加が 3.12 で13件、3.10 で12件（managed_switch は前提違反のため未到達）。managed 2b の managed/v1 への改訂と後続 WU の変更で Python 3.10 の収集と案内を確認する。(J) は65項目を AST・3.10 の import・葉 CP とルート CP に照らした。F-607-102 は 4b(1) の global_other_sha256 の空文字列を文字列の形の違反に移し、型の違反と分けた。(K) は実入力の型・検査段階を表の87行で照合した。(I) は公開境界13行・TD 29行・J 40件・入力表と前提・実行結果・引き継ぎ・行数を照合した。詳しくは UT-TD 4b(8)〜(10)。
14. round 40 は文書の是正。TC・支援 module・個別 Red ログの bytes は同じ。red_evidence の TC・ログの SHA-256 は19組が一致し、TestDesign の canonical bytes を照合した。変異 M62〜M173 は round 39 の実測を引き継いだ。専用 discover は Python 3.12.3 で106試験、FAIL 91件がすべて implementation_missing、ERROR・収集失敗・skip 0件。3.10.20 は106試験中、前提違反55件・未実装36件で ERROR・収集失敗・skip 0件。参照実装の一時コピーでは 3.12.3 で106件 OK、3.10.20 で前提違反55件と51件 OK。3.9.25 は収集失敗19件（J40）。両 lint は違反0件。tests/agy_delegate の全56 file は100物理行以内。
15. round 41 の F-607-103〜106 を是正し、UT-TD 4b(11) の (L)〜(O) に調査と再照合を記録した。期待の組立てに使う実装の定数、permissions の形を扱う公開境界・J・TD、J が参照する試験 file、round 40 の道具とログの置き場を同期した。支援5件と TC 6件は docstring だけの変更で、これを除いた AST は着手時と一致する。変異 M62〜M173 は round 39 の実測を引き継ぐ。変更した6 TC の個別 Red を採り直し、TC とログの SHA-256 を合わせ、全19組を再照合した。専用 discover は106試験で未実装の FAIL 91件。Python 3.10.20 は未実装36件と前提違反55件。双方とも ERROR・収集失敗・skip は0件。支援14件は通過し、両 lint は違反0件。著作: test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させた。
16. round 42 は F-607-107・108 を是正した（UT-TD 4b(12)）。13d は字種 S の外1025件と固定7件で、M111 の 13d(1032) と一致。13c はホスト名・distro・path 要素の . を一覧・検索の両方で照合する。15b の M65 は J34 と検査が重なる等価な変異で round 39 の検出は0件。408件は round 35 の測定。件数・変異の測定・round 41 の docstring の対称箇所を機械的に照合した（P〜R）。M62・M73・M81 の 20f の検出を表に補い、［補記（round 43、F-607-109）: 補ったのは M62・M73・M81 の各変異の行で、20f は表の「M62・M73・M81 の測り直し」の行には round 36 の是正から載っていた］19d・22a と 24g の共有入力は形の種類が同じで、24g は基準の deny が空で59件となることを明記した。試験・支援・個別 Red の bytes は着手時と一致し、red_evidence の SHA-256 は実ファイル19組と一致。Python 3.12.3 の専用 discover は106試験で未実装の FAIL 91件、ERROR・収集失敗・skip は0件。支援14件は通過し、両 lint は違反0件。著作は test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させた（着手時 HEAD 00e98a58eb243c42f62f201f1b4394e4af71eda6）。
17. 著作: round 37 の是正は、test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して始め、Codex が利用上限で止まった後の引き継ぎ commit f4bf0599 の続きを、別の test-writer の代行が Claude 実行者（opus・推論予算 xhigh。Codex を起動していない）として著作した。代行の理由は継続検査が同じ role の再 dispatch を拒否するため（FBK-20261208-壊れたゲートは儀式なしで迂回する）。Claude で著作した理由は Codex 実行者の利用上限による切替（.claude/rules/03-operational.md。詳しくは UT-TD 冒頭）。
18. 著作: round 38 は test-writer の代行（継続検査が同じ role の再 dispatch を拒むため。FBK-20261208-壊れたゲートは儀式なしで迂回する）が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させ（着手時 HEAD cc005319）、代行が差分と試験を確かめた。代行は測り直しで見つけた検出の後退2件（M79 は 12d に N の1要素だけ別名の path を足し、M116 は 17j・20c に環境と N の両方を変える不正な distro を戻した）を直し、Codex 実行者が主文脈へ返すとした読み直しの論点を round 37 どおり固定しない点に戻した（安全側の挙動が変わらないため。UT-TD 4b(1)）。
19. 著作: round 39 は test-writer の代行（継続検査が同じ role の再 dispatch を拒むため。FBK-20261208-壊れたゲートは儀式なしで迂回する）が Claude 実行者（opus・推論予算 xhigh。Codex を起動していない）として著作した（着手時 HEAD 18cd2107）。Claude で著作した理由は、前の担当の Codex 実行者（gpt-6.2-sol・推論予算 xhigh）が作業前に利用上限で止まったため（.claude/rules/03-operational.md の切替。詳しくは UT-TD 冒頭）。
20. 著作: round 40 の是正は test-writer の代行が Codex 実行者（gpt-6.2-sol・推論予算 xhigh）を起動して著作させた（着手時 HEAD d600b8f4）。

## 7. 訂正と補記の一覧（round 43）

| この file の箇所 | 元の位置 | 指摘 | 直した内容 |
|---|---|---|---|
| 5. の round 38 の測り直しの段落（M65・M72 の括弧） | UT-TD 8. :789 | F-607-109 | M65・M72 の「round 37 の値」は round 37 の時点の表の値で、round 35 の実測であることを補記した |
| 5. の等価な変異の段落 | UT-TD 8. :791 | F-607-109 | 15b・15c で M65・M72 を測ったのは round 38（round 38 の試験と round 37 の試験 `r38base/`）と round 39。round 37 は測っていない。後退ではない根拠を戻した |
| 5. の末尾の段落 | UT-TD 8. :966 | F-607-109（:791 と同じ誤り） | :791 と同じに直した |
| 3.9 の (Q) | UT-TD 4b(12) :651 | F-607-109 | 漏れていたのは M62・M73・M81 の各変異の行の 20f だけで、20f は表の「M62・M73・M81 の測り直し」の行に round 36 の是正から載っていた |
| 6. の round 42 の項 | TestDesign の verification | F-607-109（:651 と同じ誤り） | 同上を補記した |
| 2. の J39 | UT-TD 4. :191 | F-607-110 | 19d・22a・24g は同じ種類の入力で、数と規則の鍵は元にする form ごとに違う |
| 3.5 の round 39 の項 | UT-TD 4b(8) :479 | F-607-110 | 規則を鍵にした object の鍵は渡した form の規則（19d は別の P の規則、24g は `read_file(x)`） |
| 3.7 の入力の集計 | UT-TD 4b(10) :591〜:592 | F-607-110 | 60件は管理形を渡した場合の集計で、24g は59件 |
| 3.9 の (P) | UT-TD 4b(12) :648 | F-607-110 | round 42 が残した対称箇所を補記した |

## 8. 各 round が測った変異の範囲（round 43 の照合で作った表。7. の訂正の根拠）

作業ツリー外の結果 file と git の履歴から作った。M01〜M61 と F-607-70 は round 35 までの UT-TD の実測記録で、作業ツリー外の結果 file は確かめていない。
round 40〜43 は変異を測り直していない（試験の入力・期待・assert は round 39 と同じで、docstring・コメントを除いた AST が一致する。`r43c/ast-compare.log`）。

| round の是正 | 参照実装 | 試験 | 測った変異 | 結果の file |
|---|---|---|---|---|
| 35 | round 35 の最小の参照実装（J34・J35 は無い） | round 35 の試験 | M62〜M94（M65 は 15b の408件を含む） | UT-TD の表の記録 |
| 36 | `r36/reference`（round 35 の参照実装に J34・J35 を足した） | round 36 の試験 | M95〜M99・M101〜M118。入力を共有へ移した後の M62・M73・M81・M119・M120（17b・17d・17f・18a と 20f） | `r36/mutations-result.txt`・`r36/mutations-result-refactor.txt` |
| 37 | `r37c/reference`（round 36 と同じ module） | round 37 の試験 | M95〜M99・M101〜M120、M62・M73・M81、新しい M121〜M142 | `r37c/mutations-result.txt`・`r37c/mutations-result-03c.txt` |
| 38 | `r38/reference`（round 37 と同じ module） | round 38 の試験 | M62〜M94（`mut35.py`）、M95〜M99・M101〜M142 と M62・M73・M81 の共有入力（`mut37.py`）、新しい M143〜M162（`mut38.py`） | `r38/res35.txt`・`r38/final35.txt`・`r38/res37.txt`・`r38/final37.txt`・`r38/m38-mutation-results.json` と試験別のログ |
| 38（比較） | 同上 | round 37 の試験 | M65（05b・15b・17j・20c）・M72（15c・17j・20c）・M79（12c） | `r38base/` |
| 39 | `r39c/reference`（round 38 と同じ module） | round 39 の試験 | M62〜M99・M101〜M173（M163〜M168 は定義を直して測り直した） | `r39c/remeasure.txt`・`r39c/remeasure-results-all.json`・`r39c/remeasure-163.json` |

## 9. round 43 の洗い出し（F-607-109・110 と同じ種類）の方法と結果

道具とログは作業ツリー外の `r43c/`（commit しない）。

- F-607-109 の種類（経緯・時点の記述と、各 round の測定範囲の記録の食い違い）: この file の round の測定を述べる記述（round の番号と「測」を含む行）を全件引き、
  作業ツリー外の結果 file（`r36/`〜`r39c/`・`r38base/`）と、表の行の履歴（`git log -S`・`git show`）に照らして 8. の表を作った。食い違いは F-607-109 の2か所（:791・:651）と、
  その写しの :966 と TestDesign の round 42 の項で、7. のとおり直した。:789 の「round 37 の値」と (Q) の「round 36 以降は表…を更新し」には、M65・M72 を J34 の後に初めて測り直した
  round が38であることを補記した。他の記述（round 37・38・39 の測定範囲、round 36 の道具の直し、TestDesign の round 37〜42 の項）は 8. の表と食い違わない。
- F-607-110 の種類（入力・扱いを分けた是正の対称箇所）: UT-TD の本文全文から「同じ入力」「同じ集合」「同じ種類」「共有」と、24g・19d を W の規則や60件と並べる行を抜き出し
  （`audit-symmetry.tsv`）、各生成関数を試験と同じ form・引数で呼んで数えた（`count_inputs.py`・`input-counts.json`）。指摘の3か所（4b(10)・J39・4b(8)）のほかに、次の対称箇所を直した。
  4b(1) の表の「群が list でないか、文字列でない要素を持つ」の 19d のセル（「〔38〕・〔39〕同」で、object の鍵が W の規則と読めた。19d は別の P の管理形から作る）、同じ表の
  「別の操作・W の中の部分 path の allow」の 19d・24g のセル（引数は別の P の N と `C:/x` で、W の中の path ではない）、4b(5) の 24e の行（17g・19c・20c・22a・26b と「共有の入力」と
  していたが、24e・26b は baseline の global から、17g・19c・20c・22a は W の管理形の global から、同じ生成関数で別の bytes を作る）。共有入力は本文の 4b(8) の表に、
  生成関数・渡す form と引数・数で1か所にまとめた。
- 本文と経緯の整理: 元の UT-TD の各行が、新しい本文か経緯 file のどちらかに残ることを機械的に確かめた（`verify_moves.py`・`verify-moves.log`）。経緯 file へ移した範囲の463行は
  見出しの1段下げと訂正を除いて逐語で在り、どちらにも逐語で無い37行は本文で書き換えた行で、外した経緯の語句はこの file の 2.〜5. に写した。本文の組立ては `build_body.py`
  （置換の一覧は `body-fragments/replacements.py`）、この file の組立ては `build_history.py`（訂正は `history-fragments/fixes.py`）。
- 整理後の全件照合: UT-TD の本文の 4b(11) のとおり。

## 10. 2b 審査 round 45 の是正（F-607-115〜118）

2b 審査（PR #900、head cd55dc0d）の指摘のうち、オーナーが 2026-12-22 にこの PR で直すと決めた4件を、issue-fixer が Claude 実行者として直した。
Codex 実行者を起動しなかった理由は、Codex の利用上限が 2026-12-27 9:11 JST まで続くため（逐語は Issue #607 の issuecomment-7931352381）、オーナーがその日時まで最初から Claude に委譲すると指示したこと。
足した試験・入力・結果は UT-TD 11.、読みは UT-TD 4. の J3・J4・J8・J11・J23・J34。ここには、選んだ範囲と採らなかった案を書く。

- F-607-115: 指摘は N より下の path 要素の `.. ` などだった。同じ種類として、N と W の側も調べた。Windows は path 要素の末尾の点と空白を落とすので、`wt.` という名前の worktree の N は兄弟の
  `wt` と読まれうる。N の要素は点と空白だけの形に限らず、末尾が点か空白なら受け付けないことにした（依頼元の検証・規則の生成・分類が `is_windows_stable_path` の1つの判定を使う）。
  N より下の要素は、`a.` が N の中の `a` に解決されて外へ出ないので、点と空白だけの形だけを拒む。採らなかった案: N より下も末尾の点と空白をすべて拒む（範囲の保証に要らず、使える名前を減らす）。
  W の検査だけを呼出し側（flow・setup）に任せる（setup apply が baseline を書いた後に `ValueError` になる。UT-TD 9.）。
- F-607-116: 理由を「N に依らず決まるもの」と「N の管理形と比べるもの」に分け、前者を先に全部集める形にした。未知の操作（read_url など）も、どの N の管理形にも無いので前者に入れた。
  型の崩れた群は、読める要素があっても規則を読まない（J39 の「要素を捨てて受理する案は管理形の比較にならない」と同じ読み）。採らなかった案: ask の崩れた list の中の文字列だけを数えて `ask_present` を足す。
- F-607-117: 確定した理由があるときだけ読取失敗を飲み込む。内包は、読めない登録があっても残りの登録を調べてから判定するので、読めない登録の並び順で結果が変わらない。採らなかった案: 読めない登録があれば
  内包とみなす（内包の定義に当たらない理由を返す）。読めない登録を無視して受け付ける（確かめられない W を受け付け、安全側の挙動を緩める）。
- F-607-118: 共有の置き場は WU-607-flow の後も残る既存 module（`cohort_paths`・`native_paths`・`permission_rules`・`cohort_validation`）にした。同じ種類の写しとして、指摘に無い字種 S の文字 class
  （`managed_commands` と `permission_rules`）と SHA-256 の形（`managed_baseline_schema` と `cohort_validation`）も1か所にした。cohort の経路の理由名と、mkdir の失敗を OSError のまま返す挙動は変えていない。
  `file_replacement` と既存の `atomic_record_write` は、一時 file からの置換という手順が似るが、まとめていない。後者は置換の後の directory の同期の失敗を呼出し元へ伝えるので、global の書込に使うと、
  設定が置き換わった後に置換の失敗と同じ例外が返り、J13（置換の失敗では元の bytes を保つ）と食い違うため。

## 11. 2b 審査 round 46・47 の是正（F-607-116・122・123・125・127）

オーナーが 2026-12-22 にこの PR で直すと決めた5件を、issue-fixer が Claude 実行者として直した（Codex を起動しない理由は 10. と同じ）。
round 46 の3件の作業の途中で round 47 の審査の2件（F-607-125・127）が加わり、1つの commit にまとめた。足した試験・入力・結果は UT-TD 11.、読みは UT-TD 4. の J4・J11・J19・J26。

- F-607-116: round 45 の是正は理由を「N に依らず決まるもの」と「N の管理形と比べるもの」の2つに分け、対象の P だけで決まる理由を後者と同じ経路に残していた。今回は、read_file・write_file の対象ごとに
  P を先に全部調べる。指摘は片方だけの対象だったが、対象が複数で、その中に N として束縛できないものがある形も同じ欠落だったので、`allow_too_broad` と `unrecognized` の両方を返す。
  採らなかった案: 片方だけの対象にだけ `allow_too_broad` を足す（複数の対象の `unrecognized` が落ちたままになる）。複数の対象では束縛できない対象も `allow_too_broad` だけで足りるとする
  （余分な対象を外して束縛できない対象だけを残した利用者が、最初から在った別の理由で再び止まる）。
- F-607-122: 指摘の2つに加え、UT-TD 2. が約束する失敗の返し方を挙げて試験と照らした。確かめていなかったのは、確かめられない W を生成・書込・切替・分類に渡す場合、末尾が点の distro での生成と書込、
  baseline の一時 file の書込の失敗と mode の違う置き場、gitdir の無い登録の扱い（2. に記述も無かった）。最後のものは、受理する今の挙動を変えずに 2. と J4 に書いた。
- F-607-123: 最初は、辿れない書き方（変数・eval・trap・here-string・pipe など）を1つずつ解釈する支援を書いた。支援と試験で16 file・約730行になり、軽い指摘に対して大きく、書いていない形の漏れも残るので、
  主文脈の指示で commit せずに捨てた。替わりに、本文に出る起動の語を数え、説明できない語が残れば失敗にする形（`launch_mentions.py`）にした。python のコード側を変えない理由は J26。
- F-607-125・127: 是正で決まった約束を 4. と 11. にだけ書き、後続の担当が読む 9. へ写していなかった。9. の flow・setup・docs の項に足し、WU-607-st の項を作った。同じ項に、オーナーが実機で各1回試すと
  決めた F-607-120・121 の手順を書いた（2件は実機で確かめるまで open）。

## 12. 2b 審査 round 48 の是正（F-607-123）

issue-fixer が Claude 実行者として直した（Codex を起動しない理由は 10. と同じ）。足した試験・例外の一覧・結果は UT-TD 11.、読みは UT-TD 4. の J26・J41。

- 残っていたこと: round 47 の是正で足した起動の語の数え上げ（`launch_mentions.py`）にも、起動の語が本文にあるのに黙って捨てる形が4つあった。起動の書き方を読んで照合する限り、読み違える形は残る。
- 決まるまでの経緯: 主文脈は最初、残る形を限界として UT-TD に書くだけの案を出した。この照合の目的は、hook を変えた人やエージェントが実行面 E への追加を忘れるのを防ぐことで、攻撃者は想定していない。
  オーナーは「忘れない対策はしないの？」と答えた。そこで主文脈が、書き方を数え上げず、hook の置き場に出る directory の名前で忘れを捕まえる確認を足す方針にした。
- 選んだ範囲: 既存の照合（09a・09b と語の数え上げ）は変えず、補いとして足した。対象は、hook の置き場の `.md` 以外の全 file と、E にも G にも無い W 直下の Python の directory。
- 測ったこと（ccbbca8b）: E にも G にも無い W 直下の directory で Python を持ち、gitignore 済みでないものは19件。hook の置き場は33 file（`.md` 以外は27）。名前が出る (file, 名前) の組は `.md` 以外で9組、`.md` で16組。
  9組は、語の境界で区切っても区切らなくても同じ。E の外で `.sh` を持つ directory は `archive` だけで、Python も持つ。
- 採らなかった案と理由は J41 の代替案の列。注釈を除く案では例外が1組減るが、注釈かどうかを決める shell の解釈が要る。Python の無い directory も数える案は J26 の (b) を塞ぐが、E に足すと 09a が余分として失敗し、
  直し方を示せない（葉 CP が、閉包と照合する E の部分を Python package と定めているため。CP は変えていない）。残る形は J26 の「どちらの確認も拾えない形」に書いた。
  ［補記（round 49、F-607-129）: script を hook の置き場へ移す直し方があり、「直し方を示せない」は誤り。round 49 で、Python の無い directory も数える案を採った（13.）。上の「J26 の (b)」は round 48 の時点の番号で、この directory の script の起動を指す］

## 13. 2b 審査 round 49 の是正（F-607-129〜132）

issue-fixer が Claude 実行者として直した（Codex を起動しない理由は 10. と同じ）。入力・例外の一覧・結果は UT-TD 11.、読みは UT-TD 4. の J26・J41。

- F-607-129 と、F-607-130 のうち W の直下の file: round 48 の確認は、起動される相手を Python の package と決めていた。見る名前を Python を持つ directory に限り、起動するものの直し方も「起動を直して E に足す」しか示さなかった。
  script の file を起動する変更は、知らせないか、案内どおりに E に足すと 09a が余分として失敗する。W 直下の名前を全部見て、直し方を package・script・起動でない、の3つに分けた。script は hook の置き場へ移せば、
  09a と 37 の両方が通る（37d）。W 直下の `.py` は、`-m` や import に拡張子が出ないので、拡張子の無い名前で探す（今の W の直下に `.py` は無い）。
- F-607-130 のうち、E に在る package の新しい module を読み取れない書き方で起動する形: 追わずに J26 の (b) に書いた。追うには、読み取れない書き方の本文から module の名前を読む解釈が要る。J26 は3種類と言い切っていたので、
  確認ごとに読む範囲（09a は起動から届いた module、37 は hook の置き場の file に出る名前）から挙げ直した。(c)(e) と、(d) のうち script の起動は、このとき分かった形。
- F-607-131: round 48 の本文の結果は、`iota/k.sh` を置いた W での結果と一致するが、37b の W にこの file は無く、条件も書いていなかった。37b の W に置いて測り直した。
- F-607-132: 使われない例外の照合を、理由のある例外だけでなく、一覧の全部にかけた。
- 測ったこと（cf8e0f6f）: E・G・`.gitignore`・`.md` のどれにも当たらない W 直下の名前は29件（Python を持つ directory 19、持たない directory 7、dot file 3）。hook の置き場の `.md` 以外の27 file に名前が出る組は14組で、
  増えた5組は `audit` の2組と `docs` の3組。該当する11行を全部読み、起動でないことを確かめた。
- 採らなかった案: 葉 CP の E の定義と 09a の照合を、script の directory も足せる形に変える（script を移せば足り、CP の改訂が要る）。名前を語の境界で区切って例外を減らす（区切っても同じ14組）。
- `hook_directory_mentions.py` の名前は、file の名前も見る今の働きより狭いが、追跡 file の移動は工程の担当に許されないので変えていない。
