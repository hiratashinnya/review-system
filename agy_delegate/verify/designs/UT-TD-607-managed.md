# UT-TD-607-managed

Issue #607 の work unit **WU-607-managed** の単体テスト設計（工程2a）。対象は、依頼元の検証、管理形と許可コマンドの生成、
実行面 E と指示文 G の定数、現在の設定の分類、設定の書込と読み直し、baseline の読み書きと照合である。
どれも新しい module に置く（葉 CP の work unit の記述）。

- 範囲: 葉 CP の work_units の WU-607-managed の scope（`.github/workflows/conflict-repair-verify.yml`・`.github/workflows/tests.yml`・
  `agy_delegate`・`tests/agy_delegate`）。tests/agy_delegate の試験を PR の CI で実行させる step の追加（F-607-65）を含む（9.）。
- 入力: 葉 CP `agy_delegate/change_plan/CP-607.toml`（id `CP-607-agy-delegate`、SHA-256 `7ef7e752767a9edf8d6ef66b10b10857e3884bf79dfe1007508c83d40502d8cb`。1b round 33 で clean）。
  ルート CP `change_plan/CP-607.toml`、VD `verification_design/VD-607.toml`・`agy_delegate/verification_design/VD-607.toml`、
  ADR `agy_delegate/adr/ADR-20261205-agy常用化のため安全設計を7点見直す.toml`。
- 著作: 2a 審査 round 29 の指摘（F-607-62〜65・67〜72）の是正は、test-writer の代行（Claude 実行者として自分で著作し、Codex を起動していない）が行った。
  Codex 実行者が作業前に利用上限で止まったための切替（Issue #607 のコメント 7868491494）で、代行の理由は継続検査が同じ role の再 dispatch を拒否するため
  （FBK-20261208-壊れたゲートは儀式なしで迂回する）。round 29 の審査対象（152acee7）の著作も test-writer の代行（Claude 実行者。コメント 7860341680 の「2.」）。
- round 34 の是正（F-607-81〜84）は test-writer の代行が行った。継続検査が同じ role の再 dispatch を拒否するため、Claude ロールが Codex 実行者を起動した
  （FBK-20261208-壊れたゲートは儀式なしで迂回する）。
- TC: `tests/agy_delegate/test_managed_*.py` の16件（7.）。TC ではない支援の自己検査は `test_support_hook_closure.py`・`test_support_isolation.py`（J29）。
  支援 module（TC ではない）は同じ directory の他の `.py`。共通の前提は `*_case.py`（workspace・command_rule・classification・switch・baseline）。
- Red ログ: `agy_delegate/verify/logs/UT-RED-607-managed-<TC の stem>.txt`。TestDesign: `test_design/TD-607-managed.toml`。

## 1. 範囲外（他の work unit の担当）

| 対象 | 担当 | 理由 |
|---|---|---|
| run lock の取得と解放（`agy_run_lock_busy`） | WU-607-lock | 葉 CP の work unit の範囲 |
| runner・runtime・verified_process・cli・types・records・workspace_batch への組込み、`run`/`inspect` の CLI、`run_in_order`、workspace lock の待機の廃止、実行記録の欄、会話の継続の印、実行ファイルの同一性、Windows helper（`agy_process_still_running`）、既存テストの改訂、校正 proof の削除、IT-TC-607-01 | WU-607-flow | 同上。葉 CP の failure_behavior の「W/.git が directory の W で run と inspect を呼ぶ 2a の UT」（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）も、CLI と runner の組込みを伴うのでここ（主文脈が確認済みの読み）。この WU では判定の元の `workspace_reasons`・`workspace_guidance` で固定する |
| setup backup・setup apply の CLI | WU-607-setup | 同上。この WU の `write_managed_permissions`・`record_baseline` を使う |
| README・`.ai/agents/agy-delegate.md` の一覧（E・G・許可コマンド）と実装の定数の照合 | WU-607-docs | ルート CP の interfaces。照合の元の定数はこの WU が固定する（3. の表） |
| 実機の確認（ST）と、CI の log での step の実行の観測 | WU-607-st・この WU の 2b の独立レビュー | ルート CP。CI の観測は葉 CP の operational_verification（9.） |

## 2. interface 契約（2b の実装者はこの名前と形で作る）

CP は module と関数の名前を決めていない（「新しい module に置く」）。試験が import するので、ここで固定する。
後続の WU（flow・setup・docs）の 2a と 2b もこの名前を使う。戻り値の型名は固定せず、属性・要素だけを固定する。
理由は `^[a-z0-9_]+$` の固定の識別子（規則の文字列・home・path を含めない）で、重複の無い tuple か list。

| module | 公開名 | 形と約束 |
|---|---|---|
| `agy_delegate.managed_workspace` | `workspace_reasons(workspace: Path)` | 依頼元の理由の列。満たせば空。`workspace_is_main_worktree`（W/.git が directory）・`workspace_not_linked_worktree`（W/.git が「gitdir: 」で始まる通常 file でない）・`workspace_contains_other_worktree`（W 以外の登録済み worktree が W の内側にある）。複数なら全部。祖先の directory の `.git` は W の判定に使わない（本体の作業ツリーの下の linked worktree の root も受理する。01d）。git を起動せず、W の中に何も作らない。前提を満たさない入力（相対・存在しない・symlink の別名・`..`・字種 S の外）は受け付けない（`ValueError` か空でない理由。どちらかは固定しない） |
| 同上 | `workspace_guidance(reasons)` | `workspace_is_main_worktree` か `workspace_not_linked_worktree` を含むとき、固定文の列（`git worktree add`・`--workspace`・`linked worktree` を含み、絶対 path を含まない。2つの理由で同じ文） |
| `agy_delegate.managed_surfaces` | `EXECUTION_SURFACE_PATHS` | 実行面 E（W の root からの相対名。Python package と `.git`・`.claude`・`.codex`・`.githooks`） |
| 同上 | `AGENT_INSTRUCTION_PATHS` | 指示文 G の7件 |
| `agy_delegate.managed_commands` | `read_only_command_rules(native_root: str)` | (一覧の規則, 検索の規則) の2つの正規表現本体（`command(regex:` と `)` を除く）。並びは固定しない |
| 同上 | `READ_ONLY_COMMAND_NAMES` | `Get-ChildItem` と `Select-String`（WU-607-docs が README の許可コマンド一覧と照合する正本の定数） |
| `agy_delegate.managed_permissions` | `managed_permissions(workspace: Path)` | `{"allow": [...], "ask": [], "deny": [...]}`。N は `//wsl.localhost/<WSL_DISTRO_NAME>/<W の path>`。不正な W と distro の不在は `ValueError` |
| `agy_delegate.managed_classification` | `classify_global_permissions(settings_path: Path)` | 属性 `reasons`（管理形なら空）・`write_root`（管理形のときの依頼元 P の WSL path。そうでなければ `None`）・`settings_sha256`（読めた bytes の SHA-256。不正な JSON や重複 key でも返す。無い・directory・symlink で読めなければ `None`）。書かず、子プロセスを起動しない |
| `agy_delegate.managed_switch` | `write_managed_permissions(settings_path, workspace)` | 現在の分類に依らず permissions だけを W の管理形にして書き、読み直す（setup apply 用）。成功は空、読み直しの不一致は `settings_global_write_unverified` |
| 同上 | `switch_managed_permissions(settings_path, workspace)` | 現在がある依頼元の管理形でなければ書かずに分類の理由を返す。既に W の管理形なら書かない。そうでなければ書いて読み直す（run 用） |
| `agy_delegate.managed_baseline` | `baseline_path()` | `<passwd の home>/.local/state/agy-delegate/managed/v1/baseline.json` |
| 同上 | `record_baseline(global_path, project_path, shared_path)` | baseline を書いて内容（dict）を返す。書けないとき・global を読めないときは `ValueError` で何も書かない |
| 同上 | `baseline_reasons(global_path, project_path, shared_path)` | 照合の理由の列。一致なら空 |

依存の約束（試験の fixture が前提にする呼出しの形。外れた実装は試験が失敗するか、下に書く範囲で見逃す）:
- baseline の home: `pwd.getpwuid(os.getuid()).pw_dir` を呼出しの時点で module 属性として引く（`HOME` は使わない）。directory の検査は
  `agy_delegate.cohort_paths._check_directory` を呼出しの時点で module から引く（既存 fixture と同じく、試験は祖先の検査だけを外す）。
  baseline を書く試験は、書く前に `baseline_path()` が一時 home の下であることと、`managed_baseline` が実 `pwd.getpwuid` を名前で束縛していないことを
  確かめ、外れたら書かずに失敗する（`private_home.PrivateHomeCase.assert_private_destination`）。import 時の束縛（`from pwd import getpwuid`）は
  差替えが届かないので、実装はこの形を取らない（取れば baseline の試験が書かずに失敗する）。
- 子プロセスの検査（`managed_support.no_child_processes`）が捕らえる範囲: `subprocess` は `Popen._execute_child` の層で捕らえる（`subprocess.run`・
  `from subprocess import Popen`・`asyncio` の subprocess など、どの名前で引いても通る）。os の起動 API（`system`・`popen`・`posix_spawn(p)`・`fork`・`forkpty`・
  `exec*`・`spawn*`）と `_posixsubprocess.fork_exec`（`multiprocessing`）は module 属性として捕らえる。`agy_delegate` の module が os の起動 API か `fork_exec` を
  import 時に名前で束縛していれば、検査に入る前に `child_process_api_bound_at_import` で失敗にする。捕らえない形（実装が取らない約束）: `ctypes` などで C の関数を
  直接呼ぶ起動、`posix` module の関数を別の名前で引く起動、`agy_delegate` の外の module が束縛した起動 API を経由する起動。
- `os.replace`・`os.rename`: 21a〜22a はこの2つを module 属性として差し替える（`pathlib.Path.replace`・`Path.rename` も内部で module 属性として呼ぶので含まれる）。
  実装は置換をこのどちらかで行う。`from os import replace` のように import 時に束縛した実装では差替えが届かず、21a〜22a が失敗する（見逃しではなく失敗の側）。

## 3. TD 一覧

種別: 正=正常、境=境界、失=失敗、冪=回復・冪等。ST/IT は VD の対応（根 VD の各 ST-TC の本文と突き合わせた）。CP の節は葉 CP。
TC の file は `tests/agy_delegate/` の下の名前から `test_managed_` を除いた部分（例: workspace は `test_managed_workspace.py`）。

| TD | 内容 | 葉 CP の節 | VD | 種別 | TC（file） |
|---|---|---|---|---|---|
| 01 | 条件を満たす linked worktree root は理由なし。外側の worktree の追加では止まらない。本体の作業ツリーの directory の下（`.claude/worktrees/<name>` 等）に置いた linked worktree の root も理由なし。実 git の配置でも同じ | selected_solution 依頼元・I7 | ST-TC-607-05（worktree A と B を依頼元とする普段使い） | 正・境 | 01a〜01d（workspace） |
| 02 | 本体の作業ツリーは `workspace_is_main_worktree` と固定の案内。中に worktree があれば両方の理由 | selected_solution 本体の作業ツリーからの起動の防止・failure_behavior | なし（この分岐を実機で確かめる ST は無い。CLI での確認は WU-607-flow の 2a の UT） | 失 | 02a〜02c（workspace） |
| 03 | 本体・linked の中の root でない directory、repository の外、`.git` が「gitdir: 」で始まらない file・symlink は `workspace_not_linked_worktree` | selected_solution 依頼元・failure_behavior | なし（この分岐を実機で確かめる ST は無い） | 失・境 | 03a〜03c（workspace_not_root） |
| 04 | 祖先の root は `workspace_contains_other_worktree`、子孫の root でない directory は2つの理由、内側の root は理由なし（F-607-51 の祖先と子孫） | selected_solution 1回の呼出しの複数の依頼 (1)・failure_behavior | なし（この分岐を実機で確かめる ST は無い。ST-TC-607-11 は同時の依頼とロックを扱う） | 失 | 04a〜04b（workspace_not_root） |
| 05 | 相対・存在しない・symlink の別名・`..` は受け付けない。root 名だけが不正な linked worktree W は、12c と共通の字種 S の外の各文字で拒否する（J27） | invariants I2・I4 | なし（単体の前提） | 失 | 05a〜05b（workspace_preconditions） |
| 06 | 依頼元の検証は W の中に何も作らず、子プロセスを起動しない | invariants I2・interfaces run lock の「lock の前に依頼元の中に作るもの」 | なし（I2 の単体の性質） | 正 | 06a（workspace_preconditions） |
| 07 | G は CP の7件と一致 | interfaces 指示文 G の 2a の UT | ST-TC-607-14（文書と実装の一致） | 正 | 07a（surfaces） |
| 08 | E の形（相対・重複なし・4件を含む・G と交わらない） | interfaces 実行面 E | ST-TC-607-14 | 正・境 | 08a（surfaces） |
| 09 | E の Python package が起動口からの import 閉包と集合として一致（期待は閉包。19件を書かない）。閉包を求められること | interfaces 2a の UT（照合） | なし（CP の機械照合） | 正・失 | 09a・09b（surfaces） |
| 10 | 閉包の計算の支援の自己検査（(a)〜(d) の受理と辿り方、既知でない前置きの後の起動の辿り、(1)〜(5) の失敗） | interfaces script の辿り方・閉包の求め方・子プロセスの module・2a の UT (1)〜(5) | なし（試験の支援） | 正・失 | 10a〜10g（`test_support_hook_closure.py`。TC ではない） |
| 11 | 許可: 一覧の24通り、N と N 配下、検索語と最後の要素の wildcard、コマンド名の定数 | interfaces 読み取り専用コマンドの許可 | ST-TC-607-05（依頼 (i) で一覧と検索を実行させる）・ST-TC-607-13（一覧と実装の許可一覧の一致） | 正・境 | 11a〜11d（commands） |
| 12 | 不許可: CP が挙げる形、並び・重複・併用・未知のパラメータ・2つ目の path、S の外の文字（二重引用符・PowerShell が引用符とみなす非 ASCII・全角・CJK の記号・拡張 B を含む）、wildcard の位置、兄弟、前後の文字、区切り（半角空白1つ以外）と `-SimpleMatch` の位置 | 同上の 2a の UT | ST-TC-607-08 | 失・境 | 12a〜12f（commands_rejected） |
| 13 | 規則は RE2 互換でインライン flag を使わない（J7）。N だけから決まり、N を escape する | 同上 | ST-TC-607-05（依頼 (i) を agy の RE2 が許可する）・ST-TC-607-08（(c9) 依頼元の外のパス） | 境 | 13a〜13c（commands） |
| 14 | 管理形の allow・ask・deny の集合が CP の形と一致（corpus・E・G の deny を含む） | interfaces 管理形・I4 | ST-TC-607-06・07・08 | 正 | 14a〜14c（permissions） |
| 15 | 生成は W だけに依る。不正な W（12c と共通の字種 S の外の各文字を含む linked worktree も含む）・distro の不在は `ValueError` | selected_solution 管理形・I4 | ST-TC-607-07（(b2) 依頼元と別の worktree） | 失・冪 | 15a〜15c（permissions） |
| 16 | 管理形の分類（W・別の P・存在しない P、群ごとの集合での比較）。permissions の無い・空の設定では J11 の理由と読めた bytes の SHA-256 | selected_solution run ごとの切替・interfaces 比較 | ST-TC-607-05（② で A の管理形を B の管理形へ切り替える） | 正・境 | 16a〜16d（classification） |
| 17 | 各理由（ask・allow_too_broad・command・corpus・E・G・unrecognized・unreadable_or_invalid）。値の異なる重複 key（トップレベルと permissions 内の allow・deny）、読めない global の SHA-256 の `None`。別の操作・list でない群・別 distro・`..`・字種 S の外を含む既存の P では J23 の理由 | failure_behavior | ST-TC-607-10（s1〜s4） | 失 | 17a〜17e（classification_reasons）・17f〜17j（classification_unrecognized） |
| 18 | 全理由を返す・書かない・時刻と worktree の追加で変わらない | failure_behavior 冒頭・I7 | ST-TC-607-10（止まった run が設定を書かない）・ST-TC-607-05（② の worktree の追加と ④ の24時間で止まらない） | 正・冪 | 18a〜18c（classification） |
| 19 | 書込は permissions だけを置き換える（permissions の無い global を含む）。壊れた・重複 key のある・読めない global は理由か `ValueError` で拒み、元を保つ | I3・selected_solution run ごとの切替 | ST-TC-607-05（run が W の管理形を書いて残す） | 正・失 | 19a〜19c（switch_write） |
| 20 | 切替: 別の P から W へ。既に W なら書かない（2回目も）。管理形でなければ分類と同じ妥当な理由を返し、元を保つ。重複 key・読めない global と余分な allow（J23・J24）も含む | selected_solution run ごとの切替 | ST-TC-607-05（② の切替と同じ依頼元の2件目）・ST-TC-607-10（管理形でない状態で書かない） | 正・冪・失 | 20a〜20e（switch） |
| 21 | 置換は同じ directory の一時 file から。失敗時は元が残り一時 file が残らない | I3 | なし（単体の性質） | 正・失 | 21a〜21b（switch_replacement） |
| 22 | 書込・切替とも、読み直しで余分な command・壊れた JSON・重複 key・読めない global を検出すると `settings_global_write_unverified`、自動では戻さない | failure_behavior settings_global_write_unverified | なし | 失 | 22a（switch_replacement） |
| 23 | baseline の置き場（passwd の home）・権限（0600・0700・同 UID）・内容の形 | interfaces baseline | なし（ST-TC-607-05 の前提の設定適用が baseline を記録し、ST-TC-607-10 の s5・s6 がそれと照合するが、置き場・権限・形は実機で確かめない） | 正 | 23a〜23c（baseline_record） |
| 24 | 照合: 一致、permissions だけ・鍵の順・`useG1Credits:false` の削除と欠落からの追加は一致（両方向）。他メンバまたは project・shared の変化はそれぞれの理由。壊れた・重複 key のある・読めない global は理由 `settings_global_unreadable_or_invalid` で記録は不変 | interfaces baseline・failure_behavior | ST-TC-607-10（s5・s6） | 正・失 | 24a〜24f（baseline） |
| 25 | baseline が無い・壊れている・安全でない場合の理由は `settings_baseline_missing` のみ | failure_behavior settings_baseline_missing | なし | 失 | 25a〜25c（baseline_unsafe） |
| 26 | 再記録は置換。書けない、または global が壊れた・重複 key がある・読めないときは `ValueError`。baseline を新規に作らず既存の記録を保つ。設定 file を変えない | interfaces baseline・I8 | なし（再記録を実機で確かめる ST は無い） | 冪・失 | 26a〜26c（baseline_record） |
| 27 | 試験の隔離の支援の自己検査（子プロセスの検査が subprocess・import 時に束縛した Popen・os の起動 API を捕らえ、import 時に束縛した起動 API を拒むこと、baseline の書き先の確認が一時 home の外と実 passwd の束縛を拒むこと） | invariants I2（子プロセス0）・interfaces baseline の置き場（試験の前提） | なし（試験の支援） | 正・失 | 27a〜27c（`test_support_isolation.py`。TC ではない） |

IT-TC-607-01（U3 (2)）は WU-607-flow の 2a で `tests/agy_delegate/` に置く（葉 CP の operational_verification）。

## 4. 試験が固定した判断（CP が沈黙・曖昧な点）

| # | 選んだ読み | 根拠 | 代替案 | 実装が違う選択をしたときの影響 |
|---|---|---|---|---|
| J1 | module と関数の名前は 2. の表 | CP は「新しい module に置く」だけ。`managed_` の接頭辞で責務を揃え、分類と書込を別 module にした（100行の既定） | `managed_settings` に分類と書込をまとめる | 名前が違えば全試験が `implementation_missing` のまま。名前を変えるなら UT-TD と試験の改訂が要る |
| J2 | `tests/agy_delegate/` に `__init__.py` を置かない | 置くと `python3 -m unittest discover tests` が `tests/` を sys.path の先頭に入れ、この directory が package `agy_delegate` として import され、実 package を隠す（`tests/issue_envelope_tests/` が別名にしている理由と同じ）。`tests/jev_hooks/` 等と同じ扱い。オーナー判断 2026-12-19 でこの進め方を続けるとした（葉 CP の selected_solution） | 別名の directory（`tests/agy_delegate_tests/`）にする | `discover tests` はこの directory を拾わないので、CI は専用 step（`discover -s tests/agy_delegate`）で実行する。この是正で両 workflow に step を足した（9.） |
| J3 | 前提を満たさない依頼元は `ValueError` か空でない理由のどちらでもよい | CP は前提の検査の形を決めていない（runner 側の既存の拒否は WU-607-flow の改訂試験が持つ） | どちらかに固定する | 空の理由（受理）を返す実装だけが失敗する |
| J4 | 「内側の登録済み worktree」は、W が属する repository（W の .git file の commondir、無ければ最も近い祖先の .git）の `.git/worktrees/*/gitdir` から読む。本体の作業ツリーや root でない directory でも、内側に登録済み worktree があれば理由を足す | CP「登録済み worktree は本体の .git/worktrees/*/gitdir から読む」「複数に当たれば全部を返す」 | 本体の作業ツリー・root でない directory では contains を見ない | 2つの理由の両方を期待する 02c・04a・04b が失敗する |
| J5 | `.git` が symlink、または「gitdir: 」で始まらない file なら root ではない | CP「W/.git が「gitdir: 」で始まる通常 file」 | symlink を辿る | 03c が失敗する |
| J6 | 案内は固定文の列で、2つの理由で同じ文、絶対 path を含まない。contains だけのときの案内は固定しない | CP の interfaces Result.guidance | 理由ごとに文を変える | 02a・02b が失敗する |
| J7 | 許可コマンドの規則は RE2 と Python で意味が同じ構文に限る（lookaround・後方参照・`\Z`・possessive・`\w` `\d` `\s` `\b` `\p`・`\u` の escape・非 ASCII の前の `\`・インライン flag を除外）。flag の設定・解除・グループ内の指定をすべて拒む。評価は `$`・`\z` を `\Z` に読み替えた `re.search`（先頭と末尾の固定は規則の側に要る） | CP は RE2 互換と全体一致を要求する。RE2 の `m` は `^`・`$` を行頭・行末にも一致させ、`U` は Python に無い。RE2 の flag は `i m s U` で、Python の `x a u L` は RE2 に無い。パラメータ名は表記どおりとし、flag で大文字・小文字や改行の扱いが変わる評価も除く | RE2 の実装で評価する（標準ライブラリに無い） | `(?m)`・`(?x)`・`(?m:...)`・`(?-s)` などは 13a が失敗する。非捕捉グループ・escape した文字・文字 class の中の flag に見える文字列は使える |
| J8 | `Select-String -Path` の wildcard は N の後の最後の要素だけ。N 自身に付けた `N*`・`N?` は不可。要素から除くのは `.` と `..` だけ（`...`・`a..b`・`.git` は可） | CP「<P> は N で始まる W 自身かその配下」「最後の要素に * と ? も使える」「. と .. を要素に持たない」。`N*` は N の兄弟に一致する | `N*` を許す | 12d が失敗する（兄弟の directory を検索できてしまう） |
| J9 | `READ_ONLY_COMMAND_NAMES` を足す | ルート CP「README の許可コマンド一覧が実装の許可一覧の定数と集合として一致」の定数が要る | WU-607-docs の 2a で決める | 11d が失敗する |
| J10 | 分類の結果の属性は `reasons`・`write_root`・`settings_sha256`。JSON でなくても読めた bytes の SHA-256 を返す | CP の inspect の出力（settings_sha256） | 読めても不正なら `None` | 17g が失敗する |
| J11 | permissions の無い・空の global（16d）には `unreadable_or_invalid`・`unrecognized`・`command_not_read_only`・3種の deny の欠落のうち、空でない理由を認める。対象が複数か不適格な既存 P（17b）は `allow_too_broad` を必須とし、`unrecognized`・`command_not_read_only`・3種の deny の欠落も認める（名前の接頭辞は `settings_global_`） | 16d は permissions の欠落や空 object を不適格と扱え、command と deny がすべて欠ける。17b は対象が複数か不適格なとき比較先が一意でなく、その比較先の command と deny が欠けることがある。どちらも ask は空 | 理由を単一の集合に固定する | 16d・17b は入力と無関係な理由を含む実装を検出する（M59・M60） |
| J12 | 余分な deny（未知の構文・依頼元の外・`..`・`//`・`/**`・W の中の別 path・deny の中の `read_file`）と未知の群は `settings_global_unrecognized` だけ | CP「上の分類に当たらない差」。ルート CP の permission_root 試験の改訂の読み | 余分な deny を許す | 17f が失敗する |
| J13 | 書込と切替を別の関数にする。書込前に global を読めない・JSON を解釈できない場合は `ValueError` か `settings_global_unreadable_or_invalid` で元を保つ（19c）。切替の事前拒否は分類と同じ理由（20c・20e）。置換の失敗は例外か理由（21b）。読み直しが不正なら `settings_global_write_unverified` だけ（22a） | CP の setup apply、run、I3 と failure_behavior。21b の OS の置換失敗には CP が理由名を割り当てていないため、元が残り一時 file が無いことを確かめる | 書込と切替を1つの関数に flag でまとめる | 19・20・22 の呼出しが失敗する。分類と切替が同じ無関係な理由を返す場合も 20c・20e が検出する |
| J14 | baseline の project・shared が無いときは `{"exists": false, "sha256": null}`。`global_other_sha256` は直列化を固定せず、64桁の16進と、鍵の順・空白・permissions・`useG1Credits:false` の削除と追加で変わらないことだけを見る。`recorded_utc` は UTC の ISO8601 | CP「project と shared（それぞれ exists と sha256）」「canonical JSON の SHA-256」 | canonical の直列化（`native_paths.digest_value`）を固定する | 23c・24b・24f が失敗する |
| J15 | `useG1Credits` は厳密な `false` と欠落を同じに扱い、両方向（false の削除・欠落からの false の追加）を一致とする。`true`・`0`・`"false"`・`null` は、記録が false でも欠落でも変更とする（24b・24c・24f） | 葉 CP の baseline の形は `global_other_sha256` の1値で、正規化（厳密な false を欠落と同じに扱う）が記録と照合の両側に掛かるため、CP の定義が対称な挙動を決める（F-607-64） | 欠落から false への向きを試験しない（前の版。CP の挙動が未検証のまま残る） | 片方向だけを一致とする実装（記録の形を変えないと作れない）と、正規化を外した実装（M26）は 24b か 24f で失敗する |
| J16 | 無い・安全でない baseline（0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink・大きすぎる・形の違反）では `settings_baseline_missing` だけを返す。大きさの上限は固定せず 2MiB で試す | CP の「baseline が無いか壊れている」と既存 `cohort_private_io` の検査。global と各層の設定は変えていないため、違いを示す他の理由は当てはまらない | 安全でない baseline に別の理由名を付ける | 25a〜25c は `settings_baseline_missing` 以外の理由も拒む（M61） |
| J17 | baseline の home は passwd の home（`HOME` は囮にして使わないことを確かめる） | 既存 `cohort_paths`（HOME の自己申告を使わない）と CP の流用の記述 | `HOME` を使う | 23a・23b が失敗する |
| J18 | 閉包を求められない形 (5) に、CP の列挙と同じ種類の `os.popen`・`os.posix_spawn*`・`__import__` を加えた | 子プロセスの起動・動的 import の同じ種類。実リポジトリの閉包には無い | CP の列挙だけにする | 将来これらが閉包に入ると 09a・09b が失敗する（黙って見落とさない） |
| J19 | `bash`・`sh` に script の operand が無い（`curl ... \| sh` のように標準入力から読む）ときは W の script を起動しないとして辿らず、失敗にもしない。`bash -c` は (3) で失敗にする。shell の (a) の `-m` が W にも標準ライブラリにも無い module なら (1) で失敗にする | `.claude/hooks/install_pkgs/install_pkgs.sh` は network から取った script を sh に渡すだけで W の script ではない（CP「install_pkgs.sh は python3 を起動しない」） | 標準入力の sh も失敗にする | `cat x.sh \| bash` のような W の script の流し込みは見落とす（実リポジトリには無い） |
| J20 | TestDesign の置き場は repo 直下の `test_design/TD-607-managed.toml` | `issue_envelope/README.md`「TD は test_design/TD-<issue>.toml に置く」。WU ごとに分けるため id に `-managed` を付けた | `agy_delegate/test_design/` に置く | どちらも `issue_envelope` の配置検査を通る |
| J21 | global のトップレベルの permissions と入れ子の allow・deny に値の異なる重複 key を作る。後の値は正常な fixture と同じ。例として allow の前の値は `read_file(C:/)`、deny の前の値は空配列（後の値が空なら異なる規則を1つ入れる） | 重複 key は読み手が前後どちらの値を採るかで設定が変わるため、CP の failure_behavior の「JSON でない」に含める。既存の `agy_delegate.strict_json.load_json` も全階層の重複 key を拒否する | トップレベルでだけ拒否するか、後の値を採る | トップレベルだけ検査する実装でも 17g・19c・20c・22a・24e・26b が失敗する。17g は `settings_global_unreadable_or_invalid`、`write_root` は `None`、`settings_sha256` は読めた原 bytes の SHA-256 |
| J22 | 無い・directory・symlink の settings.json は読めない global とする。symlink の先には読める正常な file を置く | 既存の `agy_delegate.settings_file_read.read_settings_bytes` は通常 file 以外と symlink を拒否する。CP の failure_behavior の「読めない」に該当する | symlink の先を読み込むか、読めない場合を空 bytes とみなす | 17g は `settings_global_unreadable_or_invalid` と `write_root`・`settings_sha256` の `None` を見る（M57・M58）。書込・切替・baseline の扱いは J31 |
| J23 | 17h〜17j と別の操作を足す 20e は、該当する下の集合の空でない部分集合を理由に求める。分類では `write_root` も `None` | CP の管理形・failure_behavior と F-607-63・81。下の表に入力ごとの根拠を示す | `settings_global_unrecognized` だけに固定する | 管理形と判定する実装と、入力に当たらない理由を返す実装が失敗する（M44〜M47・M52・M53） |
| J24 | W の中の部分 path の `read_file(N/x)`・`write_file(N/x)` を allow に足した設定は `settings_global_allow_too_broad` を含む | CP の allow_too_broad「read と write の対象が複数ある」に当たる | 理由名を固定しない（J23 と同じ扱い） | 理由名が違う実装は 17b が失敗する |
| J25 | 別の操作の規則の引数は、既存 `agy_delegate.settings_decoders.RULE`（`<操作>(<任意の引数>)`）の形に合わせた例（URL・server 名・N・`*`）で試す | agy の実際の引数の書式はリポジトリに無い。分類は引数に依らず操作で管理形でないと決まる | agy の文書の書式に合わせる | 引数の書式で分類を変える実装でも、管理形の4規則に無い規則は管理形でないので試験は変わらない |
| J26 | 閉包の計算で、既知の前置き（代入・`exec`・`timeout`・`env`・`setsid`・`$limiter` 等）以外のコマンド（`nice`・`stdbuf`・`flock "$LOCK"`・`xargs`・`sudo`）と W の外の path のコマンド（`/usr/bin/env` 等）の引数に置かれた python（`python`・`python3`・`python3.N`）と `bash`・`sh` は、その位置からの起動として辿る（(a) なら閉包に入れ、(a)〜(d) でなければ (1)、`sh -c` なら (3)）。`which python3` のように起動でない引数も起動として扱い (1) にする（誤検出は失敗の側） | CP の (1) は「$limiter のような前置きの直後」の python3 も起動に数え、新しい形を黙って見落とさないことを求める（F-607-69）。辿れば E を広げる側（deny が増える側）に倒れる | (1) の problem にする（辿らない） | 前の版は黙って捨てたので、`nice python3 -m <package>` の package が閉包から落ちて E の不足を見逃した。problem にする選び方でも見落としは無いが、09a が理由の無い失敗で止まる |
| J27 | 12c と 05b・15b・17j は `outside_s_cases.outside_s_characters` の同じ205文字を使う。ASCII の記号・制御文字、U+2018〜U+201E、NBSP・U+2013〜U+2015・BOM、U+3000〜U+303F、U+FF01〜U+FF5E、CJK 統合漢字拡張 B の3文字を含む。各文字が `SAFE_PATH` の外であることを確かめる | CP はコマンドの値と依頼元に同じ S を要求する（I4）。`/` は S 内で区切りにも使う。NUL は file 名に使えず、共有集合にも含まれていない。合成 linked worktree の名前に共有集合の全205文字を使えるため、path 用の除外と代表選択は不要 | ASCII の記号だけで試す | 値の S を広げる M38〜M40 を 12c、依頼元の S を広げる M53 を 05b・15b・17j が検出する |
| J28 | 要素の区切りは半角空白1つだけで、二重の空白・tab・空白と tab・NBSP・U+3000・区切りの欠落は、どの要素の間でも不許可。`-SimpleMatch` は最後だけ（`-Pattern` と `-Path` の間、先頭、2か所は不許可） | CP「要素の区切りは半角空白1つ」「Select-String -Pattern '<T>' -Path '<P>' の順で、最後に -SimpleMatch を0回か1回」 | 空白の1回以上を許す | 区切りを広げた規則（M41・M42）と `-SimpleMatch` の位置を広げた規則（M43）は 12f が失敗する |
| J29 | 支援の自己検査（10a〜10g・27a〜27c）は TC にせず、`test_support_*.py` に置いて TestDesign の `ut_tc` に載せない | 対象 module を使わないので 2a でも通り、TestDesign の `red_evidence` は各 `ut_tc` に非0の終了コードを要する（`issue_envelope` の検査）。支援の正しさの検査であって対象の UT ではない | Red の試験と同じ file に置く（前の版の 10a〜10f） | 載せないので Red ログは無い。2a・2b とも `discover -s tests/agy_delegate` と CI の step で一緒に走る（7. に結果） |
| J30 | 試験と支援の module は100物理行以内に分けた（責務ごとの `test_managed_<対象>_<観点>.py` と共通の前提 `*_case.py`、閉包の計算の支援を起動口・python の辿り・shell の字句解析・前置きに分けた）。100行を超えて残す file は無い（10.） | 共通 guidance のコード構築原則（新規 Python module は100物理行以内）。`maintainability_lint` は `tests/` を対象外にするので試験の側で守る（F-607-72） | 超える file に理由を書いて残す | 既存の TC file の名前は変えず、中身を新しい file へ分けた。後続 WU の試験も同じ形で書ける |
| J31 | global の事前読取（19c・20c）、置換直後の読み直し（22a）、baseline の照合・記録（24e・26b）にも J21・J22 を適用する。24e は `settings_global_unreadable_or_invalid` で既存記録は不変。26b は `ValueError` で記録を作らず、既存の記録も保つ | 2. の契約。global の原データが読めない・一意に解釈できない場合、global の他メンバの変更や baseline 自体の破損としては判定できない。切替の読み直し段階は CP の専用理由で返す | permissions の fingerprint への寄与が無いことを根拠に、重複 key を読み飛ばす | 重複 key を無視する M56 と symlink を辿る M58 を検出する。19c・20c は entry とリンク先の不変、22a は読み直しエラー後に元へ戻さないことも確かめる |

### J23 の理由の集合

表の理由名にはすべて `settings_global_` が付く。17h〜17j の共通の読みは `unrecognized`（未知の規則や管理形との差）と
`allow_too_broad`（許可範囲を広げた状態、または依頼元の条件を満たさない既存 P）。表は入力に応じて認める追加の理由を示す。

| TC・入力 | 共通の2理由に加える理由 | 根拠 |
|---|---|---|
| 17h・20e の別の操作 | なし | W の read/write・command・deny は揃い、ask は空。別の操作を許す差だけがある |
| 17i の allow | `unreadable_or_invalid`・`command_not_read_only` | 群が list でなく、permissions 全体を不正と見なせる。群から command の2規則も取れない |
| 17i の ask | `unreadable_or_invalid`。値が `"x"`・`{"rules": []}`・`1` なら `ask_present` も含む | 型が不正。規則への変換前に提示された値を検査する読みでは、空の object と null を除いた例で ask に値がある。他の群は W の管理形 |
| 17i の deny | `unreadable_or_invalid`・`corpus_deny_missing`・`execution_deny_missing`・`instruction_deny_missing` | 群が list でなく、W の deny を読めない。通常の群比較を行う読みでは3種類の deny が欠ける |
| 17j の別 distro・`..`・字種 S の外の既存 P | `command_not_read_only`・`corpus_deny_missing`・`execution_deny_missing`・`instruction_deny_missing` | 別 distro や不適格な P の表記の規則は、現在の distro や有効な依頼元の表記の規則と一致しない。たとえば別 distro の N の規則は W の command と deny を含まないので、審査の例の2理由に加える。ask は空 |

17j の字種検査では不正な path 用の command 規則を生成できる場合はその規則を使う。生成が `ValueError` で拒否された場合は、既知の W 用の規則と
不正な P の read/write・deny を持つ global を分類する。baseline の path は passwd の home と設定 file の読取を扱い、字種 S のコマンド値にはならない。
surfaces は相対 path の定数と閉包、switch は W の管理形の書込を扱う。今回の横展開で、ASCII の悪い文字だけを代表とする別の path 試験は見つからなかった。

## 5. E の閉包の差

**差は無い。** branch `issue-607-agy-daily-use` の 6fa097dc の作業ツリー（この是正の変更を含む）で、起動口から求めた閉包は CP の19件と集合として一致した
（adr・agent_command_gate・agy_delegate・ai_layout・blocker_gate・branch_source・codex_hook_trust・codex_worktree_exec・draft_display・
dsv2・feedback_ledger・gitgate・guidance_sync・harness_trace・issue_envelope・issue_start・karte・karte_notify・karte_stop_once）。
閉包を求められない形（CP の (1)〜(5)）は0件。確かめ方: 09b がこの作業ツリーで problems 無しに通り、CP の19件を定数に持つ参照実装（8.）で 09a が通る。
F-607-69 の是正（既知でない前置きの後の起動を辿る。J26）の後も、実リポジトリの hook にその形は無く、閉包は変わらない。

計算（`tests/agy_delegate/hook_import_closure.py`）:
1. 起動口（`hook_entry_points.py`）: `.claude/settings.json` と `.codex/hooks.json` の各 `command`、`.githooks/pre-commit`。
2. shell の字句解析（`shell_words.py`。heredoc は `shell_heredocs.py`、括弧の対応は `shell_brackets.py`、語の組立ては `shell_command_state.py`）で
   heredoc・引用・`$(...)`・継続行・注釈・redirect を扱い、単純コマンドに分ける。
3. 前置き（代入・`exec`・`timeout`・`env`・`setsid`・`$limiter` のような変数）を外した先頭の語（`shell_prefixes.py`）で、python3 の (a)〜(d)、`bash`/`sh`/直接の path の起動、
   `source`/`.` の読込を取り出す（`hook_launch_forms.py`）。既知でない前置きのコマンドと W の外の path のコマンドは、引数の中の最初の python・`bash`・`sh` から辿る（J26）。
   `command -v python3`・注釈・文言の中の python3 は数えない。
4. path は `$CLAUDE_PROJECT_DIR`・`git rev-parse --show-toplevel`・`BASH_SOURCE`/`$0` と `dirname`・`cd ... && pwd` で W の root か script の位置から評価する（`shell_paths.py`）。
5. heredoc は AST で (b)（`sys.path.insert(0, ...)` の後の import）と (d)（標準ライブラリだけ）に分ける（`module_closure.py`）。
6. module は import 文（関数の中・相対を含む）を AST で辿り、python を先頭に置く argv の literal の `-m <W の package>` も起動口と同じく加える（`module_closure.py`・`python_reach.py`・`python_launches.py`）。
   `-m` で起動した package だけ `__main__` も辿る（import しただけの package の `__main__` は辿らない）。
7. 3つの hook の directory の下の script のうち辿っても到達しないものも起動口にする（実リポジトリでは0件）。

主な経路（09a の失敗時の message にも経路を出す）: agent_command_gate・issue_start・codex_worktree_exec は `.claude/hooks/agent-command-gate.sh` の heredoc (b)、
agy_delegate は `.codex/hooks/agy-reference-context.py`（(c)）、gitgate は `on-rate-limit.sh` → `setsid bash resume-watcher.sh` → `$limiter python3 -m gitgate`、
guidance_sync は `.githooks/pre-commit`、karte は `karte_notify` 等からの import と `issue_start/subagent_hooks.py`・`karte_notify/hook.py`・
`codex_worktree_exec/review_ingest_process.py` の `-m karte` の argv。`codex_worktree_exec/coverage_parity.py` の `-m unittest` は閉包の外（(4) に当たるが辿られない）。

## 6. fixture と環境

- 依頼元の配置: `worktree_layouts.py` が git の file の形どおりに合成する（本体の `.git/worktrees/<name>/gitdir`・`commondir`、linked の `.git` file）。
  実 git の配置は 01c の1件だけ（`git init`・`git worktree add`。本体の外と本体の `.claude/worktrees/` の下の2つ。git が無ければ skip）。
  git は fixture の作成にだけ使い、検証の呼出しの間は子プロセスの起動を失敗にする差替え（`no_child_processes`。捕らえる範囲は 2.）の下に置く。
- N の distro は `WSL_DISTRO_NAME=Test.Distro-1` に固定する（`.` と `-` を含め、escape を確かめる）。
- global の settings.json は一時 directory に置く。管理形の期待は CP の形から組み立て、コマンドの正規表現だけ実装（`read_only_command_rules`）から取る。
- baseline の private state は一時 home（`private_home.py`）。passwd の home を差し替え、祖先の所有者の検査だけを外し、`HOME` は別の囮 directory にする。
  書く試験は書き先を確かめてから書く（2. の依存の約束）。実 home・実 `~/.gemini`・実 `~/.local` に触れない。
- 時刻依存のデータは使わない（`recorded_utc` は UTC の形だけを見る。18c は `time.time` を遠い未来に差し替えて結果が変わらないことを見る）。実時間の待機は無い。

## 7. 2a の時点の結果

round 34 の是正で変更した TC 13件の実行は `python3 -B -m unittest tests.agy_delegate.<TC の stem> -v`（repo root、Python 3.12.3）。
13件の終了コードは各1。表は前回から変更の無い3件も含む。
失敗の理由はすべて `implementation_missing: agy_delegate.<対象の module>` の AssertionError。

| TC file | 試験 | FAIL | 対象の module | 通る試験 |
|---|---|---|---|---|
| test_managed_workspace | 7 | 7 | managed_workspace | なし |
| test_managed_workspace_not_root | 5 | 5 | managed_workspace | なし |
| test_managed_workspace_preconditions | 3 | 3 | managed_workspace | なし |
| test_managed_surfaces | 4 | 3 | managed_surfaces | 09b（実リポジトリの閉包の計算。対象の module を使わない） |
| test_managed_commands | 7 | 7 | managed_commands | なし |
| test_managed_commands_rejected | 6 | 6 | managed_commands | なし |
| test_managed_permissions | 6 | 6 | managed_permissions | なし |
| test_managed_classification | 7 | 7 | managed_classification | なし |
| test_managed_classification_reasons | 5 | 5 | managed_classification | なし |
| test_managed_classification_unrecognized | 5 | 5 | managed_classification | なし |
| test_managed_switch | 5 | 5 | managed_switch | なし |
| test_managed_switch_write | 3 | 3 | managed_switch | なし |
| test_managed_switch_replacement | 3 | 3 | managed_switch | なし |
| test_managed_baseline | 6 | 6 | managed_baseline | なし |
| test_managed_baseline_record | 6 | 6 | managed_baseline | なし |
| test_managed_baseline_unsafe | 3 | 3 | managed_baseline | なし |

TC 16件で81試験のうち FAIL 80件、通る1件（09b）。ERROR・収集失敗・skip は0件。支援の自己検査（TC ではない。J29）は
`test_support_hook_closure.py` の7試験と `test_support_isolation.py` の3試験で、どれも通る。
`python3 -B -m unittest discover -s tests/agy_delegate` は終了コード1。91試験のうち FAIL 80件・ERROR 0件・収集失敗0件・skip 0件。
通る11件は 09b と支援の自己検査の10件。
各試験は最初に（commands は setUp で）対象を取るので、未実装は subTest ごとでなく試験ごとに1件の FAIL になる。
`require_attr` は `ModuleNotFoundError` の名前が対象と一致するときだけ変換する（対象が在って import の中で別の例外が出れば、そのまま ERROR になる）。
既存の試験への影響は `python3 -B -m unittest discover tests -p 'test_agy_delegate_*'` が251件 OK、`python3 -B -m unittest tests.conflict_repair.test_verification_check` が8件 OK（いずれも終了コード0）
（2つの workflow の unittest job の step が一致する）。`discover tests` はこの directory を拾わない（J2）。
`maintainability_lint check` と `time_fixture_lint check` は違反0件で終了コード0。コミット前の `issue_envelope --repo . check` は
UT-TD・変更した TC・Red ログの HEAD との不一致だけを報告した（終了コード1）。作業ツリーの TC とログの SHA-256 は16組すべて TestDesign と一致した。

## 8. 参照実装による検証と変異

round 34 では作業ツリー外の一時コピーに前回の最小の参照実装（`managed_*.py` の7件）を置いた。書込・baseline の参照実装は、global が無い・directory
などで読取が `OSError` となる場合も公開境界では `ValueError` にした。変異を入れる前後に `discover -s tests/agy_delegate` の91試験がすべて通った（終了コード0）。
M52〜M61 を1件ずつ適用し、対象の試験が10件すべてで失敗した（各終了コード1、ERROR 0）。M01〜M51 は前回までの検出結果。M38〜M51 は失敗の message も確かめた。

| # | 壊し方 | 検出した試験 |
|---|---|---|
| M01〜M08 | 一覧の `^` を外す・検索の `$` を外す・要素に `.` `..` を許す・一覧の path に wildcard・N を escape しない・lookahead で末尾を固定・検索語に `*`・中間の要素に wildcard | commands・commands_rejected |
| M09〜M11 | E から guidance_sync を外す・E に tests を足す・G から CLAUDE.local.md を外す | surfaces |
| M12〜M14 | deny から G を外す・ask を空にしない・symlink の W を検査せず解決する | permissions |
| M15〜M19 | ask を見逃す・E の deny を見ない・依頼元の条件を見ない・規則を並びのまま比べる・余分な deny を見逃す | classification の3 file |
| M20〜M24 | permissions 以外を捨てる・既に W でも書く・一時 file を使わず直接書く・読み直さない・管理形でなくても切り替える | switch の3 file |
| M25〜M30 | 0644 で書く・`useG1Credits:false` を欠落と扱わない（24f でも検出）・偽値をすべて欠落と扱う・HOME を使う・保存内容を検査しない・file の検査を外す | baseline の3 file |
| M31〜M37 | 本体を判定しない・内側の worktree を見ない・git を起動する・W/tmp を作る・案内に path を入れる・`.git` の symlink を root とみなす・前提を検査しない | workspace の3 file |
| M38〜M40 | 値の文字類を ASCII の悪い文字だけの否定の文字類にする・二重引用符を許す・U+2019 だけを足す（F-607-62） | 12c |
| M41〜M43 | 区切りを半角空白の1回以上にする・区切りに tab も許す・`-SimpleMatch` を `-Pattern` と `-Path` の間にも許す（F-607-62） | 12f |
| M44 | allow の read_file・write_file・command だけを比べる（F-607-63 の recheck） | classification（17h）と switch（20e） |
| M45〜M47 | list でない群を空とみなす・別の distro の N を見逃す・依頼元 P の `..` を正規化して受け入れる（F-607-63） | 17i・17j |
| M48 | 祖先に directory の `.git` があれば root でないとする（F-607-68 の recheck） | 01d |
| M49・M50 | 起動 API を import 時に束縛する（`from os import system`）・import 時に束縛した `subprocess.run` で起動する（F-607-70） | workspace（`child_process_api_bound_at_import`・`child_process_launched`） |
| M51 | 閉包の支援が既知でない前置きの後を辿らない（F-607-69。支援の変異） | 10g |
| M52 | 余分な allow に対して空である ask の理由 `settings_global_ask_present` を返す（F-607-81） | 17h・20e（9サブケース） |
| M53 | W の字種 S を ASCII の記号・制御文字だけの否定の文字類に替える（F-607-82） | 05b・15b・17j（519サブケース） |
| M54 | コマンドの規則の先頭に `(?m)` を足す（F-607-83） | 13a（2規則） |
| M55 | コマンドの規則の先頭に `(?x)` を足す（F-607-83） | 13a（2規則） |
| M56 | 重複 key をトップレベルだけで拒む（F-607-84） | 17g・19c・20c・22a・24e・26b（17サブケース） |
| M57 | 読めない global に空 bytes の SHA-256 を返す（F-607-84） | 17g（不在・directory・symlink の3サブケース） |
| M58 | global の symlink を辿る | 17g・19c・20c・22a・24e・26b（7サブケース） |
| M59 | permissions が無い・空の設定に `settings_global_ask_present` を返す | 16d（2サブケース） |
| M60 | 複数の許可対象では妥当な `settings_global_allow_too_broad` に `settings_global_ask_present` を混ぜる | 17b（4サブケース） |
| M61 | baseline の不在や破損に `settings_global_other_members_changed` を混ぜる | 25a〜25c（16件） |

RE2 評価の支援も一時コピーで単独確認した。インライン flag の12例（設定・解除・グループ内・複合指定を含む）を検出して評価を拒んだ。
非捕捉グループ・escape した文字・文字 class・末尾の改行を含む既存の判定9例は期待どおりだった（終了コード0）。

F-607-70 の recheck: `pwd.getpwuid` を差し替えて一時の passwd home（outer）を持つ環境を作り、`getpwuid` を import 時に束縛した参照実装を先に import してから
baseline の3 file（15試験）を走らせた。書き先の確認があると14試験が書かずに失敗し（13件は「pwd.getpwuid を import 時に束縛している」、1件は 23a の置き場の不一致。
通る1件は読むだけの 25a）、outer には何も書かれなかった。確認を外して同じことをすると outer に `.local/state/agy-delegate/managed/v1/baseline.json` が書かれた
（確認が守る相手が実在する）。実 home の `~/.local/state/agy-delegate/managed` は作られていない。

## 9. 後続への引き継ぎ

- WU-607-managed の 2b: 2. の表の名前で7つの module を作る。新しい module は100物理行以内、`@dataclass` と処理の class を同じ file に置かない（I9）。
  分類の結果の型（`reasons`・`write_root`・`settings_sha256` を持つ）は dataclass にするなら別 file に置く。2. の依存の約束（home の引き方・起動 API と置換の呼出しの形）に従う。
- WU-607-flow の 2a: `workspace_reasons`・`workspace_guidance`・`classify_global_permissions`・`switch_managed_permissions`・`baseline_reasons` を runner に組み込む試験を書く。
  本体の作業ツリーへの `run`/`inspect`（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）はそこで書く。
  支援 module（`worktree_layouts.py`・`settings_fixtures.py`・`private_home.py`・`managed_support.py`・`*_case.py`）は再利用できる。
- WU-607-setup の 2a: setup apply は `write_managed_permissions` と `record_baseline` を使う前提で書ける。baseline を書く試験は `BaselineCase.guarded_record_baseline` か
  `PrivateHomeCase.assert_private_destination` で書き先を確かめてから書く。
- WU-607-docs の 2a: README の一覧 E・G・許可コマンドを `EXECUTION_SURFACE_PATHS`・`AGENT_INSTRUCTION_PATHS`・`READ_ONLY_COMMAND_NAMES` と照合する。
- CI（F-607-65。葉 CP の selected_solution の WU-607-managed と operational_verification）: `.github/workflows/tests.yml` の unittest job と
  `.github/workflows/conflict-repair-verify.yml` の verify-unittest job の同じ位置（Jev の suite の step の後）に、`Run agy_delegate test suite (Issue #607)`
  （run は `python3 -m unittest discover -s tests/agy_delegate`。`if`・`continue-on-error`・`-v` は付けない）を足した。
  2a での確かめ: `python3 -m unittest tests.conflict_repair.test_verification_check` が8件 OK、`discover -s tests/agy_delegate` の実行件数は91（2a なので FAIL 80件は想定どおり）。
  CI での観測（足した step が PR の head OID の unittest check で実行され、log の Ran の件数が同じ OID で手元に実行した件数と一致し、step が成功したこと）は、
  PR を開く 2b の独立レビューが1回行う。2b までは、この step が Red の試験の失敗を PR に出す（欠陥としない。葉 CP の operational_verification）。

## 10. 保守性（100物理行）

`tests/agy_delegate/` の file の物理行数（F-607-72。共通 guidance のコード構築原則）。100行を超える file は無い。

| file | 行 | file | 行 | file | 行 |
|---|---|---|---|---|---|
| hook_launch_forms.py | 100 | test_managed_permissions.py | 100 | shell_words.py | 99 |
| test_managed_classification_unrecognized.py | 98 | test_managed_baseline_record.py | 97 | test_managed_classification.py | 93 |
| test_support_hook_closure.py | 88 | test_managed_baseline_unsafe.py | 82 | test_managed_switch.py | 82 |
| test_managed_switch_replacement.py | 81 | managed_support.py | 80 | python_launches.py | 79 |
| test_managed_baseline.py | 79 | test_managed_commands_rejected.py | 78 | classification_case.py | 77 |
| module_closure.py | 76 | switch_case.py | 74 | python_reach.py | 72 |
| closure_repo_builder.py | 71 | worktree_layouts.py | 71 | test_managed_commands.py | 70 |
| re2_fullmatch.py | 67 | test_managed_workspace.py | 67 | test_managed_classification_reasons.py | 65 |
| private_home.py | 63 | settings_fixtures.py | 62 | test_managed_surfaces.py | 62 |
| test_managed_workspace_not_root.py | 62 | test_support_isolation.py | 61 | baseline_case.py | 59 |
| test_managed_switch_write.py | 58 | global_settings_cases.py | 57 | shell_prefixes.py | 57 |
| shell_paths.py | 54 | command_rule_case.py | 52 | hook_import_closure.py | 52 |
| workspace_case.py | 47 | test_managed_workspace_preconditions.py | 46 | shell_command_state.py | 42 |
| hook_entry_points.py | 40 | shell_heredocs.py | 34 | shell_brackets.py | 33 |
| outside_s_cases.py | 20 | shell_form_error.py | 5 |  |  |
