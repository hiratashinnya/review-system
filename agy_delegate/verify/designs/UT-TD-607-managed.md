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
- round 35 の是正（F-607-85〜88）ではテストと既存成果物を Codex 実行者が更新した。入力束縛・承認・葉 CP の SHA-256・着手時 HEAD `15091162` を照合した。
- 未決判断6点（J3・J11 の2点・J13・J23 の2点）の解消は test-writer の代行が行った（Claude 実行者として自分で著作し、Codex を起動していない。着手時 HEAD `dabbcbe0`）。
  代行の理由は継続検査が同じ role の再 dispatch を拒否するため（FBK-20261208-壊れたゲートは儀式なしで迂回する）。Claude で著作した理由は、Codex 実行者の起動前に
  `codex_worktree_exec` がリポジトリ全体に issue_envelope の check をかけ、直す当の TD-607-managed が status stop のため必ず拒否されるから
  （逐語「codex_worktree_exec: CODEX_EXEC_BINDING_INVALID: repository artifact validation: STOP/未解消finding/未決owner decision: TD-607-managed」）。
  壊れたゲートの迂回として、主文脈が Claude（opus・推論予算 xhigh。Codex の指定と同等以上）での著作を認めた。
  主文脈の判断で、6点を FBK-20261208-ロック待ちの細部は実装で決める の当てはめにより試験の作り手の判断とし、前の担当の推奨の読みをそのまま採った（4.）。
  試験・支援 module・Red ログは変えていない。
- TC: `tests/agy_delegate/test_managed_*.py` の16件（7.）。支援の自己検査は `test_support_hook_closure.py`・`test_support_isolation.py`・`test_support_re2.py`（J29）。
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
| `agy_delegate.managed_workspace` | `workspace_reasons(workspace: Path)` | 依頼元の理由の列。満たせば空。`workspace_is_main_worktree`（W/.git が directory）・`workspace_not_linked_worktree`（W/.git が「gitdir: 」で始まる通常 file でない）・`workspace_contains_other_worktree`（W 以外の登録済み worktree が W の内側にある）。複数なら全部。祖先の directory の `.git` は W の判定に使わない（本体の作業ツリーの下の linked worktree の root も受理する。01d）。git を起動せず、W の中に何も作らない。前提を満たさない入力（相対・存在しない・symlink の別名・`..`・字種 S の外）は受け付けない（`ValueError`。J3 の作り手の判断） |
| 同上 | `workspace_guidance(reasons)` | `workspace_is_main_worktree` か `workspace_not_linked_worktree` を含むとき、固定文の列（`git worktree add`・`--workspace`・`linked worktree` を含み、絶対 path を含まない。2つの理由で同じ文） |
| `agy_delegate.managed_surfaces` | `EXECUTION_SURFACE_PATHS` | 実行面 E（W の root からの相対名。Python package と `.git`・`.claude`・`.codex`・`.githooks`） |
| 同上 | `AGENT_INSTRUCTION_PATHS` | 指示文 G の7件 |
| `agy_delegate.managed_commands` | `read_only_command_rules(native_root: str)` | (一覧の規則, 検索の規則) の2つの正規表現本体（`command(regex:` と `)` を除く）。並びは固定しない。互換構文の評価は J7 |
| 同上 | `READ_ONLY_COMMAND_NAMES` | `Get-ChildItem` と `Select-String`（WU-607-docs が README の許可コマンド一覧と照合する正本の定数） |
| `agy_delegate.managed_permissions` | `managed_permissions(workspace: Path)` | `{"allow": [...], "ask": [], "deny": [...]}`。N は `//wsl.localhost/<WSL_DISTRO_NAME>/<W の path>`。不正な W・distro の不在・S の外の文字を含む distro は `ValueError` |
| `agy_delegate.managed_classification` | `classify_global_permissions(settings_path: Path)` | 属性 `reasons`（管理形なら空）・`write_root`（管理形のときの依頼元 P の WSL path。そうでなければ `None`）・`settings_sha256`（読めた bytes の SHA-256。不正な JSON や重複 key でも返す。無い・directory・symlink で読めなければ `None`）。書かず、子プロセスを起動しない |
| `agy_delegate.managed_switch` | `write_managed_permissions(settings_path, workspace)` | 現在の分類に依らず permissions だけを W の管理形にして書き、読み直す（setup apply 用）。permissions の欠落や空 object からも書ける。事前に global を読めない場合は J13。成功は空、読み直しの不一致は `settings_global_write_unverified` |
| 同上 | `switch_managed_permissions(settings_path, workspace)` | 現在がある依頼元の管理形でなければ書かずに分類の理由を返す（J11・J23・J24）。既に W の管理形なら書かない。そうでなければ書いて読み直す（run 用） |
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
| 05 | 相対・存在しない・symlink の別名・`..` は受け付けない。linked worktree W は祖先・中間・root の各要素で、12c と共通の字種 S の外の各文字を拒否する（J27） | invariants I2・I4 | なし（単体の前提） | 失 | 05a〜05b（workspace_preconditions） |
| 06 | 依頼元の検証は W の中に何も作らず、子プロセスを起動しない | invariants I2・interfaces run lock の「lock の前に依頼元の中に作るもの」 | なし（I2 の単体の性質） | 正 | 06a（workspace_preconditions） |
| 07 | G は CP の7件と一致 | interfaces 指示文 G の 2a の UT | ST-TC-607-14（文書と実装の一致） | 正 | 07a（surfaces） |
| 08 | E の形（相対・重複なし・4件を含む・G と交わらない） | interfaces 実行面 E | ST-TC-607-14 | 正・境 | 08a（surfaces） |
| 09 | E の Python package が起動口からの import 閉包と集合として一致（期待は閉包。19件を書かない）。閉包を求められること | interfaces 2a の UT（照合） | なし（CP の機械照合） | 正・失 | 09a・09b（surfaces） |
| 10 | 閉包の計算の支援の自己検査（(a)〜(d) の受理と辿り方、既知でない前置きの後の起動の辿り、(1)〜(5) の失敗） | interfaces script の辿り方・閉包の求め方・子プロセスの module・2a の UT (1)〜(5) | なし（試験の支援） | 正・失 | 10a〜10g（`test_support_hook_closure.py`。TC ではない） |
| 11 | 許可: 一覧の24通り、N と N 配下、検索語と最後の要素の wildcard、コマンド名の定数 | interfaces 読み取り専用コマンドの許可 | ST-TC-607-05（依頼 (i) で一覧と検索を実行させる）・ST-TC-607-13（一覧と実装の許可一覧の一致） | 正・境 | 11a〜11d（commands） |
| 12 | 不許可: CP が挙げる形、並び・重複・併用・未知のパラメータ・2つ目の path、S の外の文字（二重引用符・PowerShell が引用符とみなす非 ASCII・全角・CJK の記号・拡張 B を含む。N、P の中間と末尾、検索語を確認）、wildcard の位置、兄弟、前後の文字、区切り（半角空白1つ以外）と `-SimpleMatch` の位置 | 同上の 2a の UT | ST-TC-607-08 | 失・境 | 12a〜12f（commands_rejected） |
| 13 | 規則は RE2 互換でインライン flag を使わない（J7）。N だけから決まり、N を escape する | 同上 | ST-TC-607-05（依頼 (i) を agy の RE2 が許可する）・ST-TC-607-08（(c9) 依頼元の外のパス） | 境 | 13a〜13c（commands） |
| 14 | 管理形の allow・ask・deny の集合が CP の形と一致（corpus・E・G の deny を含む） | interfaces 管理形・I4 | ST-TC-607-06・07・08 | 正 | 14a〜14c（permissions） |
| 15 | 生成は W だけに依る。不正な W（12c と共通の字種 S の外の各文字を含む linked worktree も含む）・distro の不在と S の外の文字は `ValueError` | selected_solution 管理形・I4 | ST-TC-607-07（(b2) 依頼元と別の worktree） | 失・冪 | 15a〜15c（permissions） |
| 16 | 管理形の分類（W・別の P・存在しない P、群ごとの集合での比較）。permissions の無い・空の設定では J11 の理由と読めた bytes の SHA-256 | selected_solution run ごとの切替・interfaces 比較 | ST-TC-607-05（② で A の管理形を B の管理形へ切り替える） | 正・境 | 16a〜16d（classification） |
| 17 | 各理由（ask・allow_too_broad・command・corpus・E・G・unrecognized・unreadable_or_invalid）。値の異なる重複 key（トップレベルと permissions 内の allow・deny）、読めない global の SHA-256 の `None`。別の操作・list でない群・別 distro・`..`・P の各要素や distro の字種 S では J23 の理由 | failure_behavior | ST-TC-607-10（s1〜s4） | 失 | 17a〜17e（classification_reasons）・17f〜17j（classification_unrecognized） |
| 18 | 全理由を返す・書かない・時刻と worktree の追加で変わらない | failure_behavior 冒頭・I7 | ST-TC-607-10（止まった run が設定を書かない）・ST-TC-607-05（② の worktree の追加と ④ の24時間で止まらない） | 正・冪 | 18a〜18c（classification） |
| 19 | 書込は permissions だけを置き換える（欠落・空 object・全群が空の場合を含む）。壊れた・重複 key のある・読めない global は理由か `ValueError` で拒み、元を保つ | I3・selected_solution run ごとの切替 | ST-TC-607-05（run が W の管理形を書いて残す） | 正・失 | 19a〜19c（switch_write） |
| 20 | 切替: 別の P から W へ。既に W なら書かない（2回目も）。管理形でなければ分類と同じ妥当な理由を返し、元を保つ。重複 key・読めない global・permissions の欠落や空 object・list でない群・不正な P・余分な allow も含む（J11・J23・J24） | selected_solution run ごとの切替 | ST-TC-607-05（② の切替と同じ依頼元の2件目）・ST-TC-607-10（管理形でない状態で書かない） | 正・冪・失 | 20a〜20e（switch） |
| 21 | 置換は同じ directory の一時 file から。失敗時は J13 の例外となり、元が残り一時 file が残らない | I3 | なし（単体の性質） | 正・失 | 21a〜21b（switch_replacement） |
| 22 | 書込・切替とも、読み直しで余分な command・permissions の欠落や空 object・壊れた JSON・重複 key・読めない global を検出すると `settings_global_write_unverified`、自動では戻さない | failure_behavior settings_global_write_unverified | なし | 失 | 22a（switch_replacement） |
| 23 | baseline の置き場（passwd の home）・権限（0600・0700・同 UID）・内容の形 | interfaces baseline | なし（ST-TC-607-05 の前提の設定適用が baseline を記録し、ST-TC-607-10 の s5・s6 がそれと照合するが、置き場・権限・形は実機で確かめない） | 正 | 23a〜23c（baseline_record） |
| 24 | 照合: 一致、permissions だけ・鍵の順・`useG1Credits:false` の削除と欠落からの追加は一致（両方向）。他メンバまたは project・shared の変化はそれぞれの理由。壊れた・重複 key のある・読めない global は理由 `settings_global_unreadable_or_invalid` で記録は不変 | interfaces baseline・failure_behavior | ST-TC-607-10（s5・s6） | 正・失 | 24a〜24f（baseline） |
| 25 | baseline が無い・壊れている・安全でない場合の理由は `settings_baseline_missing` のみ | failure_behavior settings_baseline_missing | なし | 失 | 25a〜25c（baseline_unsafe） |
| 26 | 再記録は置換。書けない、または global が壊れた・重複 key がある・読めないときは `ValueError`。baseline を新規に作らず既存の記録を保つ。設定 file を変えない | interfaces baseline・I8 | なし（再記録を実機で確かめる ST は無い） | 冪・失 | 26a〜26c（baseline_record） |
| 27 | 試験の隔離の支援の自己検査（子プロセスの検査が subprocess・import 時に束縛した Popen・os の起動 API を捕らえ、import 時に束縛した起動 API を拒むこと、baseline の書き先の確認が一時 home の外と実 passwd の束縛を拒むこと） | invariants I2（子プロセス0）・interfaces baseline の置き場（試験の前提） | なし（試験の支援） | 正・失 | 27a〜27c（`test_support_isolation.py`。TC ではない） |
| 28 | RE2 評価の支援の自己検査（繰り返し・グループ・flag・escape・class の拒否、共通構文の受理と評価） | interfaces 読み取り専用コマンドの許可 | なし（試験の支援） | 正・境・失 | 28a〜28d（`test_support_re2.py`。TC ではない） |

IT-TC-607-01（U3 (2)）は WU-607-flow の 2a で `tests/agy_delegate/` に置く（葉 CP の operational_verification）。

## 4. 試験が固定した判断（CP が沈黙・曖昧な点）

**作り手の判断（J3・J11 の2点・J13・J23 の2点）**: この6点は葉 CP の文言だけでは一意に決まらず、2a round 35 では TestDesign に未決の owner 判断として残していた。
どれも、CP が定める理由の語彙（と 2. の公開境界の例外）の中で、まれな不正な入力をどの理由で（あるいは例外で）断るかの細部である。
どの読みでも結果は「断る・書かない」（依頼元や設定を受け付けず、設定を書かない。J13 は置換に失敗して元の bytes を保つ）で、安全側の挙動は変わらない。
オーナーの既存判断 FBK-20261208-ロック待ちの細部は実装で決める（逐語「それ実装では？上流工程で決めること？」。CP が決めない細部は上流で決めず作る側で決める）と
同じ種類なので、主文脈の当てはめに従い、オーナー判断ではなく試験の作り手の判断とした。読みは前の担当の推奨のまま採り、試験は変えていない。
採らなかった案は各行の代替案の列のとおりで、CP に専用の理由や返し方を定める案（上流で決める）も同じ FBK により採らなかった。
葉 CP 自身も、実行ファイルの同一性の不一致の理由名などを「実装で決め、文書と一致させる」としている（failure_behavior）。2b はこの読みどおりに実装する。

| # | 選んだ読み | 根拠 | 代替案 | 実装が違う選択をしたときの影響 |
|---|---|---|---|---|
| J1 | module と関数の名前は 2. の表 | CP は「新しい module に置く」だけ。`managed_` の接頭辞で責務を揃え、分類と書込を別 module にした（100行の既定） | `managed_settings` に分類と書込をまとめる | 名前が違えば全試験が `implementation_missing` のまま。名前を変えるなら UT-TD と試験の改訂が要る |
| J2 | `tests/agy_delegate/` に `__init__.py` を置かない | 置くと `python3 -m unittest discover tests` が `tests/` を sys.path の先頭に入れ、この directory が package `agy_delegate` として import され、実 package を隠す（`tests/issue_envelope_tests/` が別名にしている理由と同じ）。`tests/jev_hooks/` 等と同じ扱い。オーナー判断 2026-12-19 でこの進め方を続けるとした（葉 CP の selected_solution） | 別名の directory（`tests/agy_delegate_tests/`）にする | `discover tests` はこの directory を拾わないので、CI は専用 step（`discover -s tests/agy_delegate`）で実行する。この是正で両 workflow に step を足した（9.） |
| J3 | 作り手の判断。相対・不在・symlink の別名・`..`・字種 S の外であれば `ValueError`（05a・05b） | 葉 CP の文言では一意に決まらない。failure_behavior の3理由は本体・linked root でない配置・内包に対応する。05b の `.git` は正常な linked root の形で、この3理由には該当しない。前提を満たさない W をどの理由か例外で断るかの細部で、どの読みでも W を受け付けず、W の中に何も作らない（I2）。FBK-20261208-ロック待ちの細部は実装で決める の当てはめ（上の段落） | 前提違反専用の理由を CP に定義する（上流で決める。FBK-20261208 により採らない）。3理由のどれかを返す（定義が当たらない） | 理由なしの受理と、定義が当たらない理由を返す実装を検出する |
| J4 | 「内側の登録済み worktree」は、W が属する repository（W の .git file の commondir、無ければ最も近い祖先の .git）の `.git/worktrees/*/gitdir` から読む。本体の作業ツリーや root でない directory でも、内側に登録済み worktree があれば理由を足す | CP「登録済み worktree は本体の .git/worktrees/*/gitdir から読む」「複数に当たれば全部を返す」 | 本体の作業ツリー・root でない directory では contains を見ない | 2つの理由の両方を期待する 02c・04a・04b が失敗する |
| J5 | `.git` が symlink、または「gitdir: 」で始まらない file なら root ではない | CP「W/.git が「gitdir: 」で始まる通常 file」 | symlink を辿る | 03c が失敗する |
| J6 | 案内は固定文の列で、2つの理由で同じ文、絶対 path を含まない。contains だけのときの案内は固定しない | CP の interfaces Result.guidance | 理由ごとに文を変える | 02a・02b が失敗する |
| J7 | 同じ意味を確かめた字句の許可リストで規則を読む。`$`・`\z` を `\Z` に読み替えて `re.search` で評価する。詳しい構文は下の「J7 の構文と Python での確認」 | CP は RE2 互換と全体一致を求める。flag・拡張グループ・英数字 escape・曖昧な文字 class・上限外の繰り返しは下記の条件で拒む | RE2 で評価するには、この標準ライブラリだけの試験に依存を加える必要がある | 13a は規則を、28a〜28d は支援の許可と拒否を確かめる |
| J8 | `Select-String -Path` の wildcard は N の後の最後の要素だけ。N 自身に付けた `N*`・`N?` は不可。要素から除くのは `.` と `..` だけ（`...`・`a..b`・`.git` は可） | CP「<P> は N で始まる W 自身かその配下」「最後の要素に * と ? も使える」「. と .. を要素に持たない」。`N*` は N の兄弟に一致する | `N*` を許す | 12d が失敗する（兄弟の directory を検索できてしまう） |
| J9 | `READ_ONLY_COMMAND_NAMES` を足す | ルート CP「README の許可コマンド一覧が実装の許可一覧の定数と集合として一致」の定数が要る | WU-607-docs の 2a で決める | 11d が失敗する |
| J10 | 分類の結果の属性は `reasons`・`write_root`・`settings_sha256`。JSON でなくても読めた bytes の SHA-256 を返す | CP の inspect の出力（settings_sha256） | 読めても不正なら `None` | 17g が失敗する |
| J11 | 作り手の判断の2点。(1) permissions キーの欠落: 16d と 20c は、欠落なら `unreadable_or_invalid`、空 object（全群を空で明示する場合を含む）なら `unrecognized`。(2) read と write の対象が無いか複数のときの command・deny の比較先: read と write に共通する妥当な N が1つのときだけ比較する。17b は `allow_too_broad` | 葉 CP の文言では「permissions が object でない」にキー欠落を含むか、また対象が無いか複数のとき command と deny を何と比較するかは一意に決まらない。(1) は欠落を object が得られない読取と読む。(2) は比較先が一意でない入力に command・deny の理由を足さない。不適格な既存 directory の完全形は `allow_too_broad`。W の中の部分 path は J24。どちらも管理形でない設定をどの理由で断るかの細部で、どの読みでも管理形でないと分類し、切替は書かない。FBK-20261208 の当てはめ（上の段落） | (1) 欠落を未知の差とする。(2) 対象が決まらなくても command の数や deny の種類別に理由を返す。どちらも CP に専用の定めを置く案（上流で決める）は FBK-20261208 により採らない | 16d と 20c が同じ入力に同じ理由を求める。17b も文言の当たらない追加理由を拒む |
| J12 | 余分な deny（未知の構文・依頼元の外・`..`・`//`・`/**`・W の中の別 path・deny の中の `read_file`）と未知の群は `settings_global_unrecognized` だけ | CP「上の分類に当たらない差」。ルート CP の permission_root 試験の改訂の読み | 余分な deny を許す | 17f が失敗する |
| J13 | 19c は事前に global が読めない・解釈できないなら `ValueError` か `settings_global_unreadable_or_invalid`。20c・20e は分類と同じ理由。21b の OS の置換失敗は作り手の判断で `OSError` か `ValueError` の例外。22a の読取・比較失敗は `settings_global_write_unverified` | I3 と failure_behavior。置換が失敗して読取段階に進めない場合の返し方は葉 CP の文言では一意に決まらない。`write_unverified` の定義は書いた後の読み直しなので当たらない。返し方の細部で、どの読みでも失敗として返し、元の bytes を保ち一時 file を残さない（21b が確かめる）。FBK-20261208 の当てはめ（上の段落） | 置換失敗の理由を CP に明記し、理由として返す（上流で決める。FBK-20261208 により採らない） | 未定義の理由で置換に失敗したと返す実装や、読取段階の理由を混同する実装を検出する |
| J14 | baseline の project・shared が無いときは `{"exists": false, "sha256": null}`。`global_other_sha256` は直列化を固定せず、64桁の16進と、鍵の順・空白・permissions・`useG1Credits:false` の削除と追加で変わらないことだけを見る。`recorded_utc` は UTC の ISO8601 | CP「project と shared（それぞれ exists と sha256）」「canonical JSON の SHA-256」 | canonical の直列化（`native_paths.digest_value`）を固定する | 23c・24b・24f が失敗する |
| J15 | `useG1Credits` は厳密な `false` と欠落を同じに扱い、両方向（false の削除・欠落からの false の追加）を一致とする。`true`・`0`・`"false"`・`null` は、記録が false でも欠落でも変更とする（24b・24c・24f） | 葉 CP の baseline の形は `global_other_sha256` の1値で、正規化（厳密な false を欠落と同じに扱う）が記録と照合の両側に掛かるため、CP の定義が対称な挙動を決める（F-607-64） | 欠落から false への向きを試験しない（前の版。CP の挙動が未検証のまま残る） | 片方向だけを一致とする実装（記録の形を変えないと作れない）と、正規化を外した実装（M26）は 24b か 24f で失敗する |
| J16 | 無い・安全でない baseline（0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink・大きすぎる・形の違反）では `settings_baseline_missing` だけを返す。大きさの上限は固定せず 2MiB で試す | CP の「baseline が無いか壊れている」と既存 `cohort_private_io` の検査。global と各層の設定は変えていないため、違いを示す他の理由は当てはまらない | 安全でない baseline に別の理由名を付ける | 25a〜25c は `settings_baseline_missing` 以外の理由も拒む（M61） |
| J17 | baseline の home は passwd の home（`HOME` は囮にして使わないことを確かめる） | 既存 `cohort_paths`（HOME の自己申告を使わない）と CP の流用の記述 | `HOME` を使う | 23a・23b が失敗する |
| J18 | 閉包を求められない形 (5) に、CP の列挙と同じ種類の `os.popen`・`os.posix_spawn*`・`__import__` を加えた | 子プロセスの起動・動的 import の同じ種類。実リポジトリの閉包には無い | CP の列挙だけにする | 将来これらが閉包に入ると 09a・09b が失敗する（黙って見落とさない） |
| J19 | `bash`・`sh` に script の operand が無い（`curl ... \| sh` のように標準入力から読む）ときは W の script を起動しないとして辿らず、失敗にもしない。`bash -c` は (3) で失敗にする。shell の (a) の `-m` が W にも標準ライブラリにも無い module なら (1) で失敗にする | `.claude/hooks/install_pkgs/install_pkgs.sh` は network から取った script を sh に渡すだけで W の script ではない（CP「install_pkgs.sh は python3 を起動しない」） | 標準入力の sh も失敗にする | `cat x.sh \| bash` のような W の script の流し込みは見落とす（実リポジトリには無い） |
| J20 | TestDesign の置き場は repo 直下の `test_design/TD-607-managed.toml` | `issue_envelope/README.md`「TD は test_design/TD-<issue>.toml に置く」。WU ごとに分けるため id に `-managed` を付けた | `agy_delegate/test_design/` に置く | どちらも `issue_envelope` の配置検査を通る |
| J21 | global のトップレベルの permissions と入れ子の allow・deny に値の異なる重複 key を作る。後の値は正常な fixture と同じ。例として allow の前の値は `read_file(C:/)`、deny の前の値は空配列（後の値が空なら異なる規則を1つ入れる） | 重複 key は読み手が前後どちらの値を採るかで設定が変わるため、CP の failure_behavior の「JSON でない」に含める。既存の `agy_delegate.strict_json.load_json` も全階層の重複 key を拒否する | トップレベルでだけ拒否するか、後の値を採る | トップレベルだけ検査する実装でも 17g・19c・20c・22a・24e・26b が失敗する。17g は `settings_global_unreadable_or_invalid`、`write_root` は `None`、`settings_sha256` は読めた原 bytes の SHA-256 |
| J22 | 無い・directory・symlink の settings.json は読めない global とする。symlink の先には読める正常な file を置く | 既存の `agy_delegate.settings_file_read.read_settings_bytes` は通常 file 以外と symlink を拒否する。CP の failure_behavior の「読めない」に該当する | symlink の先を読み込むか、読めない場合を空 bytes とみなす | 17g は `settings_global_unreadable_or_invalid` と `write_root`・`settings_sha256` の `None` を見る（M57・M58）。書込・切替・baseline の扱いは J31 |
| J23 | 17h〜17j と 20c・20e は、下の入力×理由表と `permission_reason_cases.py` の集合を完全一致で確認する。作り手の判断の2点。(1) list でない群は `unrecognized`、ask_present は規則の list が空でないときだけ。(2) 正しい表記でない native（別 distro・`..`・不正な distro）は N として束縛できず `unrecognized`。字種 S を外した既存の WSL directory は `allow_too_broad` | 葉 CP の文言では list でない群の理由、list でない ask の空の意味、非正規な native 表記で比較する対象は一意に決まらない。どちらも管理形でない設定をどの理由で断るかの細部で、どの読みでも管理形でないと分類し、切替は書かない。FBK-20261208 の当てはめ（上の段落） | (1) 不正な群を `unreadable_or_invalid` に含める。空の deny と同様に比較する。(2) native の別表記を既存 directory に解決して理由を選ぶ。どちらも CP に専用の定めを置く案（上流で決める）は FBK-20261208 により採らない | 設定が同じ分類と切替で同じ結果になる。分類時の `write_root` は `None` |
| J24 | 17b・20e とも、W の管理形に `read_file(N/x)` または `write_file(N/x)` を1つ足すと `{settings_global_allow_too_broad}` | CP の「read と write の対象が複数ある」。read と write に共通する N は一意に W を指し、もとの2 command と全 deny が揃う。ask は空。同じ fixture を `additional_file_targets` から取る | command や deny の比較先に部分 path も含める（比較先の論点は J11） | M62 で `command_not_read_only` も返すと、両方が失敗する |
| J25 | 別の操作の規則の引数は、既存 `agy_delegate.settings_decoders.RULE`（`<操作>(<任意の引数>)`）の形に合わせた例（URL・server 名・N・`*`）で試す | agy の実際の引数の書式はリポジトリに無い。分類は引数に依らず操作で管理形でないと決まる | agy の文書の書式に合わせる | 引数の書式で分類を変える実装でも、管理形の4規則に無い規則は管理形でないので試験は変わらない |
| J26 | 閉包の計算で、既知の前置き（代入・`exec`・`timeout`・`env`・`setsid`・`$limiter` 等）以外のコマンド（`nice`・`stdbuf`・`flock "$LOCK"`・`xargs`・`sudo`）と W の外の path のコマンド（`/usr/bin/env` 等）の引数に置かれた python（`python`・`python3`・`python3.N`）と `bash`・`sh` は、その位置からの起動として辿る（(a) なら閉包に入れ、(a)〜(d) でなければ (1)、`sh -c` なら (3)）。`which python3` のように起動でない引数も起動として扱い (1) にする（誤検出は失敗の側） | CP の (1) は「$limiter のような前置きの直後」の python3 も起動に数え、新しい形を黙って見落とさないことを求める（F-607-69）。辿れば E を広げる側（deny が増える側）に倒れる | (1) の problem にする（辿らない） | 前の版は黙って捨てたので、`nice python3 -m <package>` の package が閉包から落ちて E の不足を見逃した。problem にする選び方でも見落としは無いが、09a が理由の無い失敗で止まる |
| J27 | 05b・15b・17j・20c は W の祖先・中間・root、12c は N の distro と W の各要素と、P の中間・末尾と T で、同じ205文字を各位置に使う。15c・17j・20c も distro の205文字を試す | I4 の値は N を含めて S に限る。N の distro は WSL 側の workspace path を取る 05b の引数に含まれず、N を組み立てる側で検査する。`*`・`?` は検索の P の末尾だけを不許可例から除く。NUL はファイル名を作れず共有集合外、`/` は区切りで S 内 | 位置ごとに代表文字を選ぶ | 変異で字種を広げた位置と試験の対応を 8. に記録する |
| J28 | 要素の区切りは半角空白1つだけで、二重の空白・tab・空白と tab・NBSP・U+3000・区切りの欠落は、どの要素の間でも不許可。`-SimpleMatch` は最後だけ（`-Pattern` と `-Path` の間、先頭、2か所は不許可） | CP「要素の区切りは半角空白1つ」「Select-String -Pattern '<T>' -Path '<P>' の順で、最後に -SimpleMatch を0回か1回」 | 空白の1回以上を許す | 区切りを広げた規則（M41・M42）と `-SimpleMatch` の位置を広げた規則（M43）は 12f が失敗する |
| J29 | 支援の自己検査（10a〜10g・27a〜27c・28a〜28d）は `test_support_*.py` に置く | 2a でも通り、TestDesign の `ut_tc` に入れると各 TC の `red_evidence` に非0の終了コードを求める検査と食い違う | Red の TC に混ぜる | 支援の自己検査は 2a・2b とも専用 discover と CI step で走る（7.） |
| J30 | 試験と支援の module は100物理行以内に分けた（責務ごとの `test_managed_<対象>_<観点>.py` と共通の前提 `*_case.py`、閉包の計算の支援を起動口・python の辿り・shell の字句解析・前置きに分けた）。100行を超えて残す file は無い（10.） | 共通 guidance のコード構築原則（新規 Python module は100物理行以内）。`maintainability_lint` は `tests/` を対象外にするので試験の側で守る（F-607-72） | 超える file に理由を書いて残す | 既存の TC file の名前は変えず、中身を新しい file へ分けた。後続 WU の試験も同じ形で書ける |
| J31 | global の事前読取（19c・20c）、置換直後の読み直し（22a）、baseline の照合・記録（24e・26b）にも J21・J22 を適用する。24e は `settings_global_unreadable_or_invalid` で既存記録は不変。26b は `ValueError` で記録を作らず、既存の記録も保つ | 2. の契約。global の原データが読めない・一意に解釈できない場合、global の他メンバの変更や baseline 自体の破損としては判定できない。切替の読み直し段階は CP の専用理由で返す | permissions の fingerprint への寄与が無いことを根拠に、重複 key を読み飛ばす | 重複 key を無視する M56 と symlink を辿る M58 を検出する。19c・20c は entry とリンク先の不変、22a は読み直しエラー後に元へ戻さないことも確かめる |

### J7 の構文と Python での確認

規則を字句に分け、以下の構文を受け付ける。字句を通した後で Python の `re.compile` により括弧、範囲、量指定の位置を確認する。

- リテラルは印字可能な ASCII と S の非 ASCII 文字を使える。演算子と同じ記号をリテラルとして使うときは ASCII 記号を escape する。`\.`・`\-`・`\/`・`\ ` も使える。`.` は既定の1文字（改行を除く）。
- 文字 class は `[...]` と `[^...]`、単文字・範囲・escape した ASCII 記号を使える。先頭のリテラル `]` は `\]` と書く。入れ子の `[`、POSIX class、escape していない `&&`・`--`・`||`・`~~`、英数字の escape は拒む。
- グループは捕捉 `(...)` と非捕捉 `(?:...)`、選択は `|`。名前付き捕捉は両方の書式を拒む。許可規則の評価で捕捉名を使わず、Python 3.12.3 が2つの書式の一方だけを解釈するため。
- 繰り返しは `*`・`+`・`?`・`{n}`・`{n,}`・`{n,m}` と後ろに `?` を付ける lazy 形を使える。ASCII 10進数字を使い、空白と余分な先頭ゼロは拒む。最小値と指定された最大値は 1000 以下で、小さい順に書く。入れ子では、同じ階層の最も大きい計数と外側の計数を掛け、1000 を超えれば拒む。`{n,}` は n、回数の上限を指定しない `*`・`+`・`?` はこの積で1と扱う。入れ子の積の制限は、呼出し元が示した `parse.cc` の `RepetitionWalker` に関する実装の知識で、安全側の試験を採った。RE2 の公式 syntax の文書では入れ子の積を確かめていない。
- アンカーは `^`・`$`・`\A`・`\z`。class の外にある `$`・`\z` は Python の `\Z` に読み替えて文字列末尾だけに一致させる。`re.search` で評価し、両端は規則自体で固定する。12e が前後の余分な文字を検出する。

RE2 側は呼出し元が 2026-12-20 に取得した公式 syntax の要約に基づく。Python 側は手元の `python3 --version`（3.12.3）、`python3 -B -m pydoc re`、`re.compile` と `re.search` で次の差を確かめた。Python の他の版の挙動と RE2 本体での評価は未実測。 [RE2 Syntax](https://github.com/google/re2/wiki/Syntax)

| 拒む構文 | RE2 と Python 3.12.3 の差、またはこの支援で拒む理由 |
|---|---|
| `{,255}`・`{,}`・`{1, 2}`・`{01}` | 先頭2例は Python では下限0の量指定で、RE2 では文字どおり。空白入りは Python では文字どおり。先頭ゼロの Python の受理も確認し、支援は表記を絞って拒む。後ろ2例の RE2 本体は未実測 |
| `{1,4096}`・`{1001}`・`{2,1001}`・`{1001,}`・`(?:a{100}){11}` | Python は回数と入れ子を受理する。RE2 公式 syntax の明記は単独の最小値・最大値の上限1000まで。入れ子は上記の暫定的な制限 |
| `a**`・possessive（`a*+` 等） | Python は前者を multiple repeat として拒み、後者を受理する。RE2 は前者をまとめ、後者は公式 syntax で非対応 |
| lookaround・atomic group・コメント・後方参照・条件分岐・特殊グループ | Python は lookaround、`(?>...)`、`(?#...)`、`(?P=name)`、定義済みグループへの `\1`、条件分岐を受理した。RE2 はこれらを拒む。Python のパターンでも `\g<1>` は拒否される |
| 名前付き捕捉と全インライン flag | RE2 は両方の名前付き捕捉を掲載する。Python は `(?P<n>...)` を受理し、`(?<name>...)` を拒んだ。RE2 の `U` は Python で使えない。Python には `a/u/x` があり、`L` は str では使えない。共通の `i/m/s` も使わない。Python の `i` が `K` を `k` に一致させることを確認し、パラメータ名は CP の表記で固定する |
| Perl class・単語境界・`\Z`・`\G` | Python の既定の `\d` は全角数字、`\s` は NBSP、`\w`・`\b` は漢字にも効く。RE2 は ASCII の意味。Python は `\Z` を受理し、`\G`・`\z` を拒んだ。RE2 の公式 syntax は `\z` を掲載し、`\Z`・`\G` は非対応 |
| `\0`・`\123`・`\x41`・`\x{41}`・`\C`・`\Q...\E`・`\pN`・`\p{Greek}`・`\N{name}`・`\u`・`\U` と制御文字 escape | Python の `\0`・`\123` は8進、`\x41` は16進。桁によって後方参照との区別が必要なので、同じ例も含め英数字 escape はアンカー2種に限る。RE2 の `\x{...}`・`\C`・`\Q...\E`・`\p...` は Python が拒み、Python の `\N{name}`・Unicode escape の `\u`・`\U` は RE2 が拒む |
| POSIX class・入れ子の `[`・集合演算に見える文字列 | `[[:alpha:]]`・`[a&&b]`・`[a--b]`・`[a&#124;&#124;b]`・`[a~~b]` は Python で `FutureWarning` が出た。`[a--b]` は範囲のエラーにもなった。RE2 の POSIX class を Python に委ねず、集合演算の解釈にも依存しない |

## 4b. 種類別の網羅的な洗い出し（round 35 の是正）

### (1) 入力と理由

`tests/agy_delegate/` の16 TC と `classification_case.py`・`switch_case.py`・`baseline_case.py`・`global_settings_cases.py`・`settings_fixtures.py` の理由を比較した。`assertIn`・`assertLessEqual`・`assertEqual`・`assert_allowed_reasons` と前提拒否の helper を確認した。以前の許容集合 `EXTRA_ALLOW_REASONS`・`NON_LIST_REASONS`・`INVALID_REQUESTER_REASONS`・`MISSING_PERMISSIONS_REASONS` と、空でない部分集合なら通す helper を除いた。分類と切替の共有入力・期待値は `permission_reason_cases.py` にまとめた。

表の短い名前は `settings_global_` の後ろの部分。project・shared・baseline の理由は正式名で記す。列「理由」はその入力と処理段階で認める集合全体。空集合は成功。他の理由は認めない。CP の「複数に当たれば全部」は、入力と比較先の両方が決まる 17d・18a・24d でも検査する。
印「作り手の判断」は、葉 CP の文言で一意に決まらず、4. の J3・J11・J13・J23 で試験の作り手が決めた読み（FBK-20261208-ロック待ちの細部は実装で決める の当てはめ）。

| TC と入力 | 理由 | 葉 CP の定義と照合した結果 |
|---|---|---|
| 16a〜c・18c・20a〜b・20d。W、別の P、不在 P の完全形。並び・重複・空 ask の省略、時刻と worktree の追加 | ∅ | 「群ごとの規則の集合」「省略された群は空」、I7。不在 P も run ごとの切替の定義に含む |
| 16d・20c。permissions キー欠落 | `unreadable_or_invalid`（作り手の判断、J11） | 「permissions が object でない」に欠落を含むかは葉 CP で一意に決まらず、含むと読んだ（J11）。読めた bytes の hash は返す。比較先も空でない ask もない |
| 16d・20c。空 object、または全群を空 list で明示 | `unrecognized`（作り手の判断、J11） | object なので `unreadable_or_invalid` に当たらない。省略時も明示時も群の集合は空。対象 N を決められず、その command や deny の欠落は判定しない（J11） |
| 17a・20c。設定の ask に規則を追加 | `ask_present` | 「ask が空でない」。W の allow と deny は完全形 |
| 17b・20e。W の完全形に `read_file(N/x)` または `write_file(N/x)` を追加 | `allow_too_broad` | 「read と write の対象が複数ある」。両方に共通する N は W。W の command と deny は揃い、他の理由は当たらない（J24） |
| 17b。別の linked root を read/write 両方に追加、または W の read と別 root の write | `allow_too_broad` | 「read と write の対象が複数ある」。共通の比較先が複数、または0のため command と deny には理由を足さない（作り手の判断、J11） |
| 17b。本体・本体の子・別 worktree 内包の親を対象にした完全形 | `allow_too_broad` | 「依頼元の条件を満たさない既存の directory」。入力の N 用に command と deny が揃う。別の N を比較先にしない（J11） |
| 17c・20c。W または P の command に余分、欠落、置換 | `command_not_read_only` | 「command の規則が管理形の2規則と一致しない」。対象と deny は揃う |
| 17d。corpus の deny だけを除く | `corpus_deny_missing` | 「対象の doc-system-v2/nodes の deny が無い」。E と G は揃う |
| 17d。deny 群自体を省く | `corpus_deny_missing`・`execution_deny_missing`・`instruction_deny_missing` | 「省略された群は空」。完全な allow が指す W について3種類とも無い |
| 17e。E の各要素または G の各要素の deny を1つずつ除く | `execution_deny_missing` または `instruction_deny_missing` | 「対象の実行面 E のいずれかの deny が無い」または「対象の指示文 G のいずれかの deny が無い」。除いた種類だけ |
| 17f。余分な deny（外・別 path・不正な構文）・未知の群 | `unrecognized` | 「上の分類に当たらない差（未知の群・規則）」。必要な規則は揃う |
| 17g・20c・24e。global の不在・directory・symlink、壊れた構文・UTF-8・全階層の重複キー、トップレベルが配列 | `unreadable_or_invalid` | 「global を読めない、JSON でない、permissions が object でない」。トップレベルの配列には permissions object が無く、重複キーは既存の strict JSON 読取が拒む（J21・J22）。メンバの違いや個別の群の差は示せない |
| 17g・20c。permissions が配列・文字列・null・整数・真偽値 | `unreadable_or_invalid` | これらの値は「permissions が object でない」。19 では設定の置き換え、24 では permissions を除いた fingerprint を扱う |
| 17h・20e。read_url・execute_url・mcp・unsandboxed の6例を追加 | `unrecognized` | 「未知の群・規則」。read_file・write_file の対象は W だけで、command と deny は揃い、ask は空。`allow_too_broad` の定義には当たらない |
| 17i・20c。allow が list でない（文字列・object・null・数値・真偽値） | `unrecognized`（作り手の判断、J23） | permissions 自体は object。入力から read/write の対象や command を規則の集合として求めない。型違いに付ける理由は葉 CP で一意に決まらず、未知の差と読んだ（J23） |
| 17i・20c。ask が list でない（空 object・null と空でない値の両方） | `unrecognized`（作り手の判断、J23） | 「ask が空でない」を規則 list に限る。型違いの JSON 自体の空・非空と、規則の空・非空の関係は葉 CP で一意に決まらず、規則の list に限る読みを採った（J23） |
| 17i・20c。deny が list でない（短い文字列・object 等） | `unrecognized`（作り手の判断、J23） | 「省略された群は空」は、値がある型違いには適用できない。欠落の3理由を足すかは葉 CP の文言で一意に決まらず、足さない読みを採った（J23）。`allow_too_broad` の定義には当たらない |
| 17j・20c。別 distro、`..`、S の外の文字を持つ distro | `unrecognized`（作り手の判断、J23） | 実在する比較先を、現 distro の正規な N から束縛できない。別表記を正規化して「既存の directory」と扱うかは葉 CP で一意に決まらず、扱わない読みを採った（J23） |
| 17j・20c。W の祖先・中間・root が S の外の文字を持つ既存 P | `allow_too_broad`（作り手の判断、J23） | I4 の値を作れない「依頼元の条件を満たさない既存の directory」。command 生成が N を拒んだ場合は正常 W の command を置き、P の比較先が不適格な段階で止まることを確かめる（J23） |
| 18a。有効な W で ask を追加し corpus・E・G の deny を1つずつ除く | `ask_present`・`corpus_deny_missing`・`execution_deny_missing`・`instruction_deny_missing` | 「複数に当たれば全部」。4理由の各定義に当たる。18b は書き込まないことを検査し、理由自体は 16a と 17g で検査する |
| 19a〜b。既存の permissions を置換、欠落・空 object・明示的に空の3群を含む | ∅ | I3 と setup apply 用 interface。global の他メンバを保って permissions を書く。事前の分類に従う 20c と処理段階が違う |
| 19c・26b。上の読めない・解釈できない global、26b は安全でない書込先も | 19c は `unreadable_or_invalid` か `ValueError`、26b は `ValueError` | 読めない入力には CP の `unreadable_or_invalid` が当たる。書込・記録の公開境界の例外は 2. と J13・J31。元を保つ |
| 21a〜b。置換成功・OS の置換呼出し失敗 | 成功は ∅、失敗は `OSError` または `ValueError`（作り手の判断、J13） | I3 の置換。書いた後の読み直しには進んでいない。葉 CP は失敗時の返し方をここでは特定しておらず、例外で返す読みを採った（J13） |
| 22a。置換成功後に上の不正 global または余分な command・permissions の欠落や空 object を観測 | `write_unverified` | 「書いた後の読み直しが W の管理形と違う」。事前読取の理由や分類の理由はこの段階の返却理由にしない。元に自動で戻さない |
| 24a〜b・24f・26a。baseline 一致、permissions の変更・欠落・空、順序と空白・厳密な false と欠落の両方向。26a は他メンバ変更後に再記録 | ∅（26a の再記録前は `other_members_changed`） | baseline は「global の JSON object から permissions を除き、useG1Credits が厳密な false のときは欠落と同じ」。管理形かどうかで比較しない |
| 24c・24f。permissions 以外の値・追加・削除、`true`・`0`・文字列・null への変更 | `other_members_changed` | 「global の permissions 以外が baseline と違う」。project/shared と baseline は有効 |
| 24d。project の追加、shared の内容変更、その後の shared の削除と project の追加 | `settings_project_layer_changed`、`settings_shared_layer_changed`、両方 | 各層の「有無か SHA-256 が baseline と違う」。global は変更なし |
| 25a〜c。baseline の不在・壊れた内容・安全条件違反 | `settings_baseline_missing` | 「baseline が無いか壊れている」。有効な基準が得られない。global、project、shared は変えていない（J16） |
| 01a〜d・02a〜c・03a〜c・04a〜b。linked、本体、通常 directory、内包 | 有効 linked は ∅。本体は `workspace_is_main_worktree`、root 以外は `workspace_not_linked_worktree`、内包は `workspace_contains_other_worktree`。該当するものをすべて返す | CP の3定義に一致。01c の実 git の本体は linked root を内包しているので2理由。03c の不正な .git と symlink は root でない理由だけ。02b は入力された理由に対応する案内を比較する |
| 05a〜b・15b〜c。前提外の workspace または distro | `ValueError`（05a〜b は作り手の判断、J3） | 05b の .git は linked root の形で、I4 の値を生成できない。3種類の配置の理由を任意に返して通る期待を取り除いた（J3）。15b〜c は管理形生成の入力の誤り |
| 06・07〜15a・23・26c と支援の自己検査 | 理由の集合を求めない | 副作用、定数、規則と管理形の生成、baseline の配置・記録、支援の判定を検査する。06a は複数の配置を使い木の不変を確認する |

### (2) 字種 S

| 試験・支援 | 確かめた入力と位置 |
|---|---|
| 05b・15b。 `worktree_layouts.linked_worktrees_outside_s` | 1文字だけ不正な linked worktree を祖先・中間・root の3位置で作る。各位置205文字（各試験615ケース）。他の前提違反は 05a・15b で個別に確認する |
| 17j・20c。 `permission_reason_cases.invalid_requester_cases` | 上と同じ615件を native の read/write・deny に反映。別 distro 2件と `..` 2件も確認。不正な distro は環境変数と N の同じ位置に反映して205件を確認し、単なる別 distro 拒否との区別をつけた |
| 15c。 `distro_environment` と `unsafe_distributions` | 変数の欠落と、不正な文字が distro 要素にある205件。05b は WSL の `Path` だけを取るため distro の値は持たない。現行の `agy_delegate/native_paths.py` の `native_workspace_path` は distro に `[A-Za-z0-9_.-]+` を使う。I4 の S より狭い部分まで広げる期待は置かない |
| 12c。 `outside_s_cases.outside_s_characters` と `command_rule_case` | 一覧・検索とも N の distro・祖先・中間・root、N の直後と1階層深い P の中間・末尾を確認する。検索語 T の不正な1文字と空も確認。検索の P の末尾の `*`・`?` は11cで許可し、12cではそれ以外の203文字を各末尾で拒む。固定の `wsl.localhost` は入力の要素を変える場所に含めず、13c がホスト名の変更を試す |
| 11b〜c・12a〜b・12d〜f・13b〜c、14c・15a | S に入る空白・日本語・CJK 拡張 A などの許可、配置の接頭辞、全体一致・区切り・wildcard の位置、別の W と distro の束縛を照合した。baseline の path・home はコマンド値に使わない |

共有集合は ASCII の記号・制御文字と、U+2018〜U+201E・NBSP・U+2013〜U+2015・BOM・U+3000〜U+303F・U+FF01〜U+FF5E・拡張 B の3文字を含む。既存の `SAFE_PATH` が各文字を拒むことを確認して使う。参照実装で実行できたので代表選択は行っていない。

### (3) RE2 と Python の差

`command_rule_case.py` の許可・拒否評価と 13a は、ともに `re2_fullmatch.py` の同じ字句検査・コンパイルを通る。 `re2_lexemes.py` の class・escape・繰り返しと、 `re2_fullmatch.py` のグループ・アンカー・回数の積を確認した。J7 の表が受理・拒否の根拠。28a は量指定の境界と誤り、28b は flag とグループ、28c は escape と class、28d は受理する規則の一致・不一致を確かめる。字句として意味を持たない class 内の `(?x)`、escape した `(?m)`、class 内の `$` も試した。

### (4) 成果物間の波及

- 2. の戻り値・例外・依存の約束、3. の TD 05・12〜13・15〜17・19〜22・24・28、4. の J3・J7・J11・J13・J23・J24・J27・J29 と表を、試験の呼出しと期待値に照合した。TD 01・03 は workspace の理由の完全一致も確認した。
- 6. の合成配置・distro・設定・一時 home を読み直し、7. の各 TC・通過する支援と専用 suite の件数、8. の参照実装と変異、9. の CI 件数、10. の物理行数を更新した。
- TestDesign の `ut_tc` は既存の16件と照合した。28a〜28d は支援の自己検査。既存の各 `red_evidence` の TC・実行コマンド・ログ名・終了コード・理由を対応づけ、TC とログの SHA-256 を実ファイルと照合した。 `verification` は 7.・8. と、4. の J3・J11・J13・J23 の作り手の判断に対応する。TestDesign に未決の owner 判断は残っていない。
- 葉 CP と承認入力、ルート CP・VD・ADR は読み取りの範囲。WU-607-flow の run/inspect の統合、WU-607-docs の一覧、PR の実 CI は既存の担当範囲を 1.・9. で確認した。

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

round 35 の是正後、16 TC すべてのログを `python3 -B -m unittest tests.agy_delegate.<TC の stem> -v`（repo root、Python 3.12.3）で採り直した。
各終了コードは1。失敗の理由はすべて `implementation_missing: agy_delegate.<対象の module>` の AssertionError。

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

TC 16件で81試験のうち FAIL 80件、通る1件（09b）。ERROR・収集失敗・skip は0件。
`python3 -B -m unittest discover -s tests/agy_delegate` は終了コード1。95試験のうち FAIL 80件・ERROR 0件・収集失敗0件・skip 0件。
通る15件は 09b と、`test_support_hook_closure.py` の7件、`test_support_isolation.py` の3件、`test_support_re2.py` の4件。
各試験は最初に（commands は setUp で）対象を取るので、未実装は subTest ごとでなく試験ごとに1件の FAIL になる。
`require_attr` は `ModuleNotFoundError` の名前が対象と一致するときだけ変換する（対象が在って import の中で別の例外が出れば、そのまま ERROR になる）。
既存の agy_delegate の試験は `python3 -B -m unittest discover tests -p 'test_agy_delegate_*'` で251件 OK。CI の検査は `python3 -B -m unittest tests.conflict_repair.test_verification_check` で8件 OK。いずれも終了コード0。
`python3 -B -m unittest discover tests` は編集前後とも3694試験、FAIL 0件・ERROR 5件・終了コード1（編集前881.304秒、編集後934.850秒）。5件とも `test_codex_agent_command_gate` で、作業ツリー内の `.codex/hooks` に一時ファイルを作れず `OSError: [Errno 30] Read-only file system` が出た。同じ5試験を作業ツリー外のコピーで実行するとすべて通った。全体 discover の対象と、このディレクトリの専用 discover の対象は J2 のとおり。

`python3 -m maintainability_lint check` は違反0件・既存の受け入れ済み負債44件（終了コード0）。
`python3 -m issue_envelope --repo . check` は着手時に clean。更新後は終了コード1で、未コミットの UT-TD・変更した TC・Red ログと HEAD の差、および J3・J11・J13・J23 の未決判断を報告した。
作業ファイルから再計算した TC とログの SHA-256 は16組すべて TestDesign と一致した。

未決判断6点の解消（Claude の代行）では試験・支援 module・Red ログを変えていない。着手時の `discover -s tests/agy_delegate` は95試験・FAIL 80件・ERROR 0件（終了コード1）で上と同じ。
解消後の `issue_envelope` check は、status ready に戻した TestDesign と UT-TD を commit した状態で実行して確かめる。check は UT-TD に HEAD の bytes との一致を求めるので、
その結果は同じ commit のこの節には書けず、test-writer の完了報告に記録する。

## 8. 参照実装による検証と変異

round 35 は作業ツリー外の一時コピーで、依頼元、実行面と指示文、コマンド、管理形、分類、切替、baseline の最小の参照実装を動かした。
参照実装の `python3 -B -m unittest discover -s tests/agy_delegate` は95試験がすべて通った（終了コード0）。
M62 以降は1件ずつ参照実装または支援に適用し、指定した試験だけを実行した。表の括弧は FAIL したサブケース数（通常の FAIL も1件と数える）。
M01〜M61 と F-607-70 は過去の実測記録。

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
| M62 | 部分 path を1つ足すと `allow_too_broad` と `command_not_read_only` を同時に返す（F-607-85） | 17b(2)・20e(2)。どちらも失敗 |
| M63 | 空の permissions object に `unreadable_or_invalid` だけを返す（F-607-86） | 16d(1)・20c(1) |
| M64 | deny が `"x"` のとき `allow_too_broad` だけを返す（F-607-86） | 17i(1)・20c(1) |
| M65 | W の S を root 名だけで検査する（F-607-87） | 05b(410)・15b(408)・17j(410)・20c(410) |
| M66 | 一覧と検索の P の中間の要素を `[^/]+` にする（F-607-87） | 12c(820) |
| M67 | 検索語の文字 class の繰り返しを `{,255}` にする（F-607-88） | 13a(1) |
| M68 | 同じ繰り返しを `{1,4096}` にする（F-607-88） | 13a(1) |
| M69 | 別の操作も `allow_too_broad` にする | 17h(6)・20e(6) |
| M70 | list でない allow を `unreadable_or_invalid` にする | 17i(9)・20c(9) |
| M71 | list でない ask を `ask_present` にする | 17i(9)・20c(9) |
| M72 | 現 distro の文字制限を外す | 15c(205)・17j(205)・20c(205) |
| M73 | deny の省略を完全な deny とみなす | 17d(1) |
| M74 | 別 distro、不正な distro と `..` を `command_not_read_only` にする | 17j(209)・20c(209) |
| M75 | 書込の事前読取で permissions の欠落・空 object を拒む | 19b(2) |
| M76 | baseline の照合で permissions の欠落・空 object を記録時の値と区別する | 24b(2) |
| M77 | 読み直しの理由を分類の理由で返す | 22a(26) |
| M78 | OS の置換失敗を読み直しの `write_unverified` にする | 21b(1) |
| M79 | N の中間要素を `[^/]+` にする | 12c(410) |
| M80 | 検索の P の末尾の字種 S を外す | 12c(406) |
| M81 | 共通の比較先を持たない複数対象に `command_not_read_only` を足す | 17b(2) |
| M82 | 支援が下限の無い量指定を Python に委ねる | 28a(2) |
| M83 | 支援の入れ子の量指定の積の検査を外す | 28a(3) |
| M84 | 支援が `(?P<name>...)` を Python に委ねる | 28b(2) |
| M85 | 支援が `\d`・`\x41` を許す | 28c(3) |
| M86 | 支援が `$` を Python の意味で評価する | 28d(1) |
| M87 | 共有の読取で配列の global または不正な UTF-8 を空 object にする | 19c(2)・24e(2)・26b(8)。26b のうち6件は先行サブケースでの変更が残ったことも検出 |
| M88 | 検索語の字種 S を外し単一引用符だけを除く | 12c(204) |
| M89 | 支援が class 内の `&&` を通常の文字として許す | 28c(1) |
| M90 | 一覧の P の末尾の字種 S を外す | 12c(410) |
| M91 | 配列の global または不正な UTF-8 を管理形と分類する | 17g(2)・20c(2)・22a(4) |
| M92 | 本体内の登録済み worktree の検査を省く | 01c(1) |
| M93 | `.git` が symlink の通常 directory に本体の理由も返す | 03c(1) |
| M94 | workspace の前提違反に本体の理由を返す | 05a(4)・05b(615) |

M65 の 15b は現行の native 変換もバックスラッシュを拒むため408件。11〜13 と 28a〜28d で、許可する入力が通ることも確かめた。

F-607-70 の recheck: `pwd.getpwuid` を差し替えて一時の passwd home（outer）を持つ環境を作り、`getpwuid` を import 時に束縛した参照実装を先に import してから
baseline の3 file（15試験）を走らせた。書き先の確認があると14試験が書かずに失敗し（13件は「pwd.getpwuid を import 時に束縛している」、1件は 23a の置き場の不一致。
通る1件は読むだけの 25a）、outer には何も書かれなかった。確認を外して同じことをすると outer に `.local/state/agy-delegate/managed/v1/baseline.json` が書かれた
（確認が守る相手が実在する）。実 home の `~/.local/state/agy-delegate/managed` は作られていない。

## 9. 後続への引き継ぎ

- WU-607-managed の 2b: 2. の表の名前で7つの module を作る。新しい module は100物理行以内、`@dataclass` と処理の class を同じ file に置かない（I9）。
  分類の結果の型（`reasons`・`write_root`・`settings_sha256` を持つ）は dataclass にするなら別 file に置く。2. の依存の約束（home の引き方・起動 API と置換の呼出しの形）に従う。
  J3・J11・J13・J23 の6点は作り手の判断として 4. に記録し、TestDesign の未決判断は解消済み（FBK-20261208-ロック待ちの細部は実装で決める の当てはめ）。
  2b はその読みどおり、試験が固定した理由と例外のとおりに実装する。
- WU-607-flow の 2a: `workspace_reasons`・`workspace_guidance`・`classify_global_permissions`・`switch_managed_permissions`・`baseline_reasons` を runner に組み込む試験を書く。
  本体の作業ツリーへの `run`/`inspect`（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）はそこで書く。
  支援 module（`worktree_layouts.py`・`settings_fixtures.py`・`private_home.py`・`managed_support.py`・`*_case.py`）は再利用できる。
- WU-607-setup の 2a: setup apply は `write_managed_permissions` と `record_baseline` を使う前提で書ける。baseline を書く試験は `BaselineCase.guarded_record_baseline` か
  `PrivateHomeCase.assert_private_destination` で書き先を確かめてから書く。
- WU-607-docs の 2a: README の一覧 E・G・許可コマンドを `EXECUTION_SURFACE_PATHS`・`AGENT_INSTRUCTION_PATHS`・`READ_ONLY_COMMAND_NAMES` と照合する。
- CI（F-607-65。葉 CP の selected_solution の WU-607-managed と operational_verification）: `.github/workflows/tests.yml` の unittest job と
  `.github/workflows/conflict-repair-verify.yml` の verify-unittest job の同じ位置（Jev の suite の step の後）に、`Run agy_delegate test suite (Issue #607)`
  （run は `python3 -m unittest discover -s tests/agy_delegate`。`if`・`continue-on-error`・`-v` は付けない）を足した。
  2a での確かめ: `python3 -m unittest tests.conflict_repair.test_verification_check` が8件 OK、`discover -s tests/agy_delegate` の実行件数は95（2a の未実装による FAIL は80件）。
  CI での観測（足した step が PR の head OID の unittest check で実行され、log の Ran の件数が同じ OID で手元に実行した件数と一致し、step が成功したこと）は、
  PR を開く 2b の独立レビューが1回行う。2b までは、この step が Red の試験の失敗を PR に出す（欠陥としない。葉 CP の operational_verification）。

## 10. 保守性（100物理行）

`tests/agy_delegate/` の file の物理行数（F-607-72。共通 guidance のコード構築原則）。100行を超える file は無い。

| file | 行 | file | 行 | file | 行 |
|---|---|---|---|---|---|
| hook_launch_forms.py | 100 | test_managed_permissions.py | 100 | shell_words.py | 99 |
| test_managed_baseline_record.py | 97 | test_managed_classification.py | 93 | test_managed_switch.py | 90 |
| test_support_hook_closure.py | 88 | test_managed_commands_rejected.py | 85 | test_managed_baseline.py | 83 |
| test_managed_baseline_unsafe.py | 82 | test_managed_switch_replacement.py | 81 | managed_support.py | 80 |
| python_launches.py | 79 | switch_case.py | 78 | module_closure.py | 76 |
| re2_fullmatch.py | 76 | worktree_layouts.py | 76 | permission_reason_cases.py | 75 |
| test_managed_classification_unrecognized.py | 75 | python_reach.py | 72 | closure_repo_builder.py | 71 |
| test_managed_commands.py | 70 | test_managed_classification_reasons.py | 67 | test_managed_workspace.py | 67 |
| test_support_re2.py | 66 | private_home.py | 63 | settings_fixtures.py | 62 |
| test_managed_surfaces.py | 62 | test_managed_workspace_not_root.py | 62 | test_support_isolation.py | 61 |
| baseline_case.py | 59 | re2_lexemes.py | 59 | test_managed_switch_write.py | 59 |
| global_settings_cases.py | 58 | shell_prefixes.py | 57 | classification_case.py | 55 |
| shell_paths.py | 54 | command_rule_case.py | 52 | hook_import_closure.py | 52 |
| test_managed_workspace_preconditions.py | 48 | workspace_case.py | 43 | shell_command_state.py | 42 |
| hook_entry_points.py | 40 | shell_heredocs.py | 34 | shell_brackets.py | 33 |
| outside_s_cases.py | 20 | shell_form_error.py | 5 |  |  |
