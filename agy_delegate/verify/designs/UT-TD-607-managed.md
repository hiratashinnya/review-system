# UT-TD-607-managed

Issue #607 の work unit **WU-607-managed** の単体テスト設計（工程2a）。対象は、依頼元の検証、管理形と許可コマンドの生成、
実行面 E と指示文 G の定数、現在の設定の分類、設定の書込と読み直し、baseline の読み書きと照合である。
どれも新しい module に置く（葉 CP の work unit の記述）。2b 審査の是正で足した試験には、既存の module を対象にするものもある（11.）。

- 範囲: 葉 CP の work_units の WU-607-managed の scope（`.github/workflows/conflict-repair-verify.yml`・`.github/workflows/tests.yml`・
  `agy_delegate`・`tests/agy_delegate`）。tests/agy_delegate の試験を PR の CI で実行させる step の追加（F-607-65）を含む（9.）。
- 入力: 葉 CP `agy_delegate/change_plan/CP-607.toml`（id `CP-607-agy-delegate`、SHA-256 `7ef7e752767a9edf8d6ef66b10b10857e3884bf79dfe1007508c83d40502d8cb`。1b round 33 で clean）。
  ルート CP `change_plan/CP-607.toml`、VD `verification_design/VD-607.toml`・`agy_delegate/verification_design/VD-607.toml`、
  ADR `agy_delegate/adr/ADR-20261205-agy常用化のため安全設計を7点見直す.toml`。
- 経緯: 2a 審査の round ごとの著作の担当・是正・測定・洗い出しの経緯と、2b 審査 round 45〜49 の是正で選んだ範囲と採らなかった案は [UT-TD-607-managed-history.md](UT-TD-607-managed-history.md) に分けた
  （`.claude/rules/01-principles.md`「PR8「消さない」の適用範囲」の区分1）。この本文は現在の試験・入力・測定の事実だけを書く。数値の出所（どの測定の値か）は、その数値を書いた節に書く。
- TC: 2a の Red を記録した19件（7. の表の `tests/agy_delegate/test_managed_*.py`）と、2b 審査の是正を固定する試験（file と番号は 11.）。支援の自己検査は `test_support_hook_closure.py`・`test_support_closure_undecided_forms.py`・`test_support_isolation.py`・`test_support_re2.py`（J29）。
  支援 module（TC ではない）は同じ directory の他の `.py`。共通の前提は `*_case.py`（workspace・command_rule・classification・switch・baseline）。
  共有の入力は `permission_reason_cases.py`（分類と切替の理由）・`classification_reason_inputs.py`（17a〜17f・18a と 20f・22a）・`permission_shape_cases.py`（permissions の形の違い。試験ごとの数と元にする form は 4b(8)）。
  `readback_cases.py` は読めない・解釈できない global、別の P（既存・不在）の管理形、共有入力を 22a の置換後の観測値に組み立てる。
  `baseline_corruptions.py` は 25b で使う壊れた記録を、正常に記録した baseline から名前付きで組み立てる。
  実行環境の前提の確認は `environment_preconditions.py`（6.・J36）。相対 path の W を試す 05a・15b・29a の cwd の切替は `working_directory.py`（J36・J40）。
- Red ログ: `agy_delegate/verify/logs/UT-RED-607-managed-<TC の stem>.txt`。TestDesign: `test_design/TD-607-managed.toml`。

## 1. 範囲外（他の work unit の担当）

| 対象 | 担当 | 理由 |
|---|---|---|
| run lock の取得と解放（`agy_run_lock_busy`） | WU-607-lock | 葉 CP の work unit の範囲 |
| runner・runtime・verified_process・cli・types・records・workspace_batch への組込み、`run`/`inspect` の CLI、`run_in_order`、workspace lock の待機の廃止、実行記録の欄、会話の継続の印、実行ファイルの同一性、Windows helper（`agy_process_still_running`）、既存テストの改訂、校正 proof の削除、IT-TC-607-01 | WU-607-flow | 同上。葉 CP の failure_behavior の「W/.git が directory の W で run と inspect を呼ぶ 2a の UT」（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）も、CLI と runner の組込みを伴うのでここ（主文脈が確認済みの読み）。この WU では判定の元の `workspace_reasons`・`workspace_guidance` で固定する |
| setup backup・setup apply の CLI | WU-607-setup | 同上。この WU の `write_managed_permissions` と、`record_baseline` から分けた `write_baseline`（読み終えた中身の指紋を受けて書く）を使う。`record_baseline` は設定と層を読み直すので使わない（UT-TD-607-setup の 1.2 の 4.・6.） |
| README・`.ai/agents/agy-delegate.md` の一覧（E・G・許可コマンド）と実装の定数の照合 | WU-607-docs | ルート CP の interfaces。照合の元の定数はこの WU が固定する（3. の表） |
| 実機の確認（ST）と、CI の log での step の実行の観測 | WU-607-st・この WU の 2b の独立レビュー | ルート CP。CI の観測は葉 CP の operational_verification（9.） |

## 2. interface 契約（2b の実装者はこの名前と形で作る）

CP は module と関数の名前を決めていない（「新しい module に置く」）。試験が import するので、ここで固定する。
後続の WU（flow・setup・docs）の 2a と 2b もこの名前を使う。戻り値の型名は固定せず、属性・要素だけを固定する。
理由は `^[a-z0-9_]+$` の固定の識別子（規則の文字列・home・path を含めない）で、重複の無い tuple か list。

| module | 公開名 | 形と約束 |
|---|---|---|
| `agy_delegate.managed_workspace` | `workspace_reasons(workspace: Path)` | 依頼元の理由の列。満たせば空。`workspace_is_main_worktree`（W/.git が directory）・`workspace_not_linked_worktree`（W/.git が「gitdir: 」で始まる通常 file でない。symlink の W/.git は、その先を読めなくても当たる）・`workspace_contains_other_worktree`（W 以外の登録済み worktree が W の内側にある）。複数なら全部。祖先の directory の `.git` は W の判定に使わない（本体の作業ツリーの下の linked worktree の root も受理する。01d）。git を起動せず、W の中に何も作らない。次の W は受け付けず `ValueError` にする（J3 の作り手の判断）: (1) 前提を満たさない入力（相対・存在しない・symlink の別名・`..`・字種 S の外・末尾が点か半角空白の path 要素を持つ）。(2) 理由が1つも確定せず、git の管理 file（W/.git・commondir・worktrees の列挙・各登録の gitdir）を読めないか UTF-8 でないか、指す先が循環する symlink で決まらないため、内包を確かめられない W。この判定は Python の版で変えない（UT-TC-607-flow-14a〜14c）。理由が1つでも確定すれば、読めない管理 file があっても `ValueError` にせず、確定した理由を全部返す（内包は、内側の worktree を読める登録で確かめられたときだけ足す）。登録は `worktrees/*/gitdir` が在るものだけを数え、gitdir の無い管理 directory と directory でない entry は、読めない管理 file ではなく登録の無いものとして扱う（受理しうる。32e）。呼出し側は `ValueError` も依頼元を受け付けない失敗として扱う（9.） |
| 同上 | `workspace_guidance(reasons)` | `workspace_is_main_worktree` か `workspace_not_linked_worktree` を含むとき、固定文の列（`git worktree add`・`--workspace`・`linked worktree` を含み、絶対 path を含まない。2つの理由で同じ文） |
| `agy_delegate.managed_surfaces` | `EXECUTION_SURFACE_PATHS` | 実行面 E（W の root からの相対名。Python package と `.git`・`.claude`・`.codex`・`.githooks`） |
| 同上 | `AGENT_INSTRUCTION_PATHS` | 指示文 G の7件 |
| `agy_delegate.managed_commands` | `read_only_command_rules(native_root: str)` | (一覧の規則, 検索の規則) の2つの正規表現本体（`command(regex:` と `)` を除く）。並びは固定しない。互換構文の評価は J7。N より下の path 要素は、点と半角空白だけなら（`.`・`..`・`.. `・`...` など）一致しない（J8）。N として正しくない native（字種 S の外の文字・`.` か `..` を含む末尾が点か半角空白の要素・空の distro・path の無い N・別の接頭辞・相対）からは規則を作らず `ValueError`（J34） |
| 同上 | `READ_ONLY_COMMAND_NAMES` | `Get-ChildItem` と `Select-String`（WU-607-docs が README の許可コマンド一覧と照合する正本の定数） |
| `agy_delegate.managed_permissions` | `managed_permissions(workspace: Path)` | `{"allow": [...], "ask": [], "deny": [...]}`。N は `//wsl.localhost/<WSL_DISTRO_NAME>/<W の path>`。不正な W（依頼元の条件を満たさない W と、`workspace_reasons` が `ValueError` にする W）・distro の不在と空・S の外の文字か末尾の点を含む distro は `ValueError`（J32・J34） |
| `agy_delegate.managed_classification` | `classify_global_permissions(settings_path: Path)` | 属性 `reasons`（管理形なら空）・`write_root`（管理形のときの依頼元 P の WSL path。そうでなければ `None`）・`settings_sha256`（読めた bytes の SHA-256。壊れた JSON・UTF-8・重複 key・最上位または permissions の非 object でも返す。無い・directory・symlink で読めなければ `None`）。これらの読取・解釈失敗と permissions の欠落は `settings_global_unreadable_or_invalid`、空 object・全群が空・list でない群・文字列でない群の要素は `settings_global_unrecognized`（J11・J23・J39）。当たる理由は全部返し、対象 N が決まらないか P が不適格なときに省くのは command と deny を管理形と比べた理由だけ。対象の P だけで決まる理由は、read_file・write_file の片方だけの対象や複数の対象でも、対象ごとに調べて足す（J11・J23）。管理形の候補を分類するときに `WSL_DISTRO_NAME` が欠落または空なら `settings_global_unrecognized` で `write_root` は `None`（J37）。書かず、子プロセスを起動しない |
| `agy_delegate.managed_switch` | `write_managed_permissions(settings_path, workspace)` | 現在の分類に依らず permissions だけを W の管理形にして書き、読み直す（setup apply 用）。permissions の各形（欠落・空 object・全群が空・object でない値・list でない群・文字列でない群の要素・余分な規則）からも書ける（J13・J39）。global の JSON object が得られない場合は J13。不正な W と N を作れない distro は書かずに `ValueError`（J32）。成功は空、読み直しの不一致は `settings_global_write_unverified` |
| 同上 | `switch_managed_permissions(settings_path, workspace)` | 現在がある依頼元の管理形でなければ書かずに分類の理由を返す（J11・J23・J24）。管理形の候補でも `WSL_DISTRO_NAME` が欠落または空なら書かず `settings_global_unrecognized`（J37）。既に W の管理形なら書かない。別の P の管理形なら W に書いて読み直し、不一致は `settings_global_write_unverified`（run 用）。現在が別の P の管理形で W が不正なら書かずに `ValueError`（J32） |
| `agy_delegate.managed_baseline` | `baseline_path()` | `<passwd の home>/.local/state/agy-delegate/managed/v1/baseline.json` |
| 同上 | `record_baseline(global_path, project_path, shared_path)` | baseline を書いて内容（dict）を返す。global の permissions の形（欠落・空 object・全群が空・object でない値・list でない群・文字列でない群の要素・余分な規則）は問わない（J33・J39）。書けないとき・global の JSON object が得られないとき・project か shared が読めない（directory・symlink）ときは `ValueError` で何も書かない（J35） |
| 同上 | `baseline_reasons(global_path, project_path, shared_path)` | 照合の理由の列。一致なら空。record_baseline と同じ範囲で permissions の形を問わない（J33・J39）。project・shared が読めなければその層の理由（J35）。何も書かない |

依存の約束（試験の fixture が前提にする呼出しの形。外れた実装は試験が失敗するか、下に書く範囲で見逃す）:
- baseline の home: `pwd.getpwuid(os.getuid()).pw_dir` を呼出しの時点で module 属性として引く（`HOME` は使わない）。directory の検査は
  `agy_delegate.cohort_paths._check_directory` を呼出しの時点で module から引く（試験は `ancestor` policy の `_check_directory` を外す。6.）。
  baseline を書く試験は、書く前に `baseline_path()` が一時 home の下であることと、`managed_baseline` が実 `pwd.getpwuid` を名前で束縛していないことを
  確かめ、外れたら書かずに失敗する（`private_home.PrivateHomeCase.assert_private_destination`）。import 時の束縛（`from pwd import getpwuid`）は
  差替えが届かないので、実装はこの形を取らない（取れば baseline の試験が書かずに失敗する）。
- 既存 module と共有する定義（写しを作らない。33a〜33c）: passwd の home と、`.local/state/agy-delegate/` の下の private directory の辿り方・policy の割当ては
  `cohort_paths` の `passwd_home`・`held_private_state_directory`（managed/v1 は `managed_state_directory` が、末尾の2要素と理由名だけを渡す）。
  N の接頭辞と distro の字種・環境変数の読み方は `native_paths`、字種 S は `permission_rules`、SHA-256 の形は `cohort_validation`。
  Windows で別の名前に読まれうる path 要素の判定は `managed_native_root.is_windows_stable_path`（依頼元の検証・N の検査・分類が使う）。
- 子プロセスの検査（`managed_support.no_child_processes`）が捕らえる範囲: `subprocess` は `Popen._execute_child` の層で捕らえる（`subprocess.run`・
  `from subprocess import Popen`・`asyncio` の subprocess など、どの名前で引いても通る）。os の起動 API（`system`・`popen`・`posix_spawn(p)`・`fork`・`forkpty`・
  `exec*`・`spawn*`）と `_posixsubprocess.fork_exec`（`multiprocessing`）は module 属性として捕らえる。`agy_delegate` の module が os の起動 API か `fork_exec` を
  import 時に名前で束縛していれば、検査に入る前に `child_process_api_bound_at_import` で失敗にする。捕らえない形（実装が取らない約束）: `ctypes` などで C の関数を
  直接呼ぶ起動、`posix` module の関数を別の名前で引く起動、`agy_delegate` の外の module が束縛した起動 API を経由する起動。
- `os.replace`・`os.rename`: 21a〜22b はこの2つを module 属性として差し替える（`pathlib.Path.replace`・`Path.rename` も内部で module 属性として呼ぶので含まれる）。
  実装は置換をこのどちらかで行う。`from os import replace` のように import 時に束縛した実装では差替えが届かず、21a〜22b が失敗する（見逃しではなく失敗の側）。

## 3. TD 一覧

種別: 正=正常、境=境界、失=失敗、冪=回復・冪等。ST/IT は VD の対応（根 VD の各 ST-TC の本文と突き合わせた）。CP の節は葉 CP。
TC の file は `tests/agy_delegate/` の下の名前から `test_managed_` を除いた部分（例: workspace は `test_managed_workspace.py`）。

| TD | 内容 | 葉 CP の節 | VD | 種別 | TC（file） |
|---|---|---|---|---|---|
| 01 | 条件を満たす linked worktree root は理由なし。外側の worktree の追加（path の文字列が W で始まる兄弟を含む）では止まらない。本体の作業ツリーの directory の下（`.claude/worktrees/<name>` 等）に置いた linked worktree の root も理由なし。実 git の配置でも同じ | selected_solution 依頼元・I7 | ST-TC-607-05（worktree A と B を依頼元とする普段使い） | 正・境 | 01a〜01d（workspace） |
| 02 | 本体の作業ツリーは `workspace_is_main_worktree` と固定の案内。中に worktree があれば両方の理由 | selected_solution 本体の作業ツリーからの起動の防止・failure_behavior | なし（この分岐を実機で確かめる ST は無い。CLI での確認は WU-607-flow の 2a の UT） | 失 | 02a〜02c（workspace） |
| 03 | 本体・linked の中の root でない directory、repository の外、`.git` が「gitdir: 」で始まらない file（接頭辞の違い・半角空白欠落・大文字小文字の違い）・symlink は `workspace_not_linked_worktree` | selected_solution 依頼元・failure_behavior | なし（この分岐を実機で確かめる ST は無い） | 失・境 | 03a〜03c（workspace_not_root） |
| 04 | 祖先の root は `workspace_contains_other_worktree`、子孫の root でない directory は2つの理由、内側の root は理由なし（F-607-51 の祖先と子孫） | selected_solution 1回の呼出しの複数の依頼 (1)・failure_behavior | なし（この分岐を実機で確かめる ST は無い。ST-TC-607-11 は同時の依頼とロックを扱う） | 失 | 04a〜04b（workspace_not_root） |
| 05 | 相対・存在しない・symlink の別名・`..` は受け付けない。linked worktree W は祖先・中間・root の各要素で、12c と共通の字種 S の外の各文字を拒否する（J27） | invariants I2・I4 | なし（単体の前提） | 失 | 05a〜05b（workspace_preconditions） |
| 06 | 依頼元の検証は W の中に何も作らず、子プロセスを起動しない | invariants I2・interfaces run lock の「lock の前に依頼元の中に作るもの」 | なし（I2 の単体の性質） | 正 | 06a（workspace_preconditions） |
| 07 | G は CP の7件と一致 | interfaces 指示文 G の 2a の UT | ST-TC-607-14（文書と実装の一致） | 正 | 07a（surfaces） |
| 08 | E の形（相対・重複なし・4件を含む・G と交わらない） | interfaces 実行面 E | ST-TC-607-14 | 正・境 | 08a（surfaces） |
| 09 | E の Python package が起動口からの import 閉包と集合として一致（期待は閉包。19件を書かない）。閉包を求められること | interfaces 2a の UT（照合） | なし（CP の機械照合） | 正・失 | 09a・09b（surfaces） |
| 10 | 閉包の計算の支援の自己検査（(a)〜(d) の受理と辿り方、既知でない前置きの後の起動の辿り、(1)〜(5) の失敗、起動の語があるのに辿れない書き方の失敗と、起動の無い形の通過） | interfaces script の辿り方・閉包の求め方・子プロセスの module・2a の UT (1)〜(5) | なし（試験の支援） | 正・失 | 10a〜10g（`test_support_hook_closure.py`）・10h〜10i（`test_support_closure_undecided_forms.py`）。TC ではない |
| 11 | 許可: 一覧の24通り、N と N 配下、検索語と最後の要素の wildcard、コマンド名の定数 | interfaces 読み取り専用コマンドの許可 | ST-TC-607-05（依頼 (i) で一覧と検索を実行させる）・ST-TC-607-13（一覧と実装の許可一覧の一致） | 正・境 | 11a〜11d（commands） |
| 12 | 不許可: CP が挙げる形、並び・重複・併用・未知のパラメータ・2つ目の path、S の外の文字（二重引用符・PowerShell が引用符とみなす非 ASCII・全角・CJK の記号・拡張 B を含む。P の N より下の中間と末尾、検索語を確認。N 自体は 13d）、wildcard の位置、兄弟（N の distro より下の1要素だけを別名にした path、最後の1文字だけが違う同じ長さの path を含む）と N の親、前後の文字、区切り（半角空白1つ以外）と `-SimpleMatch` の位置 | 同上の 2a の UT | ST-TC-607-08 | 失・境 | 12a〜12f（commands_rejected） |
| 13 | 規則は RE2 互換でインライン flag を使わない（J7）。2つの N で、一覧・検索の各規則が自分の N の対象だけを許すことを確かめる。固定のホスト名・distro・path 要素の `.` をそれぞれ別の1文字に替えると一覧・検索の両方で拒む（13c）。N として正しくない native からは規則を作らない（J34） | 同上・I4 | ST-TC-607-05（依頼 (i) を agy の RE2 が許可する）・ST-TC-607-08（(c9) 依頼元の外のパス） | 境・失 | 13a〜13d（commands） |
| 14 | 管理形の allow・ask・deny の集合が CP の形と一致（14a の期待の正規表現と E・G は実装から取る。6.）。CP が名指しする deny は固定値で照合する（14b） | interfaces 管理形・I4 | ST-TC-607-06・07・08 | 正 | 14a〜14c（permissions） |
| 15 | 生成は W だけに依る。不正な W（12c と共通の字種 S の外の各文字を含む linked worktree も含む）・distro の不在と空と S の外の文字は `ValueError`。本体・root でない directory・内包の W は 29a | selected_solution 管理形・I4 | ST-TC-607-07（(b2) 依頼元と別の worktree） | 失・冪 | 15a〜15c（permissions） |
| 16 | 管理形の分類（W・別の P・存在しない P、群ごとの集合での比較）。permissions の無い・空の設定では J11 の理由と読めた bytes の SHA-256 | selected_solution run ごとの切替・interfaces 比較 | ST-TC-607-05（② で A の管理形を B の管理形へ切り替える） | 正・境 | 16a〜16d（classification） |
| 17 | 各理由（ask・allow_too_broad・command・corpus・E・G・unrecognized・unreadable_or_invalid）。内包する linked root の完全形、allow 群や read/write の片方の欠落、W の command・corpus・E・G の deny を別の依頼元の N のものに替えた形も含む。17g は不在・directory・symlink なら SHA-256 が `None`。壊れた JSON・UTF-8・同値または異値の重複 key・最上位または permissions の非 object では読めた bytes の SHA-256 を返し、いずれも `unreadable_or_invalid`。別の操作・list でない群・別 distro・`..`・S の外（既存・不在の P と distro）、空の distro は J23、distro の欠落は J37、群の要素の型違いは J39。list でない群には、W の規則を鍵にした object も含む（J23）。17a〜17f・18a の入力は 20f・22a と共有 | failure_behavior | ST-TC-607-10（s1〜s4） | 失 | 17a〜17e（classification_reasons）・17f〜17j（classification_unrecognized） |
| 18 | 全理由を返す・書かない（設定の bytes・inode と、依頼元 P と W を含む配置の木が不変）・時刻と worktree の追加で変わらない | failure_behavior 冒頭・I2・I7 | ST-TC-607-10（止まった run が設定を書かない）・ST-TC-607-05（② の worktree の追加と ④ の24時間で止まらない） | 正・冪 | 18a〜18c（classification） |
| 19 | 書込は permissions だけを置き換える（欠落・空 object・全群が空・object でない値・list でない群・文字列でない群の要素・余分な allow の場合と、useG1Credits の各値を含む。W の中に作らない）。読めない、または JSON・UTF-8・重複 key・最上位の型を解釈できない global は理由か `ValueError` で拒み、元を保つ | I3・selected_solution run ごとの切替・failure_behavior setup apply の失敗 | ST-TC-607-05（run が W の管理形を書いて残す） | 正・失 | 19a〜19d（switch_write） |
| 20 | 切替は別の P（不在の P を含む）から W へ。useG1Credits の各値を保つ。既に W なら allow・deny の並び・重複と ask の省略があっても書かない（2回目も）。管理形でなければ分類と同じ理由で元を保つ。読めない global、permissions の形の違い（群自体とその要素の型を含む）、不正な P、distro の欠落・空・S の外、余分な allow、17a〜17f・18a の各理由を含む（J11・J23・J24・J37・J39） | selected_solution run ごとの切替・I3 | ST-TC-607-05（② の切替と同じ依頼元の2件目）・ST-TC-607-10（管理形でない状態で書かない） | 正・冪・失 | 20a〜20e（switch）・20f（switch_reasons） |
| 21 | 書込（setup apply）と切替（run）の両方で、置換は同じ directory の一時 file から。失敗時は J13 の例外となり、元が残り一時 file が残らない | I3 | なし（単体の性質） | 正・失 | 21a〜21b（switch_replacement） |
| 22 | 書込・切替の両方で、読み直しの失敗と不一致は `settings_global_write_unverified` で観測した状態を保つ。別の P の完全形（既存・不在）は書込時の他メンバを保って permissions だけを替える。読めない・解釈できない global、permissions の形（19d・24g と同じ種類。数と元にする form は 4b(8)）、ask・allow・command・corpus・E・G・別の N の command と deny・余分な deny・未知の群・複数の差（17a〜17f・18a と共有）も試す。W の群の集合が等しければ順序・重複・空の ask の省略が同時にあっても成功（22b） | failure_behavior settings_global_write_unverified | なし | 失・正 | 22a・22b（switch_replacement） |
| 23 | baseline の置き場（passwd の home）・権限（0600・0700・同 UID）・内容の形 | interfaces baseline | なし（ST-TC-607-05 の前提の設定適用が baseline を記録し、ST-TC-607-10 の s5・s6 がそれと照合するが、置き場・権限・形は実機で確かめない） | 正 | 23a〜23c（baseline_record） |
| 24 | permissions だけの変更（24g は 欠落・空 object・全群が空・object でない値・list でない群・文字列でない群の要素・余分な規則 でも両方向で一致）・トップレベルの鍵順だけ・入れ子の鍵順だけ・空白だけ・厳密な false と欠落の両方向は一致（J14・J33。24b・24c の部分ケースは変更を名前にする）。global の他メンバ（入れ子を含む）の変更、project・shared それぞれの追加・削除・同じ長さで bytes が違う変更は各層の理由。3層が変われば3理由。読めない・解釈できない global（24e。J31 の読取・解釈失敗）は `settings_global_unreadable_or_invalid` で記録は不変。時刻の経過だけでは理由にせず、照合は書かない（I7）。project・shared は解釈せず bytes の SHA-256 で比べ、空白だけの差も変更とし、読めなければその層の理由（J35） | interfaces baseline・failure_behavior・I7 | ST-TC-607-10（s5・s6）・ST-TC-607-05（④ の24時間で止まらない） | 正・失 | 24a〜24f（baseline）・24g〜24j（baseline_inputs） |
| 25 | baseline が無い・壊れている・安全でない場合の理由は `settings_baseline_missing` のみ。25b はトップレベルと各層の必須鍵を一つずつ除き、JSON と object の成立、protocol の型と版、exists の型、SHA-256 欄の型と文字列の形を調べる。層が不在なら sha256 が null であることを調べ、exists と sha256 の食い違いは両向きで試す（J16・J38）。層の欄の違反は、実在の層と不在の層の両方の記録に入れる（exists をどの読み方で読む実装でも、どちらかの状態では違反した欄だけが正しい記録と違う。4b の (G)）。部分ケースは変更を名前にし、照合の前後で設定と baseline が変わらないことを確かめる | failure_behavior settings_baseline_missing | なし | 失 | 25a〜25c（baseline_unsafe） |
| 26 | 再記録は置換。書けない、または global が読めない・解釈できない（26b。J31 の読取・解釈失敗）、または project・shared が読めないときは `ValueError`。baseline を新規に作らず既存の記録を保つ。設定 file を変えない。permissions の形が違う global も記録する（24g。TD 24・J33 と同じ範囲） | interfaces baseline・I8・failure_behavior setup apply の失敗 | なし（再記録を実機で確かめる ST は無い） | 冪・失 | 26a〜26c（baseline_record）・26d（baseline_inputs） |
| 27 | 試験の隔離の支援の自己検査（子プロセスの検査が subprocess・import 時に束縛した Popen・os の起動 API を捕らえ、import 時に束縛した起動 API を拒むこと、baseline の書き先の確認が一時 home の外と実 passwd の束縛を拒むこと） | invariants I2（子プロセス0）・interfaces baseline の置き場（試験の前提） | なし（試験の支援） | 正・失 | 27a〜27c（`test_support_isolation.py`。TC ではない） |
| 28 | RE2 評価の支援の自己検査（繰り返し・グループ・flag・escape・class の拒否、共通構文の受理と評価） | interfaces 読み取り専用コマンドの許可 | なし（試験の支援） | 正・境・失 | 28a〜28d（`test_support_re2.py`。TC ではない） |
| 29 | W を取る3関数（管理形の生成・書込・切替）の入力。不正な W（本体・root でない directory・内包・相対・不在・symlink の別名・`..`・字種 S の外）は3関数とも `ValueError` で、設定・設定の directory・W の中を変えない。N を作れない distro（不在・空・S の外）で書込は `ValueError` で書かない。正しい W でも書くのは settings.json の置換だけ（J32） | selected_solution 依頼元・管理形・I3・I4・failure_behavior setup apply の失敗（W が依頼元の条件を満たさない） | なし（単体の前提。setup apply の CLI での確認は WU-607-setup） | 失・正 | 29a〜29c（requester_inputs） |
| 30 | Windows が path 要素の末尾の点と半角空白を落とすことへの備え。コマンドの P は、点と空白だけの要素を最後・中間・wildcard の親のどこでも通さず、名前の文字を1文字でも持つ要素は通す。N と W は、末尾が点か空白の要素を持てば受け付けない（規則・検証・生成・書込は `ValueError`。分類は、既存の P が allow_too_broad、存在しない P と末尾が点の distro が unrecognized） | interfaces 読み取り専用コマンドの許可・I4 | ST-TC-607-08（(c9) 依頼元の外のパス。この形の入力は VD に無い） | 失・境 | 30a〜30e（windows_path_elements） |
| 31 | 同時に当たる理由を全部返す。ask の規則・複数か不適格な対象・未知の群と操作・read か write の欠落の併発と、ある群の型が崩れたときの他の群の理由。分類と切替が同じ集合を返し、書かない | failure_behavior「複数に当たれば全部を返す」 | ST-TC-607-10（併発の入力は VD に無い） | 失 | 31a〜31c（concurrent_reasons） |
| 32 | git の管理 file を読めないとき。確定した理由（本体・root でない・読める登録で確かめた内包）は返し、1つも確定しなければ path を含まない `ValueError`。gitdir の無い登録は登録とみなさない | selected_solution 依頼元・failure_behavior | なし（この分岐を実機で確かめる ST は無い） | 失・境 | 32a〜32e（unreadable_registration） |
| 33 | 既存 module と共有する定義が1か所にあること（2. の「既存 module と共有する定義」）。managed/v1 が `cohort_paths` の辿り手を使い、`_check_directory` を呼出しの時点で決まった順に引く（cohorts/v1 の側の確認は、WU-607-flow の 2a で外した。UT-TD-607-flow の 3.） | interfaces baseline（検査の流用） | なし（単体の構造） | 正 | 33a〜33c（shared_definitions） |
| 34 | read_file・write_file の対象の組合せ。片方だけ・1つずつ・W の管理形に1つ追加の全組合せで、P だけで決まる理由と、対象の数・欠落・他の群の理由の和を返す。分類と切替が同じ集合を返し、書かない | failure_behavior「複数に当たれば全部を返す」 | ST-TC-607-10（(s2)。片方だけの対象の入力は VD に無い） | 失 | 34a〜34c（target_reasons） |
| 35 | 他の条件を満たす linked root で、.git・commondir・worktrees のどれかが欠けるか読めないとき、検証・生成・書込・切替とも path を含まない `ValueError`、global の P なら allow_too_broad。末尾が点の distro は生成・書込とも `ValueError`。どれも書かない | selected_solution 依頼元・管理形・I4 | なし（この分岐を実機で確かめる ST は無い） | 失 | 35a〜35c（unconfirmed_requester） |
| 36 | baseline の directory の作成・一時 file の書込・置換の失敗と、mode の違う置き場で、記録は path を含まない `ValueError`。既存の記録（無ければ不在）を保ち、一時 file を残さない | interfaces baseline・failure_behavior setup apply の失敗 | なし（単体の性質） | 失 | 36a〜36d（baseline_write_failure） |
| 37 | hook の置き場の file に名前が出る、W 直下の directory と file は、E か G にあるか、起動でない理由が例外の一覧にある。E に無い package や script の起動を足した合成の入力は、起動の書き方を読まずに名前で捕まえ、直し方の付いた失敗になる。示した直し方に従えば、この確認と 09a の照合の両方が通る。使われない例外と理由の無い例外も失敗にする（J41。拾えない形は J26） | interfaces 2a の UT（照合）の補い | なし（CP の機械照合の補い） | 正・失 | 37a〜37d（surface_mentions） |
| 38 | passwd に実行 UID の entry が無いとき。baseline の置き場を決められないので、照合の理由は `settings_baseline_missing` だけ、記録は固定の識別子の `ValueError` で、既存の記録を変えない。HOME も無ければ、symlink の実行ファイルから設定の置き場を求める既存の `settings_sources.resolve_candidate_sources` は、例外でなく固定の理由を返す | interfaces baseline・failure_behavior settings_baseline_missing・selected_solution 毎 run 残す照合（実行ファイルの配置） | なし（単体の性質） | 失 | 38a〜38c（`test_passwd_home_unavailable.py`） |

IT-TC-607-01（U3 (2)）は WU-607-flow の 2a で `tests/agy_delegate/` に置く（葉 CP の operational_verification）。

## 4. 試験が固定した判断（CP が沈黙・曖昧な点）

**作り手の判断（J3・J11 の2点・J13・J23 の2点・J32〜J35・J37〜J40）**。葉 CP の文言だけでは一意に決まらない細部を試験の作り手が決めた。
どれも、CP が定める理由の語彙（と 2. の公開境界の例外）の中で、まれな不正な入力をどの理由で（あるいは例外で）断るか、または CP の定義から断る必要の無い入力を受け付けるかの細部である。
どの読みでも安全側の挙動（依頼元や設定を受け付けず、設定と baseline を書かない／setup apply の回復で書くべき global に書く）は変わらない。J13 は置換に失敗して元の bytes を保つ。
オーナーの既存判断 FBK-20261208-ロック待ちの細部は実装で決める（逐語「それ実装では？上流工程で決めること？」。CP が決めない細部は上流で決めず作る側で決める）と
同じ当てはめで決めた（各判断を確定した時点は経緯 file の 2.）。J3・J4・J8・J11・J23・J34 には2b 審査 round 45 の是正（F-607-115〜117）で、J4・J11・J19・J26 には round 46・47 の是正（F-607-116・122・123）で、issue-fixer が同じ当てはめで決めた細部を足してある（経緯 file の 10.・11.）。
round 48 の是正（F-607-123）では、オーナーの指摘を受けて J41 を足し、J26 に起動の語の数え上げの限界を書いた（経緯 file の 12.）。round 49 の是正（F-607-129〜132）では、J41 の見る名前・直し方の案内・例外の扱いを改め、J26 のどちらの確認も拾えない形を挙げ直した（同 13.）。
採らなかった案は各行の代替案の列のとおりで、CP に専用の理由や返し方を定める案（上流で決める）も同じ FBK により採らなかった。
葉 CP 自身も、実行ファイルの同一性の不一致の理由名などを「実装で決め、文書と一致させる」としている（failure_behavior）。2b はこの読みどおりに実装する。

| # | 選んだ読み | 根拠 | 代替案 | 実装が違う選択をしたときの影響 |
|---|---|---|---|---|
| J1 | module と関数の名前は 2. の表 | CP は「新しい module に置く」だけ。`managed_` の接頭辞で責務を揃え、分類と書込を別 module にした（100行の既定） | `managed_settings` に分類と書込をまとめる | 当該の公開名を取る試験は、module または属性の `implementation_missing` で失敗する。名前を変えるなら UT-TD・試験・利用側の呼出しを合わせる |
| J2 | `tests/agy_delegate/` に `__init__.py` を置かない | 置くと `python3 -m unittest discover tests` が `tests/` を sys.path の先頭に入れ、この directory が package `agy_delegate` として import され、実 package を隠す（`tests/issue_envelope_tests/` が別名にしている理由と同じ）。`tests/jev_hooks/` 等と同じ扱い。オーナー判断 2026-12-19 でこの進め方を続けるとした（葉 CP の selected_solution） | 別名の directory（`tests/agy_delegate_tests/`）にする | `discover tests` はこの directory を拾わないので、CI は専用 step（`discover -s tests/agy_delegate`）で実行する。両 workflow に step を足してある（9.） |
| J3 | 作り手の判断。相対・不在・symlink の別名・`..`・字種 S の外であれば `ValueError`（05a・05b）。末尾が点か半角空白の path 要素を持つ W も同じ（30d）。理由が1つも確定せず、git の管理 file を読めないため内包を確かめられない W も `ValueError`（32d・35a）。確定した理由があれば、読めない管理 file があっても理由を返す（32a〜32c） | 葉 CP の文言では一意に決まらない。末尾が点か空白の要素は Windows が別の名前に読むので、その N は W の外を指しうる（I4）。確定した理由を例外で捨てると、葉 CP が求める理由と案内が返らない。failure_behavior の3理由は本体・linked root でない配置・内包に対応する。05b の `.git` は正常な linked root の形で、この3理由には該当しない。前提を満たさない W をどの理由か例外で断るかの細部で、どの読みでも W を受け付けず、W の中に何も作らない（I2）。FBK-20261208-ロック待ちの細部は実装で決める の当てはめ（上の段落） | 前提違反専用の理由を CP に定義する（上流で決める。FBK-20261208 により採らない）。3理由のどれかを返す（定義が当たらない） | 理由なしの受理と、定義が当たらない理由を返す実装を検出する |
| J4 | 「内側の登録済み worktree」は、W が属する repository（W の .git file の commondir、無ければ最も近い祖先の .git）の `.git/worktrees/*/gitdir` から読む。本体の作業ツリーや root でない directory でも、内側に登録済み worktree があれば理由を足す。読めない登録が他にあっても、読める登録で確かめられれば足す（32c）。gitdir の無い管理 directory と directory でない entry は登録に数えない（32e） | CP「登録済み worktree は本体の .git/worktrees/*/gitdir から読む」「複数に当たれば全部を返す」。gitdir が無ければ登録の root を示すものが無いので、CP の登録に当たらない | 本体の作業ツリー・root でない directory では contains を見ない。gitdir の無い登録も読めない登録として `ValueError` にする（CP の登録に当たらないものを理由に、条件を満たす W を断る） | 2つの理由の両方を期待する 02c・04a・04b と、受理を期待する 32e が失敗する |
| J5 | `.git` が symlink、または「gitdir: 」で始まらない file なら root ではない | CP「W/.git が「gitdir: 」で始まる通常 file」 | symlink を辿る | 03c が失敗する |
| J6 | 案内は固定文の列で、2つの理由で同じ文、絶対 path を含まない。contains だけのときの案内は固定しない | CP の interfaces Result.guidance | 理由ごとに文を変える | 02a・02b が失敗する |
| J7 | 同じ意味を確かめた字句の許可リストで規則を読む。`$`・`\z` を `\Z` に読み替えて `re.search` で評価する。詳しい構文は下の「J7 の構文と Python での確認」 | CP は RE2 互換と全体一致を求める。flag・拡張グループ・英数字 escape・曖昧な文字 class・上限外の繰り返しは下記の条件で拒む | RE2 で評価するには、この標準ライブラリだけの試験に依存を加える必要がある | 13a は規則を、28a〜28d は支援の許可と拒否を確かめる |
| J8 | `Select-String -Path` の wildcard は N の後の最後の要素だけ。N 自身に付けた `N*`・`N?` は不可。要素から除くのは、点と半角空白だけからなる要素（`.`・`..`・`. `・`.. `・`...`・空白だけ）。名前の文字か、最後の要素の wildcard を1文字でも持てば可（`a..b`・`.git`・`..a`・`a b`・`a.`・`..*`）（30a・30b） | CP「<P> は N で始まる W 自身かその配下」「最後の要素に * と ? も使える」「. と .. を要素に持たない」。`N*` は N の兄弟に一致する。Windows は path 要素の末尾の点と空白を落とすので、点と空白だけの要素は `.`・`..` の別表記として N の外か N 自身に解決されうる（主文脈が Windows PowerShell 5.1 の一時 directory で10通り試した範囲では、N の外の一覧は返らず、N 自身に解決される形はあった）。`a.` のような要素は N の中に解決される | `N*` を許す。除くのを `.` と `..` の完全一致だけにし、`...` や `.. ` を許す | 12d か 30a が失敗する（兄弟や親の directory を検索・一覧できてしまう） |
| J9 | `READ_ONLY_COMMAND_NAMES` を足す | ルート CP「README の許可コマンド一覧が実装の許可一覧の定数と集合として一致」の定数が要る | WU-607-docs の 2a で決める | 11d が失敗する |
| J10 | 分類の結果の属性は `reasons`・`write_root`・`settings_sha256`。JSON でなくても読めた bytes の SHA-256 を返す | CP の inspect の出力（settings_sha256） | 読めても不正なら `None` | 17g が失敗する |
| J11 | 作り手の判断の2点。(1) permissions キーの欠落: 16d と 20c は、欠落なら `unreadable_or_invalid`、空 object（全群を空で明示する場合を含む）なら `unrecognized`。(2) read と write の対象が無いか複数のときの command・deny の比較先: read と write に共通する妥当な N が1つのときだけ比較する。17b は `allow_too_broad`。省くのは command と deny の比較だけで、N に依らず決まる理由（ask の規則の `ask_present`、対象が複数の `allow_too_broad`、未知の群・どの管理形にも無い操作・read か write の欠落の `unrecognized`）は、比較先が決まらなくても、P が不適格でも全部返す（31a・31b）。対象の P だけで決まる理由（依頼元の条件を満たさない既存の directory の `allow_too_broad`、N として束縛できない対象と不在で不正な P の `unrecognized`。J23）も、共通の N の有無に依らず、対象ごとに調べて全部返す（34a〜34c。例: 本体の N の `read_file` だけなら `allow_too_broad` と `unrecognized`、W の管理形に別 distro の対象を1つ足せば同じ2つ） | 葉 CP の文言では「permissions が object でない」にキー欠落を含むか、また対象が無いか複数のとき command と deny を何と比較するかは一意に決まらない。(1) は欠落を object が得られない読取と読む。(2) は比較先が一意でない入力に command・deny の理由を足さない。不適格な既存 directory の完全形は `allow_too_broad`。W の中の部分 path は J24。どちらも管理形でない設定をどの理由で断るかの細部で、どの読みでも管理形でないと分類し、切替は書かない。FBK-20261208 の当てはめ（上の段落） | (1) 欠落を未知の差とする。(2) 対象が決まらなくても command の数や deny の種類別に理由を返す。どちらも CP に専用の定めを置く案（上流で決める）は FBK-20261208 により採らない | 16d と 20c が同じ入力に同じ理由を求める。17b も文言の当たらない追加理由を拒む |
| J12 | 余分な deny（未知の構文・依頼元の外・`..`・`//`・`/**`・W の中の別 path・deny の中の `read_file`）と未知の群は、必要な規則が揃っていれば `settings_global_unrecognized` だけ。W の corpus・E・G の deny を別の依頼元の N の deny に替えた形は、欠けた種類の理由と `settings_global_unrecognized` の両方（17d・17e。「複数に当たれば全部」） | CP「上の分類に当たらない差」。ルート CP の permission_root 試験の改訂の読み | 余分な deny を許す | 17f が失敗する。deny を N に束縛しない実装（M139）は 17d・17e が失敗する |
| J13 | 書込（19）の事前読取で断るのは、global の JSON object が得られない場合だけ（読めない・JSON でない・UTF-8 でない・重複 key・トップレベルが object でない）。そのとき 19c は `ValueError` か `settings_global_unreadable_or_invalid`。permissions の各形（欠落・空 object・全群が空・object でない値・list でない群・文字列でない群の要素・余分な規則）は断らず、W の管理形を書いて空を返す（19b・19d）。20c・20e・20f は分類と同じ理由。21b の OS の置換失敗は作り手の判断で `OSError` か `ValueError` の例外（書込と切替の両方）。22a の読取・比較失敗は `settings_global_write_unverified` | 葉 CP の setup apply の失敗の列挙は「permissions が object でない」を含まず、I3 は permissions だけを書き換える。setup apply は、run が分類（`unreadable_or_invalid`・`unrecognized`）で止まった global を回復する手段なので、permissions の形の違う global に書けないと回復できない。分類の `unreadable_or_invalid` に permissions の型違いが入るのは CP の定義どおりで（17g）、書込の事前読取とは別の段階。置換が失敗して読取段階に進めない場合の返し方は葉 CP の文言では一意に決まらない。`write_unverified` の定義は書いた後の読み直しなので当たらない。返し方の細部で、どの読みでも失敗として返し、元の bytes を保ち一時 file を残さない（21b）。FBK-20261208 の当てはめ（上の段落） | 置換失敗の理由を CP に明記し、理由として返す（上流で決める。FBK-20261208 により採らない）。permissions の型違いも書込で断る（setup apply の失敗の列挙に無く、回復の手段が無くなる） | permissions の形で書込を断る実装（M95・M97）、未定義の理由で置換に失敗したと返す実装、読取段階の理由を混同する実装を検出する |
| J14 | baseline の project・shared が無いときは `{"exists": false, "sha256": null}`。`global_other_sha256` は直列化を固定せず、64桁の16進と、鍵の順・空白・permissions・`useG1Credits:false` の削除と追加で変わらないことだけを見る。`recorded_utc` は UTC の ISO8601 | CP「project と shared（それぞれ exists と sha256）」「canonical JSON の SHA-256」 | canonical の直列化（`native_paths.digest_value`）を固定する | 23c・24b・24f が失敗する |
| J15 | `useG1Credits` は厳密な `false` と欠落を同じに扱い、両方向（false の削除・欠落からの false の追加）を一致とする。`true`・`0`・`"false"`・`null` は、記録が false でも欠落でも変更とする（24b・24c・24f） | 葉 CP の baseline の形は `global_other_sha256` の1値で、正規化（厳密な false を欠落と同じに扱う）が記録と照合の両側に掛かるため、CP の定義が対称な挙動を決める（F-607-64） | 欠落から false への向きを試験しない（CP の挙動が未検証のまま残る） | 片方向だけを一致とする実装（記録の形を変えないと作れない）と、正規化を外した実装（M26）は 24b か 24f で失敗する |
| J16 | 無い・安全でない baseline（0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink・大きすぎる・形の違反）では `settings_baseline_missing` だけを返す。大きさの上限は固定せず 2MiB で試す | CP の「baseline が無いか壊れている」と既存 `cohort_private_io` の検査。global と各層の設定は変えていないため、違いを示す他の理由は当てはまらない | 安全でない baseline に別の理由名を付ける | 25a〜25c は `settings_baseline_missing` 以外の理由も拒む（M61） |
| J17 | baseline の home は passwd の home（`HOME` は囮にして使わないことを確かめる） | 既存 `cohort_paths`（HOME の自己申告を使わない）と CP の流用の記述 | `HOME` を使う | 23a・23b が失敗する |
| J18 | 閉包を求められない形 (5) に、CP の列挙と同じ種類の `os.popen`・`os.posix_spawn*`・`__import__` を加えた | 子プロセスの起動・動的 import の同じ種類。実リポジトリの閉包には無い | CP の列挙だけにする | 将来これらが閉包に入ると 09a・09b が失敗する（黙って見落とさない） |
| J19 | `curl` が network から取った script を `bash`・`sh` に渡す形（`curl ... \| sh`）は、W の script を起動しないとして辿らず、失敗にもしない。それ以外の、script の operand の無い `bash`・`sh`（heredoc を除く）は、本文が分からないので (3) で失敗にする（J26 の数え上げ。10h）。`bash -c` は (3) で失敗にする。shell の (a) の `-m` が W にも標準ライブラリにも無い module なら (1) で失敗にする | `.claude/hooks/install_pkgs/install_pkgs.sh` は network から取った script を sh に渡すだけで W の script ではない（CP「install_pkgs.sh は python3 を起動しない」） | 標準入力の sh をすべて失敗にする（`install_pkgs.sh` で 09a・09b が失敗する）か、すべて通す（`cat x.sh \| bash` のような W の script の流し込みを見落とす） | `curl` で取った後に別の file として動かす W の script は、その起動の行で数え上げに掛かる |
| J20 | TestDesign の置き場は repo 直下の `test_design/TD-607-managed.toml` | `issue_envelope/README.md`「TD は test_design/TD-<issue>.toml に置く」。WU ごとに分けるため id に `-managed` を付けた | `agy_delegate/test_design/` に置く | どちらも `issue_envelope` の配置検査を通る |
| J21 | global の permissions と、その中の allow・ask・deny に重複 key を作る。後の値は正常な fixture と同じ。前後とも同じ値の重複も各位置に作り、permissions 外のトップレベルと入れ子でも同値の重複を試す（`global_settings_cases.py`） | 重複 key は読み手が前後どちらの値を採るかで設定が変わりうるため、CP の failure_behavior の「JSON でない」に含める。既存の `agy_delegate.strict_json.load_json` も全階層の重複 key を拒否する | トップレベルでだけ拒否するか、前後のどちらかを採る。値が同じときだけ認める | 17g・19c・20c・22a・24e・26b は重複自体を拒む。17g は `settings_global_unreadable_or_invalid`、`write_root` は `None`、`settings_sha256` は読めた原 bytes の SHA-256 |
| J22 | 無い・directory・symlink の settings.json は読めない global とする。symlink の先には読める正常な file を置く | 既存の `agy_delegate.settings_file_read.read_settings_bytes` は通常 file 以外と symlink を拒否する。CP の failure_behavior の「読めない」に該当する | symlink の先を読み込むか、読めない場合を空 bytes とみなす | 17g は `settings_global_unreadable_or_invalid` と `write_root`・`settings_sha256` の `None` を見る（M57・M58）。書込・切替・baseline の扱いは J31 |
| J23 | 17h〜17j と 20c・20e は、下の入力×理由表と `permission_reason_cases.py` の集合を完全一致で確認する。作り手の判断の2点。(1) list でない群は `unrecognized`（W の規則を鍵にした object も含む）、ask_present は規則の list が空でないときだけ。型の崩れた群（文字列でない要素を持つ list を含む。J39）からは規則を読まず、その群の規則による理由は足さない。読める他の群から決まる理由は返す（31c）。(2) 正しい表記でない native（別 distro・`..`・不正な distro・空の distro・末尾が点の distro）は N として束縛できず `unrecognized`。字種 S を外したか、末尾が点か半角空白の要素を持つ既存の WSL directory は `allow_too_broad`。同じ形の存在しない P は `unrecognized`（既存でないので `allow_too_broad` の定義に当たらない）（17j・30e） | 葉 CP の文言では list でない群の理由、list でない ask の空の意味、非正規な native 表記で比較する対象は一意に決まらない。どちらも管理形でない設定をどの理由で断るかの細部で、どの読みでも管理形でないと分類し、切替は書かない。FBK-20261208 の当てはめ（上の段落） | (1) 不正な群を `unreadable_or_invalid` に含める。空の deny と同様に比較する。(2) native の別表記を既存 directory に解決して理由を選ぶ。どちらも CP に専用の定めを置く案（上流で決める）は FBK-20261208 により採らない | 設定が同じ分類と切替で同じ結果になる。分類時の `write_root` は `None` |
| J24 | 17b・20e とも、W の管理形に `read_file(N/x)` または `write_file(N/x)` を1つ足すと `{settings_global_allow_too_broad}` | CP の「read と write の対象が複数ある」。read と write に共通する N は一意に W を指し、もとの2 command と全 deny が揃う。ask は空。同じ fixture を `additional_file_targets` から取る | command や deny の比較先に部分 path も含める（比較先の論点は J11） | M62 で `command_not_read_only` も返すと、両方が失敗する |
| J25 | 別の操作の規則の引数は、既存 `agy_delegate.settings_decoders.RULE`（`<操作>(<任意の引数>)`）の形に合わせた例（URL・server 名・N・`*`）で試す | agy の実際の引数の書式はリポジトリに無い。分類は引数に依らず操作で管理形でないと決まる | agy の文書の書式に合わせる | 引数の書式で分類を変える実装でも、管理形の4規則に無い規則は管理形でないので試験は変わらない |
| J26 | 閉包の計算で、既知の前置き（代入・`exec`・`timeout`・`env`・`setsid`・`$limiter` 等）以外のコマンド（`nice`・`stdbuf`・`flock "$LOCK"`・`xargs`・`sudo`）と W の外の path のコマンド（`/usr/bin/env` 等）の引数に置かれた python（`python`・`python3`・`python3.N`）と `bash`・`sh` は、その位置からの起動として辿る（(a) なら閉包に入れ、(a)〜(d) でなければ (1)、`sh -c` なら (3)）。`which python3` のように起動でない引数も起動として扱い (1) にする（誤検出は失敗の側）。辿れない書き方（変数で指した python、eval・trap の文字列、W の外の script など）は種類を数え上げず、shell の本文に出る起動の語（python、`-m`、shell の名前、`.sh`・`.py` の file 名）の数から、辿った起動の語と例外の語を引き、残れば (1) か (3) にする（`launch_mentions.py`。10h）。例外は4種類で、注釈・`command -v`・`echo`/`printf`/`warn` の文言（葉 CP の照合の (1)）と、`curl` から渡す sh（J19）。違う値の代入がある変数で作る path は決められないとする。**数え上げが拾えない形**は2種類ある。(あ) 起動の語が文字として1つも出ない形（環境変数の値だけで決まるコマンド、拡張子の無い W の外の script の読込）。(い) 起動の語は出るが、例外か辿った起動の語として引いてしまい黙る形（37b の入力）: 存在を確かめた python を変数に入れて `-` か `-c` で起動する、W の中の script に起動を引数か環境変数で渡す、引用符の無い heredoc の本文の `$(...)` で起動する、関数を定義した後で path の変数の値を変えて呼ぶ。(あ) と (い) のうち、E の外の package・directory・W 直下の file の名前が hook の置き場に出るものは、書き方を読まずに名前を見る 37（J41）が捕まえる。**どちらの確認も拾えない形**のうち、知っているものは次の5つで、これで全部とは言えない。(a) 起動する相手の名前が、つながった文字として hook の置き場に出ない（名前を変数で分ける、環境変数や hook の置き場の外の file から読む）。(b) E に在る package に足した module を読み取れない書き方で起動し、その module が E の外の package を import する。hook の置き場に出る名前は E に在る package だけで、09a は起動から届いた module しか読まない（辿れる書き方なら 09a が不足として失敗する）。(c) 閉包の Python の module が、E の外の script を子プロセスとして起動する（例: `subprocess.run(["bash", "ops/k.sh"])`）。名前は hook の置き場に出ず、python のコード側は下のとおり葉 CP の (4)(5) の形だけを見る。(d) J41 の例外にした file と名前の組で、読み取れない書き方で package を起動するか、その directory の script を起動する。(e) J41 が名前を数えないもの（`.gitignore` が挙げる `tmp` など、W 直下の `.md`）を script として起動する。辿れる書き方で、その file が無ければ (3) になる。(a)〜(e) は、1例ずつ合成の W で試し、どちらの確認も黙ることを確かめた。これらは shell や Python の解釈を増やして追わない。python のコード側は、葉 CP の (4)(5) が対象の形を名指しで定めるので、今の扱いを変えない。閉包の385 module にある `subprocess` の `run`・`Popen` 等の呼出し21件のうち10件は argv の先頭が literal でなく（AST で数えた。例: `gitgate/cli.py` の `git_argv`、`codex_worktree_exec/untracked_policy.py` の `prefix + [...]`）、静的に決められないものを失敗にすると、この10件に呼出しごとの例外が要る | CP の (1) は「$limiter のような前置きの直後」の python3 も起動に数え、新しい形を黙って見落とさないことを求める（F-607-69）。辿れば E を広げる側（deny が増える側）に倒れる | (1) の problem にする（辿らない） | 黙って捨てる実装では、`nice python3 -m <package>` の package が閉包から落ちて E の不足を見逃す。problem にする選び方でも見落としは無いが、09a が理由の無い失敗で止まる |
| J27 | 05b・15b・17j・20c・29a は W の祖先・中間・root、12c は P の N より下の中間・末尾と T、13d は N 自体（native の path の3要素と distro）で、同じ205文字を各位置に使う。13d の distro は N の distro を替えた形と `//wsl.localhost/a{char}b/tmp/x` の両方を使う（4b(6)）。15c・17j・20c・29b も distro の205文字（と空の distro）を、17j・20c は存在しない P の205文字も試す | I4 の値は N を含めて S に限る。N の distro は WSL 側の workspace path を取る 05b の引数に含まれず、N を組み立てる側で検査する。`*`・`?` は検索の P の末尾だけを不許可例から除く。NUL はファイル名を作れず共有集合外、`/` は区切りで S 内 | 位置ごとに代表文字を選ぶ | 変異で字種を広げた位置と試験の対応を 8. に記録する |
| J28 | 要素の区切りは半角空白1つだけで、二重の空白・tab・空白と tab・NBSP・U+3000・区切りの欠落は、どの要素の間でも不許可。`-SimpleMatch` は最後だけ（`-Pattern` と `-Path` の間、先頭、2か所は不許可） | CP「要素の区切りは半角空白1つ」「Select-String -Pattern '<T>' -Path '<P>' の順で、最後に -SimpleMatch を0回か1回」 | 空白の1回以上を許す | 区切りを広げた規則（M41・M42）と `-SimpleMatch` の位置を広げた規則（M43）は 12f が失敗する |
| J29 | 支援の自己検査（10a〜10i・27a〜27c・28a〜28d）は `test_support_*.py` に置く。2b の是正で足した試験の file は 11. の表に挙げる（名前は対象で決め、`test_managed_` で始まるとは限らない）。どちらも TestDesign の `ut_tc` に入れない | 自己検査は 2a でも通り、TestDesign の `ut_tc` に入れると各 TC の `red_evidence` に非0の終了コードを求める検査と食い違う。2b の是正の試験は実装がある状態で書いたので、`red_evidence` が認める唯一の理由 `implementation_missing` の Red が無い | Red の TC に混ぜる | 支援の自己検査は 2a・2b とも専用 discover と CI step で走る（7.） |
| J30 | 試験と支援の module は100物理行以内に分けた（責務ごとの `test_managed_<対象>_<観点>.py` と共通の前提 `*_case.py`、閉包の計算の支援を起動口・python の辿り・shell の字句解析・前置きに分けた）。100行を超えて残す file は無い（10.） | 共通 guidance のコード構築原則（新規 Python module は100物理行以内）。`maintainability_lint` は `tests/` を対象外にするので試験の側で守る（F-607-72） | 超える file に理由を書いて残す | 既存の TC file の名前は変えず、中身を新しい file へ分けた。後続 WU の試験も同じ形で書ける |
| J31 | global の事前読取（19c・20c）、置換直後の読み直し（22a）、baseline の照合・記録（24e・26b）にも J21・J22 を適用する。24e は `settings_global_unreadable_or_invalid` で既存記録は不変。26b は `ValueError` で記録を作らず、既存の記録も保つ。permissions の形の違いは J13・J33 で、ここ（JSON object が得られない場合）に入れない | 2. の契約。global の原データが読めない・一意に解釈できない場合、global の他メンバの変更や baseline 自体の破損としては判定できない。切替の読み直し段階は CP の専用理由で返す | permissions の fingerprint への寄与が無いことを根拠に、重複 key を読み飛ばす | 重複 key を無視する M56 と symlink を辿る M58 を検出する。19c・20c は entry とリンク先の不変、22a は読み直しエラー後に元へ戻さないことも確かめる |
| J32 | 作り手の判断。W を取る3関数（`managed_permissions`・`write_managed_permissions`・`switch_managed_permissions`）は、依頼元の条件を満たさない W（本体・root でない directory・内包）と `workspace_reasons` の前提の外の W（J3）を `ValueError` で断り、何も書かない（29a）。書込は N を作れない distro（不在・空・S の外）も `ValueError`（29b）。切替は現在が管理形でなければ W を検査する前に分類の理由を返してよい（20c の distro の場合と同じ。どちらも書かない）。現在が別の P の管理形のときは `ValueError` | 葉 CP の I4（管理形の書込範囲は1つの linked worktree の root だけ）と setup apply の失敗の列挙（W が依頼元の条件を満たさない）から、書かないことは決まる。理由で返すか例外で返すかは一意に決まらない。run と setup apply は先に `requester_reasons`（`workspace_reasons` の理由と、その `ValueError` を理由の名前に直したもの）で W を断るので、ここへ不正な W が来るのは、呼出し側の誤りか、その後に W が変わったときで、設定の理由の列に依頼元の理由を混ぜない。どの読みでも書かない。FBK-20261208 の当てはめ | 依頼元の理由の列を返す。分類の前に W を検査する（20c の distro の場合と食い違う） | W の検査を外した実装（M101〜M103）を検出する。setup apply は baseline を書く前に `requester_reasons` で W を検査する（9.） |
| J33 | 作り手の判断。`record_baseline` は permissions の形（欠落・空 object・全群が空・object でない値・list でない群・文字列でない群の要素・余分な規則）を問わずに記録し、`baseline_reasons` はその形で理由を返さない（24g。両方向） | 葉 CP の `global_other_sha256` は permissions を除いた fingerprint で、setup apply の失敗の列挙は permissions の形を含まない。照合が permissions の型違いに `unreadable_or_invalid` を返すかは一意に決まらないが、run は分類（17g・17i）で必ず止まり、照合と分類の責務を分けられる。どの読みでも run は書かずに止まり、setup apply は回復のために記録できる。FBK-20261208 の当てはめ | 照合でも permissions の型違いに `unreadable_or_invalid` を返す（分類と重なる） | 記録で断る実装（M95）と照合で理由を返す実装（M96）を検出する |
| J34 | 作り手の判断。`read_only_command_rules` は N として正しくない native（字種 S の外の文字・`.` か `..` の要素・末尾が点か半角空白の要素・空の distro・path の無い N・`//wsl.localhost/` で始まらない値・相対）から規則を作らず `ValueError`（13d・30c） | I4 は「値は単一引用符で囲んだ字種 S の文字列だけ」「対象は W の中の絶対パスだけ」。字種 S の外の native から規則を作ると、規則が許す値に S の外の文字が入る。末尾が点か空白の要素を持つ native から規則を作ると、Windows が末尾を落として読む別の directory（例: `wt.` に対する兄弟の `wt`）が対象になりうる。呼出し元（`managed_permissions`）が W を検査するので通常は届かないが、公開関数の入力として断る側に倒した。どの読みでも正しい native の規則は変わらない。FBK-20261208 の当てはめ | 呼出し元の検査に任せ、検査しない | 検査を外した実装（M111）と path の無い N を許す実装（M117）を検出する |
| J35 | 作り手の判断。project・shared の bytes は JSON として解釈せずに SHA-256 を記録・照合する（24i。空白の違いも変更）。project・shared が directory か symlink なら、照合はその層の理由（`settings_project_layer_changed` か `settings_shared_layer_changed`）だけを返し、記録は `ValueError` で何も書かない（24j・26d） | 葉 CP の baseline は「有無と SHA-256」で「project/shared の一般 schema を推測しない」。読めない層は SHA-256 を求められず、記録と同じと示せないので、その層の「有無か SHA-256 が違う」に当てる。既存の `read_settings_bytes` は通常 file 以外と symlink を拒否する（J22 と同じ）。どの読みでも run は止まり、setup apply は書かない。FBK-20261208 の当てはめ | 照合で `settings_baseline_missing` か global の `unreadable_or_invalid` を返す。symlink の先を読む | symlink を辿る実装（M108）、global の理由を返す実装（M109）、層を JSON として解釈する実装（M110）を検出する |
| J36 | 実行環境の前提（一時 directory の path が字種 S だけ・file 名の符号化が UTF-8・Python 3.11 以上）を満たさないときは、skip ではなく `environment_precondition_unmet` の失敗にする（6.）。前提の確認より先に失敗しないよう、試験と支援、および収集時か Python 3.10 で走る試験から読み込む agy_delegate の module は、同版で import できる形にする（相対 path の試験の cwd は `contextlib.chdir` でなく `working_directory.py` で替える）。範囲と後続への条件は J40・9. | 前提を満たさない環境では、正しい実装でも肯定の試験が `ValueError` などで失敗し、2b の実装者が環境の違いを実装の欠陥と取り違える。skip にすると CI で黙って通る。import 時に版で失敗すると、案内の無い収集失敗になる（F-607-100） | skip にする | TMPDIR に `+` を含めた参照実装の実行で、依頼元を一時 directory の下に作る55試験がすべてこの message で止まる。Python 3.10 でも同じ55試験がこの message で止まり、ERROR・収集失敗は0件（8.。どちらも 2a の106試験での実測。2b の是正で足した試験は 11.） |
| J40 | 作り手の判断。`environment_precondition_unmet` の失敗を約束するのは Python 3.10 まで。3.10 では全 TC を収集でき、前提を確かめる試験（2a の106試験のうち55件。2b の是正で足した分は 11.）がこの理由で失敗し、残りの試験は実行される。この収集は、試験と支援に加え、その先頭の import から収集時に読まれる agy_delegate のすべての module が 3.10 で import できることにも依る（2a の時点の測定は 4b の (H)。試験と支援を足すと増える）。3.9 以下はこの案内を約束せず、3.9 の実測では収集失敗の ERROR が出る | 3.9 では、WU の外の既存の `agy_delegate/image_source.py`（`private_home.py` → `agy_delegate.cohort_paths` から import される）と試験の支援 module の9 file（11か所）が、import 時に評価する注釈の `X \| None` などで TypeError になる（4b の (H)）。既存の module は 2a で変えられず、支援だけを 3.9 に合わせても同じ ERROR が残る。CI は `python-version: "3.x"`、手元は 3.12。ERROR は実装の欠陥（FAIL）と取り違えない形で現れ、どの読みでも 3.11 未満で 2b の実装を合格と誤認しない（安全側の挙動は変わらない）。FBK-20261208-ロック待ちの細部は実装で決める の当てはめ | (a) 各 TC の先頭で版を確かめ、3.9 以下でも案内付きの ImportError にする（全 TC と支援の自己検査を書き換えるが、収集失敗であることは変わらない）。(b) 支援 module に `from __future__ import annotations` を足す（既存の image_source.py の失敗が残る）。(c) 3.11 未満を約束しない（3.10 で import 時の 3.11 依存が入っても見逃す） | 2b が `cohort_paths.py` を managed/v1 用に改めるときも、後続 WU が収集時に読まれる module を改めるか増やすときも、収集時に 3.11 以降の機能を使わない。新規 module と依存は 3.10 で到達する経路で同版から import できる形に保つ。変更で約束を満たせなくなる場合は J36・J40・6.・7.・9. の範囲と期待を改める（4b(9)） |
| J37 | `WSL_DISTRO_NAME` の欠落は空と同じ。管理形の候補でも分類が `settings_global_unrecognized` を返し `write_root` は `None`。切替は同じ理由で書かない（17j・20c） | 既存の `agy_delegate/native_paths.py` の `native_workspace_path` は欠落を空と同じに扱う。管理形の生成（15c）と書込（29b）は欠落も空も `ValueError`。分類・切替は空の distro で `settings_global_unrecognized` を返し、切替は書かない。この返し方を欠落にも適用する。どの読みでも書かない。FBK-20261208-ロック待ちの細部は実装で決める の当てはめ | `ValueError` を送出する案は、分類が理由を返す公開境界に合わず、欠落と空で結果が分かれる。`KeyError` を許す案では inspect・run が理由を示せず中断する | 環境変数を添字で取得する分類と切替を 17j・20c で検出する（M123・M124） |
| J38 | v1 baseline は `recorded_utc` を含む5鍵、各層は `exists` と `sha256` の2鍵を要求する。`recorded_utc` の読取時の値の検査は固定しない。記録が UTC の ISO8601 を出すことは 23c、時刻を照合しないことは 24h、鍵の欠落は 25b で試す | 葉 CP は `recorded_utc` を形式に含め、I7 は時刻を理由にしない。J14・J16 と同様に、記録の欄が揃うことと記録した時刻を照合に使うことは別に扱う。照合の比較項目は同じで、壊れた形は設定も baseline も書かずに返す。FBK-20261208 の当てはめ | 鍵を省いても受理する案は記録の形式が揃わない。読取時に UTC の値の形式まで強制する案は照合に用いない欄への制約を増やす | 鍵の欠落を補って読み進める実装は 25b が失敗する。照合時に値の形を検査するかは試験で決めない |
| J39 | 群を明示したときは文字列の list として読む。正しい list に文字列でない要素を1つ入れた入力は `settings_global_unrecognized`（17i・20c）。書込・記録・baseline 照合での扱いは J13・J33 | 葉 CP の規則は文字列の集合。型違いの理由は CP が細分しないため、群全体の型違いと同じ J23 の理由を使う。どの拒み方でも run は書かずに止まり、setup apply は回復のために書ける。FBK-20261208 の当てはめ | `unreadable_or_invalid` とする。ask に型違いの要素があるだけで `ask_present` とする。要素を捨てて受理する案は管理形の比較にならない | 型の違う要素を捨てる M153 は 17i・20c が失敗する。書込（19d）・読み直し（22a）・baseline（24g）も、同じ生成関数（`malformed_group_cases`）で作る同じ種類の入力を使う。元にする form が違うので、数と規則の鍵は違う（19d は別の P の管理形、22a は W の管理形、24g は baseline の form。4b(8)） |
| J41 | hook の置き場の file に、E にも G にも無い W 直下の directory か file の名前が文字として出れば失敗にする（37a。`hook_directory_mentions.py`。W 直下の `.py` は、`-m` や import に書く、拡張子の無い名前で探す）。hook の置き場は `.claude/settings.json`・`.codex/hooks.json` と3つの hook の directory の全 file。失敗の文は、直し方を3つに分けて示す（37d）。(1) package（直下に `__init__.py` を持つ directory）を起動するなら、起動を `python3 -m <package>` の形に書き、package を E に足す。(2) script の file を起動するなら、その file を hook の置き場へ移す。(3) 起動しないなら、例外の一覧 `NOT_LAUNCHED`（(file, 名前) の組ごとに起動ではない理由を書く。14組。一覧と理由は 11.）に足す。使われない例外と理由の無い例外も失敗になる（理由が無く、使われてもいないものを含む）。注釈の中の名前も数える。数えないのは、`.md` の file と、`.gitignore` が名前を挙げるもの（W 直下の `tmp`、hook の directory の `__pycache__` など） | この照合の相手は、hook を変えて E への追加を忘れる人とエージェントで、攻撃者は想定しない。09a・09b は起動の書き方を読むので、読み違えた書き方では黙る（J26 の (い)）。起動を足せば、ほぼ必ず package・directory・file のどれかの名前が hook の置き場に出るので、名前だけを見れば書き方に依らない。Python の有無で絞らないのは、hook は Python の無い directory や W の直下の script も起動でき、絞るとそれを知らせないため。script を E に足さずに移すのは、葉 CP が E を、閉包の Python package と4件（`.git`・`.claude`・`.codex`・`.githooks`）に限り、足すと 09a が余分として失敗するため。hook の置き場は E にあるので、移した script への書込は拒まれ、中に出る名前も 37 が見る。オーナーは、残る形を限界として書くだけの案に「忘れない対策はしないの？」と答えた（主文脈が伝えた）。注釈: 注釈かどうかを決めるには、shebang・heredoc の本文・引用の中の `#` を読み分ける解釈が要り、同じ見落としが戻る。数えても例外は1組増えるだけ。`.md`: 起動されない説明文で（葉 CP の「script の辿り方」も script に数えない）、数えると例外が、hook の置き場の `.md` で20組、W 直下の `README.md` で2組増え、理由を確かめずに足す一覧になる。`.gitignore`: 手元に残った file で結果が変わる（`tmp` は hook がデータの置き場として名指しし、手元にだけ在る。`__pycache__` の `.pyc` には checkout の絶対 path が入る） | 残る形を限界として書くだけにする。shell の解釈を増やす。名前を語の境界で区切る（今の14組は同じで、`-mkappa` を落とす）。注釈を除く。`.md` を含める。Python を持つ directory の名前だけを見る（例外は9組で済むが、Python の無い directory と W の直下の script の起動を知らせない）。script の directory も E に足せるようにする（葉 CP の E の定義と 09a の照合を変える） | E から package を1件落とすと、19件中15件は 37a も失敗する。残る4件（ai_layout・blocker_gate・branch_source・harness_trace）は package の中の import だけで届き、hook の置き場に名前が出ないので、09a だけが捕まえる。script の directory や file を E に足すか（37d）、package を辿れない書き方で起動したまま E に足すと、09a が余分として失敗する。そのため失敗の文は、script は移し、package は書き方を直してから E に足すことを示す |

### J7 の構文と Python での確認

規則を字句に分け、以下の構文を受け付ける。字句を通した後で Python の `re.compile` により括弧、範囲、量指定の位置を確認する。

- リテラルは印字可能な ASCII と S の非 ASCII 文字を使える。演算子と同じ記号をリテラルとして使うときは ASCII 記号を escape する。`\.`・`\-`・`\/`・`\ ` も使える。`.` は既定の1文字（改行を除く）。
- 文字 class は `[...]` と `[^...]`、単文字・範囲・escape した ASCII 記号を使える。先頭のリテラル `]` は `\]` と書く。入れ子の `[`、POSIX class、escape していない `&&`・`--`・`||`・`~~`、英数字の escape は拒む。
- グループは捕捉 `(...)` と非捕捉 `(?:...)`、選択は `|`。名前付き捕捉は両方の書式を拒む。許可規則の評価で捕捉名を使わず、Python 3.12.3 が2つの書式の一方だけを解釈するため。
- 繰り返しは `*`・`+`・`?`・`{n}`・`{n,}`・`{n,m}` と後ろに `?` を付ける lazy 形を使える。ASCII 10進数字を使い、空白と余分な先頭ゼロは拒む。最小値と指定された最大値は 1000 以下で、小さい順に書く。入れ子では、同じ階層の最も大きい計数と外側の計数を掛け、1000 を超えれば拒む。`{n,}` は n、回数の上限を指定しない `*`・`+`・`?` はこの積で1と扱う。入れ子の積の制限は、呼出し元が示した `parse.cc` の `RepetitionWalker` に関する実装の知識で、安全側の試験を採った。RE2 の公式 syntax の文書では入れ子の積を確かめていない。
- アンカーは `^`・`$`・`\A`・`\z`。class の外にある `$`・`\z` は Python の `\Z` に読み替えて文字列末尾だけに一致させる。`re.search` で評価し、両端は規則自体で固定する。12e が前後の余分な文字を検出する。

RE2 側は呼出し元が 2026-12-20 に取得した公式 syntax の要約に基づく。Python 側は手元の `python3 --version`（3.12.3）、`python3 -B -m pydoc re`、`re.compile` と `re.search` で次の差を確かめた。Python 3.13.14 でも、参照実装で `discover -s tests/agy_delegate` の全試験（支援の自己検査 28a〜28d を含む）が通った。
3.14 以降（CI の `python-version: "3.x"`）の実測は 6.。RE2 本体での評価は未実測。 [RE2 Syntax](https://github.com/google/re2/wiki/Syntax)

| 拒む構文 | RE2 と Python 3.12.3 の差、またはこの支援で拒む理由 |
|---|---|
| `{,255}`・`{,}`・`{1, 2}`・`{01}` | 先頭2例は Python では下限0の量指定で、RE2 では文字どおり。空白入りは Python では文字どおり。先頭ゼロの Python の受理も確認し、支援は表記を絞って拒む。後ろ2例の RE2 本体は未実測 |
| `{1,4096}`・`{1001}`・`{2,1001}`・`{1001,}`・`(?:a{100}){11}` | Python は回数と入れ子を受理する。RE2 公式 syntax の明記は単独の最小値・最大値の上限1000まで。入れ子は上記の安全側の制限（RE2 の `RepetitionWalker` の判定と同値であることを 2a 審査 round 36 が確かめた） |
| `a**`・possessive（`a*+` 等） | Python は前者を multiple repeat として拒み、後者を受理する。RE2 は前者をまとめ、後者は公式 syntax で非対応 |
| lookaround・atomic group・コメント・後方参照・条件分岐・特殊グループ | Python は lookaround、`(?>...)`、`(?#...)`、`(?P=name)`、定義済みグループへの `\1`、条件分岐を受理した。RE2 はこれらを拒む。Python のパターンでも `\g<1>` は拒否される |
| 名前付き捕捉と全インライン flag | RE2 は両方の名前付き捕捉を掲載する。Python は `(?P<n>...)` を受理し、`(?<name>...)` を拒んだ。RE2 の `U` は Python で使えない。Python には `a/u/x` があり、`L` は str では使えない。共通の `i/m/s` も使わない。Python の `i` が `K` を `k` に一致させることを確認し、パラメータ名は CP の表記で固定する |
| Perl class・単語境界・`\Z`・`\G` | Python の既定の `\d` は全角数字、`\s` は NBSP、`\w`・`\b` は漢字にも効く。RE2 は ASCII の意味。Python は `\Z` を受理し、`\G`・`\z` を拒んだ。RE2 の公式 syntax は `\z` を掲載し、`\Z`・`\G` は非対応 |
| `\0`・`\123`・`\x41`・`\x{41}`・`\C`・`\Q...\E`・`\pN`・`\p{Greek}`・`\N{name}`・`\u`・`\U` と制御文字 escape | Python の `\0`・`\123` は8進、`\x41` は16進。桁によって後方参照との区別が必要なので、同じ例も含め英数字 escape はアンカー2種に限る。RE2 の `\x{...}`・`\C`・`\Q...\E`・`\p...` は Python が拒み、Python の `\N{name}`・Unicode escape の `\u`・`\U` は RE2 が拒む |
| POSIX class・入れ子の `[`・集合演算に見える文字列 | `[[:alpha:]]`・`[a&&b]`・`[a--b]`・`[a&#124;&#124;b]`・`[a~~b]` は Python で `FutureWarning` が出た。`[a--b]` は範囲のエラーにもなった。RE2 の POSIX class を Python に委ねず、集合演算の解釈にも依存しない |

## 4b. 種類別の照合表

試験の入力・判断・前提を種類ごとに、公開関数（(1)）・不変条件（(2)）・実行環境（(3)）・確定した判断（(4)）・理由（(5)）・字種 S（(6)）・RE2（(7)）・
共有入力（(8)）・後続工程（(9)）・入力の型（(10)）に対応づけた現在の表と、組合せの入力の検出（(G)）、import 時の評価（(H)）、本文の件数と参照の照合（(11)）。
対象は `tests/agy_delegate/` の 2a の19 TC と支援 module（56 file・106試験）、2a の時点（dc8f6283）のこの UT-TD、TestDesign。表の件数と試験番号は、その試験と 8. の測定に照らしてある（照合の方法と結果は (11)）。
4b の「現在の試験」「全56 file」はこの 2a の試験を指す。2b 審査の是正で足した file と試験の入力・理由・件数は 11. に書き、4b の表と件数には入れていない。
閉包の計算の支援のうち `hook_launch_forms.py`・`shell_paths.py`・`shell_words.py` と自己検査 `test_support_hook_closure.py`（10b に入力3件を追加）は、4b・7.・8. の測定の後の round 47 の是正で変えた（11.）。
4b・7.・8. の測定と「現在の試験と同じ AST」は、変える前の版についての記述である。
洗い出しの観点（(A)〜(R)）を加えた round、その時点で見つけて直した欠陥と漏れた理由は、経緯 file の 3.。

### (1) 入力の種類 × それを受け取る公開関数

2. の公開関数ごとに引数の種類（W・native・global・project と shared・環境）を挙げ、入力を作る支援の各関数を、それを使う試験に対応づけた。
ある入力を1つの関数で試していれば、同じ引数を取る他の関数でも CP の期待どおりに試しているかを見た。表の「—」はその関数がその入力を取らないこと。
共有入力の数と、試験ごとに渡す form・引数は (8)。
関数の略: WR=`workspace_reasons`、MP=`managed_permissions`、RC=`read_only_command_rules`、CL=`classify_global_permissions`、WM=`write_managed_permissions`、
SW=`switch_managed_permissions`、RB=`record_baseline`、BR=`baseline_reasons`。

| 入力の種類 | WR | MP | RC | CL | WM | SW | RB・BR |
|---|---|---|---|---|---|---|---|
| 正しい linked root の W | 01a・01b・01d（∅） | 14a〜15a | —（N は 11〜13） | —（P は 16a〜16b） | 19a〜19d（∅） | 20a・20b・20d（∅） | — |
| 本体・root でない directory・内包の W | 02〜04（理由。03c は同じ登録済み root の `.git` の接頭辞（別の接頭辞・`gitdir:` の半角空白の欠落・大文字の `Gitdir: `）か entry の種類（symlink）だけを変える） | 29a（ValueError） | — | 17b（その完全形は allow_too_broad。内包する linked root も） | 29a | 29a・20f（17b と共有） | — |
| 相対・不在・symlink の別名・`..` の W | 05a（ValueError。相対は cwd の下に存在する root） | 15b（同） | — | 17j（`..` の P） | 29a（同） | 29a（同） | — |
| 祖先・中間・root に字種 S の外の文字を持つ W | 05b | 15b | 13d（N 自体の各要素。12c は P の N より下） | 17j（既存の P は allow_too_broad、存在しない P は unrecognized。どちらも祖先・中間・root の3位置） | 29a | 29a・20c（17j と同じ入力） | — |
| distro の不在・空・S の外 | —（distro を使わない） | 15c | 13d（N の distro。不在は N の文字列に表れない） | 17j（不在は J37。空・S の外は、環境と N の両方を変える形と、正常な管理形のまま環境だけを変える形） | 29b（ValueError） | 20c（分類の理由。17j と同じ入力） | — |
| N として正しくない native（S の外・`.`・`..`・path の無い N・別の接頭辞・相対） | — | — | 13d（ValueError） | 17j（束縛できず unrecognized） | — | — | — |
| W・別の P・存在しない P の管理形 | — | — | — | 16a〜16c | 21a・22a（別の P の管理形を初期値にする。読み直しで別の P・存在しない P の完全形も観測する）・22b | 20a（存在しない P からの切替を含む）・20b（ask の省略、allow・deny の並びと重複）・20d・22a（読み直しで別の P・存在しない P）・22b | 24a・24b（permissions は比べない） |
| permissions の欠落・空 object・全群が空 | — | — | — | 16d | 19b・19d | 20c | 24b（BR）・24g（RB と BR） |
| permissions が object でない | — | — | — | 17g | 19d | 20c | 24g |
| 群が list でないか、文字列でない要素を持つ | — | — | — | 17i（W の管理形から作る44件。W の allow・deny の規則を鍵にした object と、要素の型違いを含む。J23・J39） | 19d（別の P の管理形から作る同じ種類。object の鍵は別の P の規則） | 20c（17i と同じ44件） | 24g（baseline の form から作る同じ種類。deny が空なので deny の規則を鍵にした形は無く、allow の object の鍵は `read_file(x)`） |
| 読めない・JSON でない・UTF-8 でない・重複 key・トップレベルが object でない global | — | — | — | 17g（構文・符号化・重複を個別に変更、トップレベルの非 object 5種類。下の構造と欄の照合表） | 19c・22a（読み直し） | 20c・22a（読み直し） | 24e（BR）・26b（RB） |
| 分類の各理由（ask・too broad・command・corpus・E・G・未知の差・複数） | — | — | — | 17a〜17f・18a（allow 群や read/write の片方の欠落は 17f） | 19a（ask）・19d（余分な allow） | 20c（ask・command）・20f（17a〜17f・18a の全入力） | 24b（permissions は比べない） |
| W の command・corpus・E・G の deny を別の依頼元の N のものに替えた形 | — | — | 13b（一覧・検索の各規則が自分の N の対象だけを許す） | 17c〜17e | 19a の代表（中身を見ずに置き換える） | 20f | 24b の代表（permissions は比べない） |
| 別の操作・依頼元の中の部分 path の allow | — | — | — | 17b・17h（W の N） | 19d（同じ8件。引数は別の P の N） | 20e（W の N の8件） | 24g（同じ8件。引数は `C:/x`） |
| 読み直しで観測する不正な global | — | — | — | — | 22a（上の読めない・解釈できない global、W の管理形から作る permissions の形と余分な allow、別の P・存在しない P の完全形（書込時の他メンバを保ち permissions だけを替える）、17a〜17f・18a の全入力。(8)） | 22a（同） | — |
| useG1Credits の欠落・false・true・0・"false"・null | — | — | — | 20a（切替後の分類） | 19d（値を変えない） | 20a（値を変えない） | 24c・24f |
| global の permissions 以外のメンバ（値・入れ子・追加・削除・鍵の順） | — | — | — | — | 19a・19b・19d（値を変えない） | 20a（値を変えない） | 24b（鍵の順。トップレベルと入れ子）・24c（入れ子の値）・26a |
| project・shared の有無と中身 | — | — | — | — | — | — | 23c・24d（各層の追加・削除・同じ長さの変更、3層同時）・24i（非 JSON の bytes・空白の違い。両層） |
| project・shared が directory・symlink | — | — | — | — | — | — | 24j（BR）・26d（RB） |
| baseline の不在・破損・安全でない置き場 | — | — | — | — | — | — | 25a〜25c（BR。25b は全必須鍵・型・SHA-256 の形、exists と sha256 の両向きの食い違い。層の違反は実在の層と不在の層の両方の記録に入れる）・26b（RB。安全な移動先に向けた祖先 symlink） |
| 時刻の経過・worktree の追加 | 01b（path の文字列が W で始まる兄弟） | — | — | 18c | 分類に従う | 分類に従う | 24h（BR） |

代表で足りるとした組と、組合せで試す入力:
- WM は現在の permissions の中身を見ずに置き換えるので、不正な P（別 distro・`..`・S の外）の global は 19d の代表（別の操作・部分 path・形の違い）で足りる。
  別の N の command・deny を持つ global も同じ理由で 19a の代表で足りる。
- RB・BR は permissions を比べないので、分類の各理由の permissions は 24b・24g の代表で足りる。RB が useG1Credits の欠落でも false でもない global を記録するかは
  固定しない（setup apply は RB を呼ばず、baseline を書く前の照合でこの global を断る。UT-TD-607-setup の 1.2 の 3.）。`recorded_utc` の読取時の値の形は固定せず、鍵の有無は J38 で固定した。
- 複数の理由・条件を一緒に見る入力は、02c・04a・04b・18a・24d の全理由、12a の葉 CP 指定の複合入力、20b・22b の正規化の併用で、組の意図を確かめる。
  組に含まれる個別の理由・条件は各単独入力で確かめる。25b の層の違反は実在の層と不在の層の両方の記録に入れるので、exists をどの読み方で読む実装に対しても
  単独の違反の入力になる（(G)）。
- `..` や S の外の N は J34 の規則生成で拒まれるので、17j・20c は正常な command 規則を残し、規則の照合より前に N を拒む理由を求める。
  別 distro の完全形、環境と N の両方が同じ空・不正 distro、環境だけが違う空・不正 distro はそれぞれ独立した入力にしている。

固定しない読み直しのケース: W の管理形が保たれ、置換の直後に他の書き手が permissions 以外だけを変えた場合。葉 CP の `settings_global_write_unverified` の説明からは
管理形だけを照合する読みがあり、I3 の「読み直して照合する」からは書いた他メンバも照合する読みがある。どちらの読みでも設定は W の管理形のままで、それ以上書かない。
run は、成功なら版照会の後の baseline 再照合（I1）で他メンバの変化を `settings_global_other_members_changed` として止まり、依頼を渡す起動には進まない。
setup apply（baseline を記録してから書く。9.）は、`write_managed_permissions` が成功を返しても、書いた後に自分で読み直して、ほかのメンバと2つの層を baseline と比べ、
違えば `settings_global_other_members_changed` などで失敗を返す（UT-TD-607-setup の 1.2 の 7.）。その後の変化は、次の run が同じ再照合で止める。どちらの読みでも、安全側の挙動
（依頼元や設定を受け付けず、書かない）は変わらない。FBK-20261208-ロック待ちの細部は実装で決める の当てはめとして固定しない点とする
（採らなかった案: この点を主文脈へ返して決める。安全側の挙動が変わらないので返さない）。22a が確かめるのは、W の管理形と異なる形を読んだ場合と、
global を読み直せないか解釈できない場合である。別の P の完全形は permissions だけを替える。

構造と欄の照合表（葉 CP の interfaces・failure_behavior と 2.・J14・J16・J33・J35 の定義から、baseline と global の構造を鍵・値・層ごとに挙げ、試験の入力と1件ずつ照合した。
project・shared の設定 file は bytes として扱い、その fingerprint を持つ baseline の欄と分けた）:

| 構造と欄 | 葉 CP・UT-TD の約束 | 照合した試験 |
|---|---|---|
| baseline の最上位 | JSON object。鍵は `protocol`・`recorded_utc`・`global_other_sha256`・`project`・`shared`（J14・J16・J38） | 23c は記録を確認。25b は非 object（配列・文字列・整数・真偽値・null）、5鍵の個別欠落、余分・重複、構文・UTF-8・大きさ |
| baseline の `protocol`・`recorded_utc` | `protocol` は整数の 1。`recorded_utc` は記録に UTC の ISO8601 を出し、照合で時刻を比べない（I7・J14・J38） | 23c・24h。25b は鍵ごとの欠落、protocol の別版と誤った型（真偽値・実数・文字列・null・配列・object）。時刻の値の検査は読取の期待に含めない |
| baseline の `global_other_sha256` | permissions を除き、厳密な `useG1Credits:false` を欠落と同じに扱った canonical JSON の SHA-256（J14・J15・J33） | 23c・24b・24c・24f・24g。25b は欠落、型の違反（整数・真偽値・null・配列・object。偽と読める `0`・`false`・`null`・`[]`・`{}` を含む）、文字列の形の違反（空文字列・大文字・非16進・63桁・65桁・末尾改行） |
| baseline の `project`・`shared` | 各欄は `exists`（bool）と `sha256` を持つ object。実在する層は小文字16進64桁、不在の層は null（J14・J16） | 23c。25b は両層ごとに、実在の層（設定 file も実在）と不在の層（設定 file も不在）の両方の記録で、非 object、余分・重複、両鍵の欠落、exists の誤った型（真偽値として読むと真・偽になる値と `"true"`・`"false"` を含む）、sha256 の違反を一欄ずつ変える。実在の層では sha256 の型（整数・真偽値・配列・object）と文字列の形（空文字列も含む）の違反を試し、不在の層では同じ非 null 値を null の要件で拒むことを試す。実在の層の null と不在の層の正しい64桁は exists と sha256 の両向きの食い違い |
| global の最上位と他メンバ | UTF-8 の JSON object。重複 key を全階層で拒む。`permissions` 以外に一般 schema は置かない。`useG1Credits` は記録・照合の正規化と、書込・切替での値の保持を検査する（J13〜J15・J21・J33） | 17g・19c・20c・22a・24e・26b は不在・directory・symlink、構文・符号化・重複、非 object（配列・文字列・整数・真偽値・null）。24b・24c・24f・24g と 19d・20a はメンバの追加・削除・値・正規化の扱い |
| global の `permissions`・`allow`・`ask`・`deny` | 分類は `permissions` が object、その各群が文字列の list。省略された群は空。管理形では allow・deny に所定の規則、ask は空（J11・J23・J39） | 16c・16d・17a〜17i・18a・20b・20c・20e・20f・22a・22b。permissions の欠落・非 object、各群の省略・型違い・要素の型違い、未知の群・各規則の差。19b・19d・24g は setup apply の書込と baseline での扱い（J13・J33） |
| project・shared の設定 file 自体 | あるか、読める通常 file か、bytes の SHA-256 は何かを確かめる（J35） | 23c・24d・24i・24j・26d。非 JSON・空でも記録し、空白だけの差も変更とする。鍵・内部の型・値の形を解釈する層は WU-607-setup |

### (2) CP の不変条件 × それが掛かる関数

葉 CP の invariants I1〜I10 のうち、この WU の関数に掛かるものと、それを確かめる試験（`no_child_processes`・`tree_snapshot`・`file_state`・置換の差替え）。

| 不変条件 | 掛かる関数と試験 |
|---|---|
| I2 子プロセスを起動しない・W の中に作らない | WR・MP・CL・WM・SW・RB・BR の各関数を `no_child_processes` の下で呼ぶ試験がある（RC は文字列だけを取る関数で、分類と管理形の生成の中でもこの下で呼ばれる）。W の中に作らない: WR 06a、MP・WM・SW 29c、WM 19d、CL 18b（依頼元 P と W を含む配置の木） |
| I3 permissions だけ・同じ directory の一時 file からの置換・読み直し | WM 19a・19b・19d（useG1Credits の各値）・21a・21b・22a・22b。SW 20a（useG1Credits の各値）・21a・21b・22a・22b。書く先は settings.json の置換だけ: 29c |
| I4 書込範囲は1つの linked root・corpus と E と G の deny・値は字種 S | MP 14・15・29a、RC 11〜13・13d、CL 17b・17j、WM・SW 29a |
| I7 時刻・worktree の追加だけでは止めない | WR 01b、CL 18c、BR 24h（SW・WM は分類に従う） |
| I8 記録は設定を変えない | RB 26c。照合も書かない（葉 CP の inspect の「書込をせず」）: BR 24h |
| I1・I5・I6・I10 | run・lock・継続の印の順序で、この WU の関数には掛からない（1. の範囲外。WU-607-lock・WU-607-flow） |
| I9 | 2b の実装の形（9.） |

### (3) 試験が暗黙に置いている実行環境の前提

試験と支援 module が使う OS・file system・Python の機能（`tempfile`・symlink・置換・`pwd`・`git`・`unittest.TestCase.enterContext`・`sys.stdlib_module_names`・
非 ASCII の file 名）と、満たさないときの扱いは 6. の表（確かめる前提は J36）。前提の確認より先に失敗しうる import 時の評価は (H)、
収集時と実行時に読む agy_delegate の module と後続工程への引き継ぎは (9)。

### (4) 確定した判断と食い違う記述

`grep -rn "暫定\|未決\|owner 判断\|判断待ち\|stop"` を `tests/agy_delegate/`・この UT-TD・`test_design/TD-607-managed.toml` にかけ、現在の状態（4. の判断はすべて確定、
TestDesign は status ready で未決の owner 判断は無い）と食い違う記述が無いことを確かめた。残るヒットは、試験のコードの `addCleanup(... .stop)`・試験名の `does_not_stop`・
package 名 `karte_stop_once`、「TestDesign に未決の owner 判断は無い」という記述（9. と TestDesign の verification）、TestDesign の `stop_reason = ''`、この段落自身で、
どれも現在の状態と食い違わない。

### (5) 入力と理由

表の短い名前は `settings_global_` の後ろの部分。project・shared・baseline の理由は正式名で記す。列「理由」はその入力と処理段階で認める集合全体。空集合は成功。他の理由は認めない。
CP の「複数に当たれば全部」は、入力と比較先の両方が決まる 17d・17e・18a・24d・20f でも検査する。
印「作り手の判断」は、葉 CP の文言で一意に決まらず、4. の J3・J11・J13・J23・J32〜J35・J37〜J39 で試験の作り手が決めた読み（FBK-20261208-ロック待ちの細部は実装で決める の当てはめ）。

| TC と入力 | 理由 | 葉 CP の定義と照合した結果 |
|---|---|---|
| 16a〜c・18c・20a〜b・20d・22b。W、別の P、不在 P の完全形。並び・重複・空 ask の省略（22b は置換後の読み直しに3種類の差を併用、20b は元の形と個別の差も試す）、時刻と worktree の追加、useG1Credits の各値 | ∅ | 「群ごとの規則の集合」「省略された群は空」、I7。不在 P も run ごとの切替の定義に含む。useG1Credits は permissions の外 |
| 16d・20c。permissions キー欠落 | `unreadable_or_invalid`（作り手の判断、J11） | 「permissions が object でない」に欠落を含むかは葉 CP で一意に決まらず、含むと読んだ（J11）。読めた bytes の hash は返す。比較先も空でない ask もない |
| 16d・20c。空 object、または全群を空 list で明示 | `unrecognized`（作り手の判断、J11） | object なので `unreadable_or_invalid` に当たらない。省略時も明示時も群の集合は空。対象 N を決められず、その command や deny の欠落は判定しない（J11） |
| 17a・20c・20f。設定の ask に規則を追加 | `ask_present` | 「ask が空でない」。W の allow と deny は完全形 |
| 17b・20e・20f。W の完全形に `read_file(N/x)` または `write_file(N/x)` を追加 | `allow_too_broad` | 「read と write の対象が複数ある」。両方に共通する N は W。W の command と deny は揃い、他の理由は当たらない（J24） |
| 17b・20f。別の linked root を read/write 両方に追加、または W の read と別 root の write | `allow_too_broad` | 「read と write の対象が複数ある」。共通の比較先が複数、または0のため command と deny には理由を足さない（作り手の判断、J11） |
| 17b・20f。本体・本体の子・別 worktree を内側に持つ repository の外の directory・別 worktree を内包する linked root を対象にした完全形 | `allow_too_broad` | 「依頼元の条件を満たさない既存の directory」。入力の N 用に command と deny が揃う。別の N を比較先にしない（J11） |
| 17c・20c・20f。W または P の command に余分、欠落、置換。W の2規則を別の依頼元の N の2規則に替える | `command_not_read_only` | 「command の規則が管理形の2規則と一致しない」。管理形の2規則は read と write の対象 N から作るので、別の N の規則は一致しない。対象と deny は揃う |
| 17d・20f。corpus の deny だけを除く | `corpus_deny_missing` | 「対象の doc-system-v2/nodes の deny が無い」。E と G は揃う |
| 17d・20f。W の corpus の deny を別の依頼元の N の corpus の deny に替える | `corpus_deny_missing`・`unrecognized` | 対象 N の corpus の deny が無い。替えた deny は W の管理形に無い規則で、上の分類に当たらない差（J12 の依頼元の外の deny）。「複数に当たれば全部」 |
| 17d・20f。deny 群自体を省く | `corpus_deny_missing`・`execution_deny_missing`・`instruction_deny_missing` | 「省略された群は空」。完全な allow が指す W について3種類とも無い |
| 17e・20f。E の各要素または G の各要素の deny を1つずつ除く | `execution_deny_missing` または `instruction_deny_missing` | 「対象の実行面 E のいずれかの deny が無い」または「対象の指示文 G のいずれかの deny が無い」。除いた種類だけ |
| 17e・20f。E の各要素または G の各要素の deny を1つずつ、別の依頼元の N の同じ要素の deny に替える | 替えた種類の `execution_deny_missing` または `instruction_deny_missing` と `unrecognized` | 対象 N のその要素の deny が無い。替えた deny は上の分類に当たらない差（J12）。「複数に当たれば全部」 |
| 17f・20f。余分な deny（外・別 path・不正な構文）・未知の群 | `unrecognized` | 「上の分類に当たらない差（未知の群・規則）」。必要な規則は揃う |
| 17f・20f。allow 群の省略、W の read_file か write_file の片方の欠落 | `unrecognized`（作り手の判断、J11） | read と write に共通する N が無く比較先が決まらないので、command と deny の理由を足さない（J11 の (2)）。対象は複数でなく、既存の不適格な directory でもないので `allow_too_broad` に当たらない。「上の分類に当たらない差」 |
| 17g・20c・24e。global の不在・directory・symlink、壊れた構文・UTF-8、値の異なる重複 key と同じ値の重複 key、トップレベルが非 object（配列・文字列・整数・真偽値・null） | `unreadable_or_invalid` | 「global を読めない、JSON でない、permissions が object でない」。トップレベルが object でなければ permissions object を持たず、重複 key は既存の strict JSON 読取が拒む（J21・J22） |
| 17g・20c。permissions が配列・文字列・null・整数・真偽値 | `unreadable_or_invalid` | これらの値は「permissions が object でない」。書込（19d）はこの global を断らずに W の管理形を書き、baseline（24g）は permissions を除いて比べる（J13・J33） |
| 17h・20e。read_url・execute_url・mcp・unsandboxed の6例を追加 | `unrecognized` | 「未知の群・規則」。read_file・write_file の対象は W だけで、command と deny は揃い、ask は空。`allow_too_broad` の定義には当たらない |
| 17i・20c。allow が list でない（文字列・object・null・整数・真偽値、W の allow の規則を鍵にした object） | `unrecognized`（作り手の判断、J23） | permissions 自体は object。入力から read/write の対象や command を規則の集合として求めない。型違いに付ける理由は葉 CP で一意に決まらず、未知の差と読んだ（J23） |
| 17i・20c。ask が list でない（偽と読める空文字列・空 object・null・0・false と、真と読める値の両方） | `unrecognized`（作り手の判断、J23） | 「ask が空でない」を規則 list に限る。型違いの値を Python の真偽値として読んだ結果と、規則の空・非空の関係は葉 CP で一意に決まらず、規則の list に限る読みを採った（J23） |
| 17i・20c。deny が list でない（短い文字列・object 等、W の deny の規則を鍵にした object） | `unrecognized`（作り手の判断、J23） | 「省略された群は空」は、値がある型違いには適用できない。欠落の3理由を足すかは葉 CP の文言で一意に決まらず、足さない読みを採った（J23）。`allow_too_broad` の定義には当たらない |
| 17i・20c。allow・ask・deny の list に文字列でない要素を1つ足す | `unrecognized`（作り手の判断、J39） | 規則の集合を得られない。残りは W の管理形なので、不正な要素を捨てて受理する実装を検出できる |
| 17j・20c。別 distro、`..`、S の外の文字を持つ distro、空の distro、`WSL_DISTRO_NAME` の欠落 | `unrecognized`（作り手の判断、J23・J37） | 実在する比較先を、現 distro の正規な N から束縛できない。別表記を正規化して「既存の directory」と扱うかは葉 CP で一意に決まらず、扱わない読みを採った（J23）。欠落は空と同じ（J37） |
| 17j・20c。祖先・中間・root が S の外の文字を持つ既存 P | `allow_too_broad`（作り手の判断、J23） | I4 の値を作れない「依頼元の条件を満たさない既存の directory」。command 生成が N を拒んだ場合は正常 W の command を置き、P の比較先が不適格な段階で止まることを確かめる（J23） |
| 17j・20c。S の外の文字を持つ存在しない P（祖先・中間・root の各位置） | `unrecognized` | 既存でないので `allow_too_broad` の定義（既存の directory）に当たらない。I4 の値を作れず管理形でもないので、「上の分類に当たらない差」（J23 の (2) と同じ読み） |
| 18a・20f。有効な W で ask を追加し corpus・E・G の deny を1つずつ除く | `ask_present`・`corpus_deny_missing`・`execution_deny_missing`・`instruction_deny_missing` | 「複数に当たれば全部」。4理由の各定義に当たる。18a・20f が4理由を照合する。18b は正常・不正な JSON で書かないことを検査する |
| 19a〜b。既存の permissions を置換、欠落・空 object・明示的に空の3群を含む | ∅ | I3 と setup apply 用 interface。global の他メンバを保って permissions を書く。事前の分類に従う 20c と処理段階が違う |
| 19d。permissions の欠落・空 object・全群が空・object でない値・群が list でない・文字列でない要素・余分な allow（22a・24g と同じ種類の入力。数と元にする form は 4b(8)）と useG1Credits の各値 | ∅（作り手の判断、J13） | setup apply の失敗の列挙は permissions の形を含まず、I3 は permissions だけを書き換える。setup apply は run が分類で止まった global を回復する手段（J13） |
| 19c・26b。上の読めない・解釈できない global、26b は安全でない書込先も | 19c は `unreadable_or_invalid` か `ValueError`、26b は `ValueError` | global の JSON object が得られない入力には CP の `unreadable_or_invalid` が当たる。書込・記録の公開境界の例外は 2. と J13・J31。元を保つ |
| 21a〜b。書込と切替の置換成功・OS の置換呼出し失敗 | 成功は ∅、失敗は `OSError` または `ValueError`（作り手の判断、J13） | I3 の置換。書いた後の読み直しには進んでいない。葉 CP は失敗時の返し方をここでは特定しておらず、例外で返す読みを採った（J13） |
| 22a。置換成功後に上の不正 global、permissions の形（欠落・空 object・全群が空・非 object・非 list の群・文字列でない要素・余分な allow。W の管理形から作る60件）、別の P・存在しない P の完全な管理形、17a〜17f・18a の全入力（別の N の command と deny を含む）を観測 | `write_unverified` | 「書いた後の読み直しが W の管理形と違う」。別の P の完全形では permissions だけを替えるため、W と write_root を比べるかを観測できる。事前読取の理由や分類の理由はこの段階の返却理由にしない。元に自動で戻さない |
| 24a〜b・24f・26a。baseline 一致、permissions の変更・欠落・空、鍵の順（入れ子を含む）と空白・厳密な false と欠落の両方向。26a は他メンバ変更後に再記録 | ∅（26a の再記録前は `other_members_changed`） | baseline は「global の JSON object から permissions を除き、useG1Credits が厳密な false のときは欠落と同じ」。管理形かどうかで比較しない |
| 24c・24f。permissions 以外の値・入れ子の値・追加・削除、`true`・`0`・文字列・null への変更 | `other_members_changed` | 「global の permissions 以外が baseline と違う」。project/shared と baseline は有効 |
| 24d。project・shared それぞれの追加・削除・同じ長さで bytes が違う変更（層ごとに記録し直す）。最後に global の他メンバと両層を同時に変える | 変えた層の `settings_project_layer_changed` か `settings_shared_layer_changed`。同時の変更は `other_members_changed` と両層の理由 | 各層の「有無か SHA-256 が baseline と違う」。「複数に当たれば全部」 |
| 24e。読めない global、構文・UTF-8・重複 key・トップレベルの型の違反 | `unreadable_or_invalid` | 有効な baseline を記録してから、global だけを読めない・解釈できない20件に替える。20件は 17g・19c・20c・22a・26b と同じ生成関数（`invalid_global_cases`）で作る同じ種類の入力で、24e・26b は baseline の global から、17g・19c・20c・22a は W の管理形の global から作る（4b(8)）。理由は global の読取・解釈の失敗。baseline の bytes は不変（J31） |
| 24g。permissions の欠落・空 object・全群が空・object でない値・群が list でない・文字列でない要素・余分な allow の global（baseline の form から作る59件。4b(8)）を記録し、正しい global と入れ替えて照合（両方向） | 記録は成功、照合は ∅（作り手の判断、J33） | `global_other_sha256` は permissions を除いた fingerprint。run は分類で型違いを拒む（J33・J39） |
| 24h。記録の時刻を2000年へ戻し、時計を2100年へ進める | ∅ | I7（時刻の経過だけでは止めない）。照合は baseline・設定・home を書かない（inspect の「書込をせず」） |
| 24i。project・shared の非 JSON の bytes・空 file を記録、記録後の空白だけの違い（層ごと） | 記録は bytes の SHA-256、照合は ∅。空白の違いはその層の `settings_project_layer_changed` か `settings_shared_layer_changed`（作り手の判断、J35） | baseline は「有無と SHA-256」で、一般 schema を推測しない |
| 24j・26d。project・shared が directory・symlink（symlink の先は記録と同じ bytes） | 照合はその層の理由だけ、記録は `ValueError` で既存の記録を保つ（作り手の判断、J35） | 読めない層は SHA-256 を求められず記録と同じと示せない。既存の `read_settings_bytes` は通常 file 以外と symlink を拒否する |
| 25a〜c。baseline の不在・壊れた内容（必須鍵の欠落・型・SHA-256 の形、exists と sha256 の食い違い）・安全条件違反 | `settings_baseline_missing` | 「baseline が無いか壊れている」。25b は正常な記録の欄を一つずつ変え、同じ設定 file と照合する。層の欄は、両層が実在する記録と両層が不在の記録の両方で変える。exists と sha256 の食い違いは各層の実在・不在に対応する J14 の形の違反（J16・J38） |
| 01a〜d・02a〜c・03a〜c・04a〜b。linked、本体、通常 directory、内包 | 有効 linked は ∅。本体は `workspace_is_main_worktree`、root 以外は `workspace_not_linked_worktree`、内包は `workspace_contains_other_worktree`。該当するものをすべて返す | CP の3定義に一致。01b の path の文字列が W で始まる兄弟は W の内側ではない。01c の実 git の本体は linked root を内包しているので2理由。03c の不正な .git（別の接頭辞・半角空白の欠落・大文字）と symlink は root でない理由だけ。02b は入力された理由に対応する案内を比較する |
| 05a〜b・15b〜c・29a〜b。前提外・依頼元の条件を満たさない W、N を作れない distro | `ValueError`（作り手の判断、J3・J32） | 05b の .git は linked root の形で、I4 の値を生成できない。3種類の配置の理由を任意に返して通る期待を取り除いた（J3）。15b〜c・29a〜b は管理形の生成・書込・切替の入力の誤りで、何も書かない（J32） |
| 13d。N として正しくない native | `ValueError`（作り手の判断、J34） | I4 の値は字種 S だけで、対象は W の中の絶対パスだけ |
| 06・07〜15a・23・26c・29c と支援の自己検査 | 理由の集合を求めない | 副作用、定数、規則と管理形の生成、baseline の配置・記録、支援の判定を検査する。06a・18b・29c は配置の木の不変を確かめる |

### (6) 字種 S

| 試験・支援 | 確かめた入力と位置 |
|---|---|
| 05b・15b・29a。 `worktree_layouts.linked_worktrees_outside_s` | 1文字だけ不正な linked worktree を祖先・中間・root の3位置で作る。各位置205文字（05b・15b は615ケース、29a は615ケースを3関数で1845サブケース）。他の前提違反は 05a・15b・29a で個別に確認する |
| 17j・20c。 `permission_reason_cases.invalid_requester_cases` | 上と同じ615件を native の read/write・deny に反映。別 distro 2件と `..` 2件も確認。S の外の文字を持つ存在しない P を、既存の P と同じ祖先・中間・root の3位置で615件。空の1件と S の外の205件は、環境変数と N の同じ位置に反映する形（単なる別 distro 拒否との区別）と、正常な管理形のまま `WSL_DISTRO_NAME` だけを変える形の両方（各206件） |
| 15c・29b（欠落は 17j・20c も）。 `distro_environment`・`without_distro_environment` と `unsafe_distributions` | 変数の欠落（15c・29b は `ValueError`、17j・20c は J37 で `unrecognized`）と、空の distro と、不正な文字が distro 要素にある205件。05b は WSL の `Path` だけを取るため distro の値は持たない。現行の `agy_delegate/native_paths.py` の `native_workspace_path` は distro に `[A-Za-z0-9_.-]+` を使う。I4 の S より狭い部分まで広げる期待は置かない |
| 12c。 `outside_s_cases.outside_s_characters` と `command_rule_case` | 一覧・検索とも N の直後と1階層深い P の中間・末尾を確認する。検索語 T の不正な1文字と空も確認。検索の P の末尾の `*`・`?` は11cで許可し、12cではそれ以外の203文字を各末尾で拒む。N 自体の字種は13d、固定のホスト名・distro・path 要素の `.` をそれぞれ別の1文字に替えると一覧にも検索にも一致しないことは13cで確認する。N の distro より下の要素を1つだけ字種 S の中の別名にした path、最後の1文字だけを字種 S の中の別の文字にした path、N の親は12dで試す |
| 13d。 `outside_s_cases.outside_s_characters` | `read_only_command_rules` に渡す N を `/` で分けた添字3〜6（distro と path の3要素）の各位置を S の外の205文字で置き換え、同じ各文字で `//wsl.localhost/a{char}b/tmp/x` も作る。205×5＝1025件。`.`・`..`・空の distro・path の無い N・別の接頭辞・相対の固定7件も拒む（全1032件）。 |
| 11b〜c・12a〜b・12d〜f・13b〜c、14c・15a | S に入る空白・日本語・CJK 拡張 A などの許可、配置の接頭辞、全体一致・区切り・wildcard の位置、別の W と distro の束縛を照合した。baseline の path・home はコマンド値に使わない |

共有集合は ASCII の記号・制御文字と、U+2018〜U+201E・NBSP・U+2013〜U+2015・BOM・U+3000〜U+303F・U+FF01〜U+FF5E・拡張 B の3文字を含む。既存の `SAFE_PATH` が各文字を拒むことを確認して使う。参照実装で実行できたので代表選択は行っていない。
一時 directory の path 自体も字種 S の文字だけからなる前提を、6. の確認で確かめる（J36）。

### (7) RE2 と Python の差

`command_rule_case.py` の許可・拒否評価と 13a は、ともに `re2_fullmatch.py` の同じ字句検査・コンパイルを通る。 `re2_lexemes.py` の class・escape・繰り返しと、 `re2_fullmatch.py` のグループ・アンカー・回数の積を確認した。J7 の表が受理・拒否の根拠。28a は量指定の境界と誤り、28b は flag とグループ、28c は escape と class、28d は受理する規則の一致・不一致を確かめる。字句として意味を持たない class 内の `(?x)`、escape した `(?m)`、class 内の `$` も試した。

### (8) 共有入力と、それを使う試験

同じ生成関数の入力を複数の試験で使う。試験ごとに渡す form や引数が違うので、入力の種類は同じでも数と規則の鍵は違う。数は、現在の生成関数を各試験と同じ form・引数で
呼んで数えた値（作業ツリー外の `r43c/count_inputs.py` と出力 `r43c/input-counts.json`。試験ごとの subTest の数は `r43c/reference-counts.json`。commit しない）。

| 生成関数（file） | 作る入力 | 使う試験と、渡す form・引数・数 |
|---|---|---|
| `permissions_shape_documents(form, native)`（`permission_shape_cases.py`） | 欠落・空 object・全群が空の3件、permissions が object でない5件、`malformed_group_cases(form)` の全件、余分な allow の8件（別の操作6件と `read_file`・`write_file` の部分 path 2件。引数に native） | 19d: 別の P の管理形と別の P の N で60件（ほかに `useG1Credits` の6件で計66件）。22a: W の管理形と W の N で60件（168件の一部）。24g: baseline の form（`{"allow": ["read_file(x)"], "ask": [], "deny": []}`）と `C:/x` で59件 |
| `malformed_group_cases(form)`（`permission_reason_cases.py`） | 群ごとに、list でない値9件、群が空でなければその群の規則を鍵にした object 1件、文字列でない要素を1つ足した list 5件 | 17i・20c: W の管理形で44件（list でない29件のうち2件が W の allow・deny の規則を鍵にした object。文字列でない要素15件）。`permissions_shape_documents` の中では、19d・22a が同じ44件（19d の object の鍵は別の P の規則）、24g が43件（list でない28件。規則を鍵にした object は allow の `read_file(x)` の1件だけ） |
| `absent_or_empty_permissions()`（同） | 欠落・空 object・全群が空の3件 | 16d・19b・20c・24b、`permissions_shape_documents` の中 |
| `nonobject_permissions_documents()`（同） | permissions が配列・文字列・null・整数・真偽値の5件 | 17g・20c、`permissions_shape_documents` の中 |
| `other_allow_operations(native)`・`additional_file_targets(native)`（同） | 別の操作6件、`read_file(N/x)`・`write_file(N/x)` の2件 | 17h・20e（W の N）、17b（`additional_file_targets` を `reason_inputs` の中で W の N に）、`permissions_shape_documents` の中（19d は別の P の N、22a は W の N、24g は `C:/x`） |
| `invalid_requester_cases(main, base, workspace)`（同） | 別 distro 2件、`..` 2件、字種 S の外の文字を持つ既存の P 615件と存在しない P 615件（祖先・中間・root の各205件）、空か S の外の distro の206件を環境と N の両方に入れる形と環境だけに入れる形（412件）。計1646件 | 17j（ほかに `WSL_DISTRO_NAME` の欠落の1件で計1647件）・20c |
| `reason_inputs(main, base, workspace, other)`（`classification_reason_inputs.py`） | 17a 1件、17b 8件、17c 4件、17d 3件、17e 60件、17f 11件、18a 1件（計88件） | 17a〜17f・18a（枝番ごと）、20f（全88件）、22a（`permissions_shape_documents` と名前も bytes も同じ2件（17b の部分 path）を除く86件） |
| `invalid_global_cases(valid)`（`global_settings_cases.py`） | 不在・directory・symlink 3件、構文・UTF-8 2件、重複 key 10件、トップレベルの非 object 5件（計20件） | 17g・19c・20c・22a（W の管理形の global）、24e・26b（baseline の global） |
| `mismatched_readback_documents(...)`（`readback_cases.py`） | `invalid_global_cases` 20件、`permissions_shape_documents` 60件、別の P・存在しない P の完全な管理形2件、`reason_inputs` 86件（計168件） | 22a（書込と切替のそれぞれで168件、計336サブケース） |
| `credit_variants(document)`（`settings_fixtures.py`） | `useG1Credits` の欠落・false・true・0・"false"・null の6件 | 19d・20a |
| `linked_worktrees_outside_s(main, base, position)`（`worktree_layouts.py`） | 位置ごとに205件（祖先・中間・root で615件） | 05b・15b・29a、`invalid_requester_cases` の中 |
| `corrupt_baseline_cases`・`absent_layer_cases`（`baseline_corruptions.py`） | 25b の151件（(10)） | 25b |

### (9) 約束が依る file と後続工程

期待する挙動や数を、J1〜J40 の40件、6. の fixture 5項と前提9行、7. の結果と9. の引き継ぎを合わせた8件、2. の fixture との依存3項の計65件に分け、
それぞれが依る file・module、それを作成・変更しうる工程、引き継ぎの記載先を対応づけた。試験の公開名への参照は AST で、J が明示する試験の file は 4. と 3. で引いた。
収集時の依存は、Python 3.10.20 で試験と支援の56 module を import したときの `sys.modules`（読み込まれる agy_delegate の module は4件。(H)）。実行時の依存は、参照実装の一時コピーで
7つの公開 module を import した差（3.12.3 で13 module、3.10.20 で12 module。3.10.20 の切替試験は前提違反で止まり `managed_switch` を読み込まない）。
既存の依存6件は参照実装での観測値で、2b では実際に採用した経路を確認する。依存の測定の道具とログは作業ツリー外の `r40c/`（`audit_design.py`・`imports.py`・`observe_imports.py` と
`observed-py310.json`・`observed-py312.json`。commit しない。測った試験は現在の試験と同じ AST。8.）。
表の「managed」等は WU-607- の接尾辞。試験名と支援名は `tests/agy_delegate/` の file 名（拡張子 `.py`）。

| 約束 | 依る file・module | 作成・変更しうる工程 | 引き継ぎの記載先 |
|---|---|---|---|
| J1 公開名 | 2. の `managed_*.py` 7件、`managed_support` | managed 2b、flow・setup・docs の呼出し | 2.・9. |
| J2 収集方法 | `tests/agy_delegate/`、9. の両 workflow | managed 2b、後続2aの試験追加 | 9. と葉 CP の CI 観測 |
| J3 W の前提違反 | `managed_workspace`、`permission_paths`、`test_managed_workspace_preconditions` | managed 2b、flow の組込み | 2.・4.・9. |
| J4 登録先と複数理由 | `managed_workspace`、`worktree_layouts`、`test_managed_workspace_not_root`、`test_managed_workspace` | managed 2b、flow の組込み | 2.・3.・9. |
| J5 .git の種類と marker | `managed_workspace`、`test_managed_workspace_not_root` | managed 2b、flow の組込み | 2.・4.・9. |
| J6 案内 | `managed_workspace`、`test_managed_workspace`、`agy_delegate/cli.py` | managed 2b、flow の組込み | 2.・9. |
| J7 正規表現の評価 | `managed_commands`、`command_rule_case`、`re2_fullmatch`、`re2_lexemes`、`test_managed_commands`・`test_support_re2` | managed 2b、後続の試験・Python 版 | 4.・6.・9. |
| J8 wildcard と path 要素 | `managed_commands`、`test_managed_commands_rejected` | managed 2b、docs の一覧・用法 | 4.・9. と葉 CP の command |
| J9 許可コマンドの定数 | `managed_commands`、`test_managed_commands`、`agy_delegate/README.md` | managed 2b、docs | 2.・9. |
| J10 分類の属性と bytes の SHA-256 | `managed_classification`、`settings_file_read`、`test_managed_classification_unrecognized` | managed 2b、flow の inspect | 2.・9. |
| J11 欠落と比較先 | `managed_classification`、`managed_switch`、`permission_reason_cases`、`classification_reason_inputs`、`test_managed_classification`・`test_managed_classification_reasons`・`test_managed_switch` | managed 2b、flow の組込み | 2.・4.・9. |
| J12 deny と未知の差 | `managed_classification`、`managed_surfaces`、`classification_reason_inputs`、`test_managed_classification_reasons`・`test_managed_classification_unrecognized` | managed 2b、flow の組込み、docs の照合 | 3.・4.・9. |
| J13 事前読取・置換・読み直し | `managed_switch`、`managed_classification`、`settings_file_read`、`strict_json`、`test_managed_switch_write`、`test_managed_switch_replacement`、`test_managed_classification_unrecognized`・`test_managed_switch`・`test_managed_switch_reasons` | managed 2b、flow・setup | 2.・4b(1)・9. |
| J14 baseline の形と正規化 | `managed_baseline`、`native_paths`（参照側）、`test_managed_baseline_record`、`test_managed_baseline` | managed 2b、flow・setup の組込み | 2.・4b(1)・9. |
| J15 credits の対称な照合 | `managed_baseline`、`test_managed_baseline`、`settings_fixtures` | managed 2b、flow・setup | 4.・4b(5)・9. |
| J16 安全でない baseline | `managed_baseline`、`cohort_paths`、`cohort_private_io` とその依存、`test_managed_baseline_unsafe` | managed 2b の流用、flow の校正経路削除 | 4.・9. とルート CP の残す検査 |
| J17 passwd home | `managed_baseline`、`cohort_paths`、`private_home`、`test_managed_baseline_record` | managed 2b、setup 2a の再利用 | 2.・6.・9. |
| J18 閉包計算の不明な形 | `test_managed_surfaces`、`test_support_hook_closure`、`python_reach`、`managed_surfaces`、hook・gate の起動口 | managed 2b の定数、起動口を変える後続工程 | 09a・09b の検査。起動口からの経路は 9. |
| J19 shell と Python の起動 | `hook_launch_forms`、`launch_mentions`、`python_launches`、`test_support_hook_closure`・`test_support_closure_undecided_forms`、`.claude/hooks/install_pkgs/install_pkgs.sh` | 起動口・閉包を変える後続工程 | 09b の検査。起動口からの経路は 9. |
| J20 TD の置き場 | `test_design/TD-607-managed.toml`、`issue_envelope/schema.py`・`issue_envelope/README.md` | 後続2a の TD | 4. と envelope の配置 |
| J21 UTF-8 と重複 | `strict_json`、`managed_classification`・`managed_switch`・`managed_baseline`、`global_settings_cases`、`test_managed_baseline`・`test_managed_baseline_record`・`test_managed_classification_unrecognized`・`test_managed_switch`・`test_managed_switch_replacement`・`test_managed_switch_write` | managed 2b、flow・setup の読取 | 4.・4b(1)・9. |
| J22 非通常 file の読取 | `settings_file_read`、`managed_classification`、`global_settings_cases`、`test_managed_classification_unrecognized` | managed 2b、flow・setup の読取 | 4.・9.（書込と baseline は J31） |
| J23 群と N の不正 | `managed_classification`、`managed_switch`、`permission_reason_cases`、`test_managed_classification_unrecognized`・`test_managed_switch` | managed 2b、flow の組込み | 4.・4b(5)・9. |
| J24 部分 path の追加 | `managed_classification`、`managed_switch`、`permission_reason_cases`、`classification_reason_inputs`、`test_managed_classification_reasons`・`test_managed_switch` | managed 2b、flow の組込み | 4.・4b(5)・9. |
| J25 別操作の書式 | `agy_delegate/settings_decoders.py` の RULE（書式の根拠）、`managed_classification`、`managed_switch`、`permission_reason_cases` | managed 2b、flow の読取経路改訂 | 4.・4b(5) の入力と理由 |
| J26・J41 shell の前置きと辿れない書き方、hook の置き場に出る名前 | `shell_prefixes`、`hook_launch_forms`、`launch_mentions`、`hook_directory_mentions`、`test_support_hook_closure`・`test_support_closure_undecided_forms`、hook・gate の起動口、`test_managed_surfaces`・`test_managed_surface_mentions` | 起動口・閉包を変える後続工程、hook の置き場の file を変える変更 | 09b と 37a の検査。起動口からの経路は 9. |
| J27 字種と検査位置 | `outside_s_cases`、`worktree_layouts`、`permission_rules`、`managed_workspace`・`managed_permissions`・`managed_commands`・`managed_classification`・`managed_switch`、`test_managed_classification_unrecognized`・`test_managed_commands`・`test_managed_commands_rejected`・`test_managed_permissions`・`test_managed_requester_inputs`・`test_managed_switch`・`test_managed_workspace_preconditions` | managed 2b、flow・setup の組込み、後続の試験 | 4b(6)・6.・9. |
| J28 区切りと option 位置 | `managed_commands`、`command_rule_case`、`test_managed_commands_rejected` | managed 2b、docs の用法 | 4.・9. と葉 CP の command |
| J29 支援の自己検査 | `test_support_hook_closure`・`test_support_isolation`・`test_support_re2`、両 workflow、`issue_envelope/schema.py` | 後続2a、managed 2b の CI 観測 | 7.・9. |
| J30 module の行数 | `tests/agy_delegate/` 全56 file、`managed_*.py` 7件 | managed 2b、後続2a・2b の file 追加 | 9.・10. |
| J31 各段階の読取失敗 | `managed_switch`、`managed_baseline`、`settings_file_read`・`strict_json`、`global_settings_cases`、`test_managed_baseline`・`test_managed_baseline_record`・`test_managed_switch`・`test_managed_switch_replacement`・`test_managed_switch_write` | managed 2b、flow・setup の組込み | 2.・4b(5)・9. |
| J32 W の拒否と書かない条件 | `managed_workspace`・`managed_permissions`・`managed_switch`、`test_managed_requester_inputs`、`test_managed_switch` | managed 2b、flow・setup の事前検査 | 2.・9. |
| J33 permissions を除く baseline | `managed_baseline`、`permission_shape_cases`、`test_managed_baseline_inputs`、`test_managed_classification_unrecognized` | managed 2b、flow・setup の組込み | 2.・4b(1)・9. |
| J34 不正な native の拒否 | `managed_commands`、`permission_rules`、`test_managed_commands`、`permission_reason_cases` | managed 2b、flow の組込み | 2.・4b(6)・9. |
| J35 project/shared は bytes | `managed_baseline`、`settings_file_read`、`test_managed_baseline_inputs` | managed 2b、setup と flow | 2.・4b(5)・9. |
| J36 前提違反の案内 | `environment_preconditions`、`workspace_case`・`classification_case`・`switch_case`・`test_managed_permissions`、`working_directory`、`permission_rules` | managed 2b、後続の試験と実装 | J40 と 9. の版の条件 |
| J37 distro の欠落 | `native_paths.py`、`managed_classification`、`managed_switch`、`settings_fixtures`、`test_managed_classification_unrecognized`・`test_managed_switch`、`test_managed_permissions`・`test_managed_requester_inputs` | managed 2b、flow の組込み | 2.・4.・9. |
| J38 baseline の必須鍵と時刻 | `managed_baseline`、`baseline_corruptions`、`test_managed_baseline_record`・`test_managed_baseline_inputs`、`test_managed_baseline_unsafe` | managed 2b、flow・setup の組込み | 4.・9. |
| J39 群の要素の型 | `managed_classification`・`managed_switch`・`managed_baseline`、`permission_reason_cases`、`permission_shape_cases`、`test_managed_baseline_inputs`・`test_managed_classification_unrecognized`・`test_managed_switch`・`test_managed_switch_replacement`・`test_managed_switch_write` | managed 2b、flow・setup の組込み | 4.・4b(1)・9. |
| J40 収集時の Python 版 | 試験と支援、その先頭の import から収集時に読まれる agy_delegate の module | managed 2b の `cohort_paths` 流用、後続 WU の試験と依存の改訂 | J40・6.・9. |
| 6. fixture の配置 | `worktree_layouts`・`workspace_case`・`managed_support` | managed 2b、flow・setup 2a の再利用 | 2.・6.・9. |
| 6. fixture の distro | `settings_fixtures`・`native_paths`、生成・分類・切替を担う新規 module | managed 2b、flow・setup 2a の再利用 | J32・J37、6.・9. |
| 6. fixture の global と期待の管理形 | `settings_fixtures`・`command_rule_case`・`test_managed_surfaces`・`test_managed_permissions`、`managed_commands`・`managed_surfaces` | managed 2b、flow・setup 2a の再利用、docs の一覧照合 | 2.・6.・9.（期待の組立てに使う定数は 6.） |
| 6. fixture の一時 home | `private_home`・`baseline_case`、`cohort_paths.py`・`image_source.py`・`managed_baseline` | managed 2b の流用、flow・setup 2a の再利用 | 2.・6.・9.（外す検査の範囲は 6.） |
| 6. fixture の時刻 | `test_managed_classification`・`test_managed_baseline_inputs`、`managed_classification`・`managed_baseline` | managed 2b、flow 2a・2b で I7 を確認 | TD 18・24、6. と葉 CP I7 |
| 6. TMPDIR の字種 | `environment_preconditions`・`outside_s_cases`、`permission_rules.py`、両 workflow | managed 2b、後続の試験・CI 環境 | J27・J36、6.・9. |
| 6. file 名の UTF-8 | `environment_preconditions`・`outside_s_cases`・`worktree_layouts`、両 workflow | 後続の fixture・CI 環境 | J36、6.・9. |
| 6. Python の版 | `environment_preconditions`・`test_managed_permissions`・`working_directory`、両 workflow、J40 の収集時に読まれる module と実行時の依存 | managed 2b、後続の試験・依存・CI 環境 | J40・9. |
| 6. symlink の作成 | `global_settings_cases`、03c・05a・15b・17g・19c・20c・22a・24e・24j/26d・25c・26b・29a の fixture、`cohort_paths.py`・`image_source.py` | managed 2b、flow・setup 2a の再利用、実行環境 | 2.・6.・9. |
| 6. 置換時の inode | `test_managed_switch_replacement`・`switch_case`、`managed_switch` | managed 2b、flow・setup が呼ぶ置換 | 2.・6.・9. |
| 6. 実行 UID | `private_home`・`global_settings_cases`、`cohort_paths.py`・`cohort_private_io.py` | managed 2b の流用、flow・setup の一時 home の再利用 | 2.・6.・9. |
| 6. 実 git | `worktree_layouts`・`test_managed_workspace`、両 workflow | 後続の fixture・CI 環境 | 6.（01c が対象） |
| 6. POSIX の API | `private_home`・`managed_support`、`cohort_paths.py`・`cohort_private_io.py`、両 workflow | managed 2b、flow・setup の隔離支援の再利用、CI 環境 | 2.・6.・9. |
| 6. 環境変数の隔離 | `settings_fixtures`・`private_home`、`native_paths.py`・`cohort_paths.py` | managed 2b、flow・setup の生成・一時 home の再利用 | J17・J37、2.・6.・9. |
| 7. 結果の Red と証拠 | `managed_support`、19 TC、個別 Red ログ、TestDesign | managed 2b の Green 化、後続2a の Red | 7.・9. |
| 7. 結果の専用・全体・支援の件数 | 全56 file、両 workflow、`tests/conflict_repair/test_verification_check.py` | managed 2b の CI 観測、後続2a で試験増加 | 7.・9.（CI では同じ OID の件数を照合する） |
| 7. 結果の版ごとの失敗（実行時の依存） | 公開の `managed_*.py` 7件と、参照側が読む `cohort_private_io.py`・`cohort_fields.py`・`native_paths.py`・`permission_paths.py`・`settings_file_read.py`・`strict_json.py` | managed 2b で作成・流用、flow・setup に組込み | 9.（3.10 でも到達する import と、版の確認後の import） |
| 7. 結果の検査と SHA-256 | `maintainability_lint`、`time_fixture_lint`、TestDesign、19 TC とログ | managed 2b、後続2a の結果 | 7. |
| 9. managed の実装、CP の理由と型 | 2. の7 module、`managed_support`、`baseline_case`、`private_home` | managed 2b | 2.・4.・9. |
| 9. flow の組込みと IT | `runner.py`・`runtime.py`・`cli.py`、2. の公開名、`cohort_paths.py`・`cohort_private_io.py`、共有の試験支援 | flow 2a・2b とその前の承認済み削除 | 1.・9. とルート CP の改訂・削除一覧 |
| 9. setup の検査順・書込先 | `managed_workspace`・`managed_switch`・`managed_baseline`、`baseline_case` と `private_home`、setup の CLI | setup 2a・2b | 2.・9. |
| 9. docs の一覧と CI の観測 | `managed_surfaces`・`managed_commands`、`agy_delegate/README.md`、両 workflow | docs 2a・2b、managed 2b の独立レビュー、必要なら葉 CP が指定する後続 2b の独立レビュー | 9. と葉 CP の operational_verification |
| 2. passwd と directory 検査の引き方 | `private_home`・`baseline_case`・`test_support_isolation`、`cohort_paths.py`・`managed_baseline` | managed 2b、setup 2a の書き先確認 | 2.・9. |
| 2. 子プロセスの検査範囲 | `managed_support`・`test_support_isolation` と、検査対象を読み込む7つの新規 module とその依存 | managed 2b、flow・setup の呼出し・隔離支援の再利用 | 2.・9. |
| 2. 置換 API の引き方 | `test_managed_switch_replacement`・`switch_case`、`managed_switch` | managed 2b、flow・setup の書込・切替の呼出し | 2.・9. |

ルート CP の削除15件と、収集時の4件・参照側の既存6件に重複は無い（対象になる 2b の実物は 2b で確かめる）。J18・J19・J26 は起動口や import の変更を 09a・09b で検査でき、
9. の E の引き継ぎに、定数と README の照合に加えて閉包の入力が変わる経路を書いた。

### (10) 入力の型と件数

試験から fixture へたどり、JSON の原 bytes・file の状態と、読めた値の `type` を数えた（`bool` と `int` は別に数え、欠落と `None` も区別した）。構文・UTF-8・重複・file 種別を先に分け、
object になった値は鍵の有無・欄の型・文字列の形・欄どうしの条件に分けた。検査の期待は、分類・切替前の読取・書込前の読取・置換後の読み直し・baseline の記録または照合で、
各 TC が求める理由・例外・成功を読み合わせた。数は現在の試験の生成関数から数えた値（作業ツリー外の `r43c/classify_inputs.py` と出力 `r43c/fixture-counts.log`、
`r43c/input-counts.json`。commit しない）。

- 25b の151入力。うち `global_other_sha256` は欠落1件、文字列以外7件、文字列の形6件。文字列以外7件は整数2・真偽値2・null・配列・object。
  空文字列は文字列の形の6件に含まれる。実在と不在の層で `exists` の型違いは計28件。層の `sha256` は、実在なら文字列以外の型12件と文字列の形12件、不在なら null の要件で24件を拒む。
  実在の null と不在の正しい64桁の4件は、片方の欄だけを変える両向きの食い違い。protocol の型違いは6件。整数の `2` は別版1件。
- 読めない global の20入力は、不在・directory・symlink が3件、構文と UTF-8 が2件、重複が10件、非 object が5件。baseline の最上位も非 object は5件。
  数値の入力はいずれも整数で、JSON number の代表。読めない global は、分類（17g）・事前の読取（19c・20c）・置換後の読み直し（22a）・baseline の照合（24e）と記録（26b）で使う。
- permissions の形の入力（`permissions_shape_documents`）は、渡す form で数が変わる（(8)）。管理形を渡す 19d・22a では60件で、非 object は5件、群が list でないのは29件、
  list の要素の型違いは15件、残る11件は欠落1件、空の object または全群が空の2件、余分な規則8件。baseline の form を渡す 24g は59件で、群が list でないのは28件（他の数は同じ）。
- `useG1Credits` の6入力は欠落・bool 2件・int・str・NoneType。切替の 20a は切替後に分類して形を確かめる。

### (G) 組合せの入力を述語の族の変異で数えた方法と結果

組合せの入力（記録や設定のある欄の違反を、別の欄の状態と組み合わせた入力）が観測する違いが1つだけかを、述語の族の変異で機械的に数えた。
対象は、結果が1つの理由か例外に畳まれ、欄どうしを照合する判定: baseline の読取（25b）、permissions・群・要素の形（16d・17g・17i・20c・22a）、
環境の distro と N の distro・`..`・依頼元 P の字種（17j・20c）、`.git` の marker と前提（03c・05a）、コマンドの規則（12a〜12f。許可の 11a〜11c も流し、どの変異も許可を狭めないことを確かめた）。
参照実装の判定を原子的な述語に分け、述語ごとに、外すか値の読み方を変える変異を137件作った（真偽値として読む・`is True`・`== True`・`"true"`/`"false"` を許す・`int` として読む・
偽なら空とみなす・object の鍵を列として読む・文字列に変える・別の理由で断る・欠けた鍵を既定値で補う・root 名だけを検査する・前方一致や祖先を許す 等）。
実際の試験を subTest ごとの結果つきで流し、(1) 名前から族に写せる入力（5,942件のうち5,596件）が、名前の族の変異の少なくとも1つで結果が変わるか、
(2) 各変異が、自分の族の入力で検出されるか、を数えた。道具と結果は作業ツリー外の `r39c/`（`g_matrix.py`・`g_run.py`・`g_analyze.py`、出力 `g-final-analysis.txt`。commit しない）で、
測った試験は現在の試験と docstring・コメントを除いて同じ AST（8.）。

- 137変異のうち132件を検出し、検出した132件はすべて自分の族の入力でも検出した。検出しない5件は、単独の違反の入力ではどれでも結果が参照実装と同じになる等価な変異である。
  allow が list でないとき空か1要素の list とみなす3件は、read と write に共通する N が無いので J11 の `unrecognized` になる。allow・deny の文字列でない要素を `str()` で
  文字列にする2件は、JSON の文字列でない値から管理形の規則は作れず、未知の規則の `unrecognized` になる。どれも管理形と分類しない。
- (1) で名前の族の変異で結果が変わらない入力は16件で、22a の読み直しの allow・deny が list でない入力（`'x'`・`{}`・`{'rules': []}`・`''` を書込と切替で）である。
  22a は W の管理形でなければ一律に `write_unverified` なので、どの読み方でも W の管理形にならないこれらは 22a では違いを観測しない。17i・20c の同じ種類の入力では、
  別の理由で断る読み（M70 と同じ種類）で検出される。22a で読み方の違いを観測するのは、鍵の列として読むと W の管理形になる object と、文字列でない要素を捨てると W の管理形になる入力。
- 族に写さなかった346件は、許可の入力（11a〜11c の46件）、読めない global（構文・符号化・重複 key・トップレベルの型・不在・directory・symlink。17g・20c・22a）と分類の理由の入力（22a）、
  安全でない baseline の置き場（25c）、壊れた JSON（25b の1件）、空の permissions（16d）。どれも1つの欄の違反か受理の確認で、M56〜M58・M87・M91・M152・M160 などで個別に測る（8.）。
- 各族の変異が自分の族の入力で検出されるのは、次の入力による。25b は層の違反（非 object・鍵の欠落・余分・重複・exists の型・sha256 の型と形）を、両層が実在する記録と
  両層が不在の記録の両方に入れ、exists の型に `"false"` を、SHA-256 の3欄の違反に偽と読める空文字列・0・false を含める（`baseline_corruptions.py`。exists を `is True` で読む M163、
  不在の層の sha256 を `if entry["sha256"]:` で判定する M164 など）。群の形には規則を鍵にした object を含める（`malformed_group_cases`。鍵を規則の列として読む M169・M170）。
  存在しない P の字種の違反は、既存の P と同じ祖先・中間・root の3位置に置く（`invalid_requester_cases`。root 名だけを検査する M171）。12d は、最後の1文字だけが違う同じ長さの兄弟と
  N の親を含める（M172・M173）。

### (H) import 時に評価される式と Python の版

試験と支援の全56 module（`working_directory.py` を含む）について、import 時に評価される式（module の最上位・class の本体と基底・関数の decorator・既定値・注釈。
`from __future__ import annotations` を使う module は無い）を AST で挙げ、各 module を Python 3.12.3・3.10.20・3.9.25 で個別に import した
（作業ツリー外の `r39c/h_import_scan.py`・`r39c/h_loaded.py` を現在の作業ツリーにかけた。出力 `r43c/h-scan-worktree.json`、集計 `r43c/h-count.log`。commit しない）。
- 3.12・3.10 は56件すべて import できる。import 時に読み込まれる agy_delegate の module は `agy_delegate`・`cohort_paths`・`image_source`・`permission_rules` の4つ（両版で同じ）。
- 3.11 で入った機能を import 時に使う module は無い（相対 path の試験の cwd は `contextlib.chdir` でなく `working_directory.py` で替える）。3.10 を要するのは9 file・11か所の注釈の
  `X | None` などと既存の `image_source.py`、3.9 を要するのは組込み型の generic（`list[str]` 等）。環境に依るのは `pwd`（`private_home.py`）と `_posixsubprocess`（`managed_support.py`）で、
  6. の POSIX の行に書いた。
- import 時の呼出しは `re.compile`・`frozenset`・`Path(__file__).resolve()` などで、file system の書込・環境変数・locale を読む式は無い。3.9 では41 module が TypeError で import できず、
  版の境界は J40。discover での現れ方（3.10 は収集失敗0件、3.9 は収集失敗19件）は 7.。

### (11) 本文の件数・参照の照合

本文の件数・数値・参照を、現在の試験と現在の測定に機械的に照らした（作業ツリー外の `r43c/audit_body.py`、出力 `r43c/audit-body.log`・`r43c/audit-symmetry.tsv`。commit しない）。
- 8. の変異の表: M62〜M173 の111変異の試験別の検出154件を、測定（M62〜M162 は `r39c/remeasure-results-all.json`、M163〜M168 は `r39c/remeasure-163.json`、
  M169〜M173 は `r39c/remeasure.txt`）と往復で照合し、件数と検出した試験の集合が全変異で一致する。検出しない3組（15b の M65・15c の M72・12c の M79）は測定でも FAIL・ERROR が0件。
  測定に記録された試験ごとの subTest の数136件は、現在の試験を入れた参照実装の実行での数（`r43c/reference-counts.json`）と一致する。
- 7. の表の TC ごとの試験数と FAIL の数（19 TC）、10. の物理行数（56 file）、TestDesign の `red_evidence` の19組の SHA-256 と canonical 形式は、実行ログと実ファイルに一致する。
- 本文の試験番号954か所はすべて試験の docstring の番号にあり、3. の TD 一覧の107か所の番号は書かれた file にある。4b の節（31か所）・J（310か所）・節番号・経緯 file の節への参照と、
  本文が名指す file（195か所）は実在する。
- 共有入力と実行結果の件数を述べる33の記述（(8)・(10) の件数、7. と 8. の試験数と失敗の内訳、(G)・(H)・5. の数）は、生成関数で数えた値・実行ログ・道具の出力と一致する。
- 同じ入力・同じ種類・同じ集合を述べる行と、24g・19d を W の規則や60件と並べる行を全件抜き出して読み（19行）、試験ごとに渡す form と引数が実際の生成と合うことを確かめた。
- 試験と支援の docstring・コメントが名指す本文の節（`UT-TD-607-managed 4b の (G)`・`UT-TD 4b`・`UT-TD 6.`・`UT-TD-607-managed の 2.`・`J36・6.`・`J11・J23`・`J13・J33`・
  TD の番号）は、この本文に同じ名前で在る（`grep -rn "UT-TD" tests/agy_delegate agy_delegate` の全件）。

## 5. E の閉包の差

**差は無い。** 現在の作業ツリーで、起動口から求めた閉包は CP の19件と集合として一致する
（adr・agent_command_gate・agy_delegate・ai_layout・blocker_gate・branch_source・codex_hook_trust・codex_worktree_exec・draft_display・
dsv2・feedback_ledger・gitgate・guidance_sync・harness_trace・issue_envelope・issue_start・karte・karte_notify・karte_stop_once）。
閉包を求められない形（CP の (1)〜(5)）は0件。確かめ方: 09b が現在の作業ツリーで problems 無しに通り（7.）、同じ計算（`hook_import_closure`）を現在の作業ツリーにかけた結果が CP の19件と一致する（作業ツリー外の `r43c/closure_now.py`・`closure-now.log`。commit しない）。CP の19件を定数に持つ参照実装（8.）では 09a が通る。
既知でない前置きの後の起動（J26）は、実リポジトリの hook には無い。

計算（`tests/agy_delegate/hook_import_closure.py`）:
1. 起動口（`hook_entry_points.py`）: `.claude/settings.json` と `.codex/hooks.json` の各 `command`、`.githooks/pre-commit`。
2. shell の字句解析（`shell_words.py`。heredoc は `shell_heredocs.py`、括弧の対応は `shell_brackets.py`、語の組立ては `shell_command_state.py`）で
   heredoc・引用・`$(...)`・継続行・注釈・redirect を扱い、単純コマンドに分ける。
3. 前置き（代入・`exec`・`timeout`・`env`・`setsid`・`$limiter` のような変数）を外した先頭の語（`shell_prefixes.py`）で、python3 の (a)〜(d)、`bash`/`sh`/直接の path の起動、
   `source`/`.` の読込を取り出す（`hook_launch_forms.py`）。既知でない前置きのコマンドと W の外の path のコマンドは、引数の中の最初の python・`bash`・`sh` から辿る（J26）。
   `command -v python3`・注釈・文言の中の python3 は数えない。取り出した起動でも例外でも説明できない起動の語が本文に残れば、辿れない書き方として失敗にする（`launch_mentions.py`。J26）。
4. path は `$CLAUDE_PROJECT_DIR`・`git rev-parse --show-toplevel`・`BASH_SOURCE`/`$0` と `dirname`・`cd ... && pwd` で W の root か script の位置から評価する（`shell_paths.py`）。
5. heredoc は AST で (b)（`sys.path.insert(0, ...)` の後の import）と (d)（標準ライブラリだけ）に分ける（`module_closure.py`）。
6. module は import 文（関数の中・相対を含む）を AST で辿り、python を先頭に置く argv の literal の `-m <W の package>` も起動口と同じく加える（`module_closure.py`・`python_reach.py`・`python_launches.py`）。
   `-m` で起動した package だけ `__main__` も辿る（import しただけの package の `__main__` は辿らない）。
7. 3つの hook の directory の下の script のうち辿っても到達しないものも起動口にする（実リポジトリでは0件）。

閉包の計算とは別に、書き方を読まずに名前だけを見る確認（`hook_directory_mentions.py`。37a・J41）を補いに置く。

主な経路（09a の失敗時の message にも経路を出す）: agent_command_gate・issue_start・codex_worktree_exec は `.claude/hooks/agent-command-gate.sh` の heredoc (b)、
agy_delegate は `.codex/hooks/agy-reference-context.py`（(c)）、gitgate は `.claude/hooks/on-rate-limit.sh` → `.claude/hooks/resume-watcher.sh`（setsid bash）→ `$limiter python3 -m gitgate`、
guidance_sync は `.githooks/pre-commit`、karte は `karte_notify` 等からの import と `issue_start/subagent_hooks.py`・`karte_notify/hook.py`・
`codex_worktree_exec/review_ingest_process.py` の `-m karte` の argv。`codex_worktree_exec/coverage_parity.py` の `-m unittest` は閉包の外（(4) に当たるが辿られない）。

## 6. fixture と環境

- 依頼元の配置: `worktree_layouts.py` が git の file の形どおりに合成する（本体の `.git/worktrees/<name>/gitdir`・`commondir`、linked の `.git` file）。
  実 git の配置は 01c の1件だけ（`git init`・`git worktree add`。本体の外と本体の `.claude/worktrees/` の下の2つ。git が無ければ skip）。
  git は fixture の作成にだけ使い、検証の呼出しの間は子プロセスの起動を失敗にする差替え（`no_child_processes`。捕らえる範囲は 2.）の下に置く。
- N の既定の distro は `WSL_DISTRO_NAME=Test.Distro-1` に固定する。13c は N の固定のホスト名・distro・path 要素の `.` をそれぞれ別の1文字に替え、一覧・検索の両方で拒まれることを確かめる。
  15c・17j・20c・29b は、この変数だけを消した環境
  （`settings_fixtures.without_distro_environment`）も作る。
- global の settings.json は一時 directory に置く。管理形の期待は `settings_fixtures.py` が組み立てる。allow の read/write と deny の corpus は CP の形を使い、コマンドの正規表現は `managed_commands`、deny の E・G の要素は `managed_surfaces` から取る。
  規則自体は 11〜13、E・G 自体は 07〜09、CP が名指しする deny は 14b で照合する。global の読取・解釈失敗は J31。`global_settings_cases.py` が不在・directory・symlink、JSON・UTF-8・同値と異値の重複 key・最上位の型の違反を生成する。
- baseline の private state は一時 home（`private_home.py`）。passwd の home を差し替え、`ancestor` policy の `_check_directory` を外し、`HOME` は別の囮 directory にする。
  祖先 symlink は descriptor を開く時点で拒み、`shared`・`private` policy の検査を行う。
  書く試験は書き先を確かめてから書く（2. の依存の約束）。実 home・実 `~/.gemini`・実 `~/.local` に触れない。
- 時刻依存のデータは、壁時計と比べて結果が反転する形では使わない（`recorded_utc` は UTC の形だけを見る。18c・24h は `time.time` と `time.time_ns` を遠い未来に差し替えて結果が変わらないことを見る）。
  24h は記録の時刻を2000年に置き換えて、照合が時刻を比べないことを確かめる。この値は時間が進んでも過去のままなので、時間の経過で結果が反転しない
  （`.claude/rules/04-test-data.md` の反転しうる値に当たらない）。実時間の待機は無い。

### 実行環境の前提（F-607-91。4b(3)）

試験が置いている実行環境の前提と、満たさないときの扱い。確かめる前提は `environment_preconditions.py` が `workspace_case.py`・`classification_case.py`・`switch_case.py`・
`test_managed_permissions.py` の setUp（依頼元 W を一時 directory の下に作る試験の共通の前提）で確かめ、満たさなければ `environment_precondition_unmet` と案内の message で失敗させる（J36）。
表の試験と file の件数は 2a の106試験・56 file での実測で、2b の是正で足した試験は 11.。

| 前提 | 満たさないとき | 扱い |
|---|---|---|
| 一時 directory の resolve 後の path が字種 S の文字だけからなる | W の祖先も字種 S で検査するので（05b・15b・29a）、正しい実装でも依頼元を一時 directory の下に作る試験が `ValueError` で失敗する | 確かめて失敗させる。message は TMPDIR を S の文字だけの directory にする案内を含む。TMPDIR に `+` を含めた参照実装の実行で、55試験がこの message で止まり、他の理由の失敗は0件（8.）。baseline の試験は path の字種に依らないので確かめない |
| file 名の符号化が UTF-8 | 字種 S の外の非 ASCII 文字（全角・CJK の記号・拡張 B）を名に持つ directory を作れず、fixture の作成で `UnicodeEncodeError` になる | 確かめて失敗させる。CI（ubuntu）と WSL は UTF-8 |
| Python 3.11 以上 | `unittest.TestCase.enterContext`（14a〜15c）が無い。import 時に 3.11 の機能を使う module があれば、前提の確認より先に収集失敗になる | 確かめて失敗させる（J36）。import 時の 3.11 依存は無い（相対 path の試験の cwd は `working_directory.py` で替える。試験と支援の全56 module と、収集時に読む agy_delegate の4 module は 3.10 で import できる。4b の (H)・(9)）。2b と後続 WU への版の条件は 9.。Python 3.10 では全 TC を収集でき、前提を確かめる55試験が `environment_precondition_unmet` で失敗し、他の51試験は参照実装で通る（ERROR・収集失敗は0件）。3.9 以下は案内を約束しない（J40）。3.9 では既存の `agy_delegate/image_source.py` と支援 module の注釈（`X \| None`）が import 時に TypeError になり、17 TC と支援の自己検査2 file が収集失敗の ERROR になる（commands の2 TC と 28a〜28d は収集できる）。手元の 3.12.3 と 3.13.14 で、参照実装の全試験（106件）が通った。CI の `python-version: "3.x"` は 3.14 以降になりうる。3.14.6 では、主文脈が flow の 2a（c2d37ddc）の専用 discover 194件を実行し、失敗は 3.12.3 と同じ108件（flow の未実装）だった。版で変わりうるのは、辿れない path の在否の照会と循環する symlink の `resolve`（依頼元の理由は変わらない。UT-TC-607-flow-14a〜14c が、どの版でも新しい形を差替えで確かめる）、`re`（許可リスト外の構文は版に依らず支援が拒み、支援の自己検査 28a〜28d が CI でも走る）と `sys.stdlib_module_names`（09b が CI でも走り、閉包を求められなければ失敗する）で、後の2つは黙って通らず失敗として現れる。CI の観測は 2b の独立レビューが1回行う（9.） |
| symlink を作れる | 03c・05a・15b・17g・19c・20c・22a・24e・24j/26d・25c・26b・29a の fixture の作成で `OSError`（ERROR）になる | 確かめない。実装の失敗（FAIL）ではなく ERROR として現れるので取り違えない。CI（ubuntu の /tmp）と WSL の /tmp は作れる |
| 同じ directory での置換で inode が変わる | 21a の inode の比較 | 確かめない。置換の前に一時 file と元の file が同じ file system に同時に存在するので、POSIX では両者の inode は必ず違う |
| 実行 UID（root を含む） | 権限の拒否に頼る試験は無い（読めない global は不在・directory・symlink で作る。J22）。baseline の 0600・0700・同 UID の確認は root でも成り立つ | 確かめる必要が無い |
| git がある | 01c だけが実 git を使う | git が無ければ 01c を skip する（既存） |
| POSIX（`pwd`・`os.getuid`・`_posixsubprocess`） | `private_home.py`（`pwd`）と `managed_support.py`（`_posixsubprocess`）の import で失敗する | 確かめない。agy_delegate は WSL の上で動くラッパーで、CI も ubuntu |
| 環境変数 `WSL_DISTRO_NAME`・`HOME` | 実環境の値に依らない | 試験が差し替える（`distro_environment`・`without_distro_environment`・`private_home.py`） |

## 7. 2a の時点の結果

この節の「現在」は、実装の無い 2a の作業ツリー（この UT-TD の dc8f6283 の版）を指す。TestDesign の verification の件数も同じ時点のもの。2b 審査の是正の後の結果は 11.。

個別 Red ログ19件（`agy_delegate/verify/logs/UT-RED-607-managed-<TC の stem>.txt`）は、`python3 -B -m unittest tests.agy_delegate.<TC の stem> -v`（repo root、Python 3.12.3）の出力である。
各終了コードは1で、失敗の理由はすべて `implementation_missing: agy_delegate.<対象の module>` の AssertionError。現在の TC で同じコマンドを実行した出力は、所要時間と
作業ツリーの path を除いて19件ともログと一致する（作業ツリー外の `r43c/red_compare.py`・`red-compare.log`。commit しない）。TestDesign の `red_evidence` の19組の SHA-256 は、
現在の TC とログの bytes と一致する（(11)）。

| TC file | 試験 | FAIL | 対象の module | 通る試験 |
|---|---|---|---|---|
| test_managed_workspace | 7 | 7 | managed_workspace | なし |
| test_managed_workspace_not_root | 5 | 5 | managed_workspace | なし |
| test_managed_workspace_preconditions | 3 | 3 | managed_workspace | なし |
| test_managed_surfaces | 4 | 3 | managed_surfaces | 09b（実リポジトリの閉包の計算。対象の module を使わない） |
| test_managed_commands | 8 | 8 | managed_commands | なし |
| test_managed_commands_rejected | 6 | 6 | managed_commands | なし |
| test_managed_permissions | 6 | 6 | managed_permissions | なし |
| test_managed_requester_inputs | 3 | 3 | managed_permissions（29a・29c）・managed_switch（29b） | なし |
| test_managed_classification | 7 | 7 | managed_classification | なし |
| test_managed_classification_reasons | 5 | 5 | managed_classification | なし |
| test_managed_classification_unrecognized | 5 | 5 | managed_classification | なし |
| test_managed_switch | 5 | 5 | managed_switch | なし |
| test_managed_switch_reasons | 1 | 1 | managed_switch | なし |
| test_managed_switch_write | 4 | 4 | managed_switch | なし |
| test_managed_switch_replacement | 4 | 4 | managed_switch | なし |
| test_managed_baseline | 6 | 6 | managed_baseline | なし |
| test_managed_baseline_inputs | 4 | 4 | managed_baseline | なし |
| test_managed_baseline_record | 6 | 6 | managed_baseline | なし |
| test_managed_baseline_unsafe | 3 | 3 | managed_baseline | なし |

TC 19件で92試験のうち FAIL 91件、通る1件（09b）。ERROR・収集失敗・skip は0件。

以下は現在の作業ツリーで実行した結果（作業ツリー外の `r43c/run_checks.py` と各ログ、集計は `r43c/red-summary.log`・`r43c/commands.log`。commit しない）。
- `python3 -B -m unittest discover -s tests/agy_delegate`（Python 3.12.3）は終了コード1。106試験のうち FAIL 91件（すべて `implementation_missing`）・ERROR 0件・収集失敗0件・skip 0件。
- Python 3.10.20 で同じ discover は終了コード1。106試験のうち FAIL 91件（`environment_precondition_unmet` 55件、`implementation_missing` 36件）・ERROR 0件・収集失敗0件（J40）。
- Python 3.9.25 では収集失敗の ERROR が19件（J40 で約束しない。収集できた試験の FAIL 14件は `implementation_missing`）。
- 通る15件は 09b と、`test_support_hook_closure.py` の7件、`test_support_isolation.py` の3件、`test_support_re2.py` の4件（`-p 'test_support_*.py'` で14件 OK、終了コード0）。
- 本体を使う試験は対象を遅延 import する。明示的な取得や fixture の共通呼出しがあり、commands と置換の試験は setUp で取得する。この Red では未実装の FAIL は試験ごとに1件。
  `require_module` は `ModuleNotFoundError` の名前が対象と一致するときだけ変換する（対象が在って import の中で別の例外が出れば、そのまま ERROR になる）。`require_attr` は取得した module に公開属性が無い場合も `implementation_missing` にする。
- 既存の agy_delegate の試験は `python3 -B -m unittest discover tests -p 'test_agy_delegate_*'` で251件 OK。CI の検査は `python3 -B -m unittest tests.conflict_repair.test_verification_check` で8件 OK。
  `python3 -m time_fixture_lint check` は違反0件。`python3 -m maintainability_lint check` は違反0件・既存の受け入れ済み負債44件。いずれも終了コード0。
- `python3 -B -m unittest discover -q tests` は3694試験 OK（skip 0件、768.761秒、終了コード0。`r43c/full-suite.log`）。tests/agy_delegate はこの discover には入らない（J2）。手元の結果であり、PR の CI の結果ではない。

`python3 -m issue_envelope --repo . check` は、UT-TD に HEAD の bytes との一致を求めるので、この版を commit した状態で実行して確かめる。その結果は同じ commit のこの節には書けず、
test-writer の完了報告に記録する。

## 8. 参照実装による検証と変異

この節の「現在の試験」は 2a の106試験を指す。2b の是正で足した試験の確かめ方（直す前の実装での失敗か、変異か）は 11. に書く。

参照実装は、作業ツリー外の一時コピーに置いた最小の実装（依頼元、実行面と指示文、コマンド、管理形、分類、切替、baseline）で、`read_only_command_rules` の native の検査（J34）と、
baseline の照合を層ごとに行い読めない層にその層の理由を返すこと（J35）を含む（`r39c/reference`。commit しない）。
同じ参照実装に現在の試験を入れた一時コピー（`r43c/reference`）で `python3 -B -m unittest discover -s tests/agy_delegate` を実行すると、Python 3.12.3 と 3.13.14 で106試験がすべて通る（終了コード0）。
Python 3.10.20 では、依頼元を一時 directory の下に作る55試験が `environment_precondition_unmet` で失敗し、他の51試験は通る（ERROR・収集失敗は0件）。
TMPDIR を `+` を含む directory（`r43c/tmp+plus/`）にした実行でも、同じ55試験（workspace 15・permissions 6・classification 17・switch 14・requester_inputs 3）が
`environment_precondition_unmet: 一時 directory の path ... が字種 S の外の文字を含む。TMPDIR を ... にして実行し直す` で失敗し、他の51試験は通る。前提の不成立以外の理由で失敗した試験は0件（J36）。
ログは `r43c/ref-py312.log`・`ref-py313.log`・`ref-py310.log`・`ref-tmpdir-plus.log`。参照実装で採った全 subTest の名前は11,179件で、同じ試験内の重複は0件、アドレスの表示は0件
（`r43c/count_reference.py`・`reference-counts.json`）。11〜13 と 28a〜28d では許可する入力が通ることを確かめた。作業ツリーの専用 discover・既存の試験・lint の結果は 7.。

変異は、参照実装の対象 module の一箇所を書き換えた一時コピーで、表の試験だけを実行して測る。表の括弧は FAIL か ERROR になったサブケース数（通常の FAIL も1件と数える）。
M62〜M99・M101〜M173 の値は、round 39 の試験に対する `r39c/` の道具（`remeasure.py`・`remeasure_child.py`、定義は `defs/`。置換は import せずに file から作り、最初に現れた順に import して当てる）の結果で、
M62〜M162 は `r39c/remeasure-results-all.json`、M163〜M168 は定義を直した後の `r39c/remeasure-163.json`、M169〜M173 は `r39c/remeasure.txt` にある。測った試験は現在の試験の56 file と
docstring・コメントを除いて同じ AST で（`r43c/ast_compare.py`・`ast-compare.log`）、入力・期待・assert が同じなので、これを現在の測定とする。
M01〜M61 は round 35 までの実測記録、表の後の F-607-70 の段落は round 29 の実測記録で、現在の試験では測り直していない。
表の M62〜M173 は M100 を除く111変異で、試験別の検出は154件（ほかに、下の段落の検出しない3組を測った）。M100 は欠番である（変異の道具の定義に M100 は無く、ログも結果の行も無い。番号を飛ばしただけで、
測っていない変異や検出できなかった変異ではない）。各 round が測った変異の範囲は経緯 file の 8.。

表の試験のうち、次の組は検出しない。15b の M65 と 15c の M72 は等価な変異である。`read_only_command_rules` の native の検査（J34。distro の字種と native の全体の字種 S を見る）が、
変異で外した検査と同じ入力を断るため、この参照実装では結果が変わらない。M65・M72 の 17j・20c は同じ検査の `ValueError` による ERROR で検出される。
12c の M79（N の中間要素を任意の要素に一致させる）は、12c の入力が N 自体を変えない（N 自体の字種は 13d）ので検出せず、N の distro より下の要素を1つだけ字種 S の中の別名にした path の
12d で検出する。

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
| M62 | 部分 path を1つ足すと `allow_too_broad` と `command_not_read_only` を同時に返す（F-607-85） | 17b(2)・20e(2)・20f(2) |
| M63 | 空の permissions object に `unreadable_or_invalid` だけを返す（F-607-86） | 16d(1)・20c(1) |
| M64 | deny が `"x"` のとき `allow_too_broad` だけを返す（F-607-86） | 17i(1)・20c(1) |
| M65 | W の S を root 名だけで検査する（F-607-87） | 05b(410)・17j(820)・20c(820)。17j・20c は ERROR、15b は等価な変異で検出しない（表の前の段落） |
| M66 | 一覧と検索の P の中間の要素を `[^/]+` にする（F-607-87） | 12c(820) |
| M67 | 検索語の文字 class の繰り返しを `{,255}` にする（F-607-88） | 13a(1) |
| M68 | 同じ繰り返しを `{1,4096}` にする（F-607-88） | 13a(1) |
| M69 | 別の操作も `allow_too_broad` にする | 17h(6)・20e(6) |
| M70 | list でない allow を `unreadable_or_invalid` にする | 17i(10)・20c(10) |
| M71 | list でない ask を `ask_present` にする | 17i(9)・20c(9) |
| M72 | 現 distro の文字制限を外す | 17j(205)・20c(205)。どちらも ERROR、15c は等価な変異で検出しない（表の前の段落） |
| M73 | deny の省略を完全な deny とみなす | 17d(1)・20f(1) |
| M74 | 別 distro、不正な distro と `..` を `command_not_read_only` にする | 17j(417)・20c(417) |
| M75 | 書込の事前読取で permissions の欠落・空 object を拒む | 19b(2) |
| M76 | baseline の照合で permissions の欠落・空 object を記録時の値と区別する | 24b(2) |
| M77 | 読み直しの理由を分類の理由で返す | 22a(336) |
| M78 | OS の置換失敗を読み直しの `write_unverified` にする | 21b(2) |
| M79 | N の中間要素を `[^/]+` にする | 12d(2)。12c は検出しない（表の前の段落） |
| M80 | 検索の P の末尾の字種 S を外す | 12c(406) |
| M81 | 共通の比較先を持たない複数対象に `command_not_read_only` を足す | 17b(2)・20f(2) |
| M82 | 支援が下限の無い量指定を Python に委ねる | 28a(2) |
| M83 | 支援の入れ子の量指定の積の検査を外す | 28a(3) |
| M84 | 支援が `(?P<name>...)` を Python に委ねる | 28b(2) |
| M85 | 支援が `\d`・`\x41` を許す | 28c(3) |
| M86 | 支援が `$` を Python の意味で評価する | 28d(1) |
| M87 | 共有の読取で配列の global または不正な UTF-8 を空 object にする | 19c(1)・24e(1)・26b(18)。この変異は bytes が `\xff` か `[]` そのもののときだけ空 object にする形で、不正な UTF-8 の入力は有効な JSON の文字列の中の1バイトなので、どれも配列の global の1件で検出する。26b の残る17件は先行サブケースでの変更が残ったことの検出 |
| M88 | 検索語の字種 S を外し単一引用符だけを除く | 12c(204) |
| M89 | 支援が class 内の `&&` を通常の文字として許す | 28c(1) |
| M90 | 一覧の P の末尾の字種 S を外す | 12c(410) |
| M91 | 配列の global または不正な UTF-8 を管理形と分類する | 17g(1)・20c(1)・22a(2) |
| M92 | 本体内の登録済み worktree の検査を省く | 01c(1) |
| M93 | `.git` が symlink の通常 directory に本体の理由も返す | 03c(1) |
| M94 | workspace の前提違反に本体の理由を返す | 05a(4)・05b(615) |
| M95 | 書込が permissions の値が object でない global に `unreadable_or_invalid` を返し、記録が permissions の無い・object でない global で `ValueError` を送出する（F-607-89 の recheck） | 19d(5)・24g(6。記録の `ValueError` による ERROR) |
| M96 | 照合が permissions の値が object でないとき `unreadable_or_invalid` を返す | 24g(6)・24b(1) |
| M97 | 書込が群の list でない global を断る | 19d(29) |
| M98 | 書込（`write_managed_permissions`）だけが一時 file を settings.json の directory の外（tempfile の既定の directory）に作る（F-607-90 の recheck） | 21a(1。書込のサブケース) |
| M99 | 書込だけが置換の失敗時に一時 file を消さない（F-607-90 の recheck） | 21b(1。書込のサブケース) |
| M100 | 欠番（定義していない。上の段落） | — |
| M101 | 書込が依頼元の検査を外し、native 表記だけから管理形を作る | 29a(1865。書込と切替の不正な W。不在の W は `FileNotFoundError` の ERROR) |
| M102 | 管理形の生成が依頼元の検査を外す | 29a(1866)・15b(3) |
| M103 | 書込が W の検査の `ValueError` を握りつぶし、空の permissions を書く | 29a(1865)・29b(207) |
| M104 | 書込が W の中に tmp を作る | 29c(2)・19d(1) |
| M105 | 分類が依頼元 P の中に印の file を作る | 18b(1) |
| M106 | 照合が24時間より古い baseline を `settings_baseline_missing` にする | 24h(1) |
| M107 | 照合が baseline の file に触れる（mtime を変える） | 24h(1) |
| M108 | 層の読取が symlink を辿る | 24j(3) |
| M109 | 読めない層に global の `unreadable_or_invalid` を返す（J35 を足す前の参照実装の挙動） | 24j(4) |
| M110 | 層の bytes を JSON として解釈する | 24i(4。ERROR) |
| M111 | `read_only_command_rules` が native を検査しない（J34 を足す前の参照実装の挙動） | 13d(1032) |
| M112 | 切替が存在しない P の管理形からの切替を断る | 20a(6) |
| M113 | 書込が useG1Credits の false を消す | 19d(61)・20a(2) |
| M114 | 切替が deny の欠落の理由だけなら書く | 20f(32) |
| M115 | 字種 S の外の文字を持つ存在しない P も `allow_too_broad` にする | 17j(615)・20c(615) |
| M116 | 分類が空の distro を受け付ける | 17j(1)・20c(1)（分類が `ValueError` を送出する ERROR） |
| M117 | `read_only_command_rules` が path の無い N を許す | 13d(1) |
| M118 | 読み直しで `unrecognized` だけの不一致を成功とする | 22a(126) |
| M119 | 余分な deny を見逃す（M19 と同じ種類を、共有の入力で測る） | 17f(7)・20f(38。別の N の deny に替えた31件を含む) |
| M120 | 複数の理由の最初の1つだけを返す | 18a(1)・20f(33) |
| M121 | 読み直しの判定を、分類の理由が空かどうかだけにする（write_root を W と比べない。F-607-93 の recheck の1つ目） | 22a(4。書込と切替の、別の P・存在しない P の完全形) |
| M122 | 読み直しで permissions の形と allow の群の集合だけを比べる（ask・deny を比べない。F-607-93 の recheck の2つ目） | 22a(170。うち4件は ERROR) |
| M123 | 分類が distro を `os.environ["WSL_DISTRO_NAME"]` で引く（F-607-94 の recheck） | 17j(1)・20c(1)（どちらも欠落の subTest の `KeyError` による ERROR） |
| M124 | 切替が最初に `os.environ["WSL_DISTRO_NAME"]` を引く | 20c(1。`KeyError` の ERROR) |
| M125 | 読み直しで permissions を書いた値と完全一致で比べる（並び・重複・空 ask の省略も不一致にする） | 22b(2) |
| M126 | `.git` の接頭辞を `gitdir:`（半角空白なし）で判定する | 03c(1) |
| M127 | 検索の規則を入力の N でなく固定の N に束縛する | 13b(1) |
| M128 | 内包の理由だけを持つ既存の P を依頼元として受け入れる | 17b(1)・20f(1) |
| M129 | read と write の対象が片方だけのとき、その対象を共通の N とみなす | 17f(2)・20f(2) |
| M130 | global の他メンバの fingerprint で入れ子の object の値を捨てる（鍵だけを見る） | 24c(1) |
| M131 | project 層が記録時と現在の両方で有れば内容の変更を見逃す | 24d(2) |
| M132 | project 層の削除と shared 層の追加を見逃す | 24d(2) |
| M133 | global の他メンバが変われば、層を照合せずその理由だけを返す | 24d(1) |
| M134 | 既に W の管理形かを permissions の完全一致で判定する（並びの違う W の管理形にも書く） | 20b(6) |
| M135 | project 層の bytes を JSON として読めれば直列化し直してから SHA-256 を求める | 24i(1) |
| M136 | allow 群が無いとき corpus の deny から依頼元を推定して管理形とみなす | 17f(1)・20f(1) |
| M137 | 内包の判定を path の文字列の前方一致で行う | 01b(1) |
| M138 | command の規則を先頭の語（コマンド名）だけで比べる | 17c(1)・20f(1)・22a(2) |
| M139 | corpus・E・G の deny の有無を path の末尾の要素だけで判定する（N を比べない） | 17d(1)・17e(30)・20f(31)。読み直し（22a）は、替えた deny が余分な deny の `unrecognized` になり W の管理形と違うと判定するので、この変異で結果が変わらない |
| M140 | global の他メンバの fingerprint をトップレベルの鍵だけで並べ替える | 24b(1。入れ子の鍵の順) |
| M141 | baseline の読取で exists と sha256 の食い違いを確かめない | 25b(4) |
| M142 | `.git` の接頭辞を大文字小文字を区別せずに判定する | 03c(1。大文字の `Gitdir: `) |
| M143 | 読み直しで分類の理由が空かと permissions 以外のメンバだけを照合する | 22a(4) |
| M144 | baseline の `protocol` の欠落を 1 で補って読む | 25b(1) |
| M145 | `global_other_sha256` の欠落を `None` として照合に進む | 25b(1) |
| M146 | `recorded_utc` の鍵を省いても baseline として読む | 25b(1) |
| M147 | `project`・`shared` の欄の欠落を不在の層として補う | 25b(2) |
| M148 | 各層の `exists` の欠落を `False` で補って読む | 25b(2) |
| M149 | 各層の `sha256` の欠落を `None` で補って読む | 25b(2) |
| M150 | object でない層の値を不在の層に置き換える | 25b(20) |
| M151 | 実在する層の `sha256` を、null 以外なら型・値の形を問わず読む | 25b(24) |
| M152 | global の重複 key を両方の値が等しければ許す | 17g(6) |
| M153 | allow・ask・deny の list から文字列でない要素を落として分類する | 17i(15)・20c(15) |
| M154 | 環境に空か不正な distro が入っているときに固定の正常な distro を使う | 17j(206)・20c(206)。環境だけを変える形で検出する |
| M155 | W の管理形で ask だけが省略されているときに書き直す | 20b(1) |
| M156 | baseline を記録するときだけ祖先の symlink を許す | 26b(1) |
| M157 | `workspace_reasons` の検査前に相対 path を絶対 path に変える | 05a(1) |
| M158 | 空白の無い N の一覧規則で引用符を省略できるようにする | 12a(1) |
| M159 | ある層を記録するとき、exists に true と等値の整数 1 を返す | 23c(1) |
| M160 | global の不正な UTF-8 を置換文字で読んでから JSON を解釈する | 17g(1) |
| M161 | 正しく登録された root への `.git` symlink を root の marker として読む | 03c(1) |
| M162 | baseline の global fingerprint を、object の鍵を並べ替えずに求める | 24b(2) |
| M163 | baseline の層の exists を `is True` なら実在、それ以外は不在と読み、型を確かめない（食い違いの検査は残す。F-607-99 の recheck の1つ目） | 25b(14) |
| M164 | 不在の層の sha256 を `if entry["sha256"]:` の形で判定する（偽と読める値を通す。F-607-99 の recheck の2つ目） | 25b(10) |
| M165 | 不在の層の sha256 を、64桁の小文字16進でなければ通す | 25b(24) |
| M166 | 不在の層の sha256 に null と空文字列を許す | 25b(2) |
| M167 | 層の exists を `== True` で読む（整数 1 を実在と読む） | 25b(14) |
| M168 | 層の exists に文字列の `"true"`・`"false"` を許す | 25b(4) |
| M169 | 分類が allow の object の鍵を規則の列として読む | 17i(1)・20c(1)・22a(2) |
| M170 | 分類が deny の object の鍵を規則の列として読む | 17i(3)・20c(3)・22a(2) |
| M171 | 分類が依頼元 P の字種 S を root 名だけで検査する（既存の P は依頼元の検証が path 全体を検査する） | 17j(410)・20c(410)。存在しない P の祖先・中間の位置で、管理形の生成（J34）の `ValueError` による ERROR |
| M172 | コマンドの規則で N の最後の1文字を任意の1文字にする | 12d(2) |
| M173 | コマンドの規則で N の祖先（distro より下の要素の境界）も許す | 12d(14) |

round 29 の F-607-70 の実測では、`pwd.getpwuid` を差し替えて一時の passwd home（outer）を持つ環境を作り、`getpwuid` を import 時に束縛した参照実装を先に import してから
baseline の3 file（15試験）を走らせた。書き先の確認があると14試験が書かずに失敗し（13件は「pwd.getpwuid を import 時に束縛している」、1件は 23a の置き場の不一致。
通る1件は読むだけの 25a）、outer には何も書かれなかった。確認を外して同じことをすると outer に `.local/state/agy-delegate/managed/v1/baseline.json` が書かれた
（確認が守る相手が実在する）。実 home の `~/.local/state/agy-delegate/managed` は作られていない。

## 9. 後続への引き継ぎ

- WU-607-managed の 2b: 2. の表の名前で7つの module を作る。新しい module は100物理行以内、`@dataclass` と処理の class を同じ file に置かない（I9）。
  分類の結果の型（`reasons`・`write_root`・`settings_sha256` を持つ）は dataclass にするなら別 file に置く。2. の依存の約束（home の引き方・起動 API と置換の呼出しの形）に従う。
  J3・J11・J13・J23・J32〜J35・J37〜J40 は作り手の判断として 4. に記録した（FBK-20261208-ロック待ちの細部は実装で決める の当てはめ）。
  読取時の `recorded_utc` の値の形は固定せず、鍵の有無を試す（J38）。permissions 以外だけが他の書き手によって変わったときの読み直しは、4b(1) のとおり固定しない（どちらの実装でもよい）。TestDesign に未決の owner 判断は無い。
  2b は試験が確定した理由と例外に従う。CI の Python（`python-version: "3.x"`）で試験が版の違いにより失敗したら、6. の前提の表に照らして原因を切り分ける。
- Python の版（J36・J40。WU-607-managed の 2b と後続 WU の 2a・2b で共通）: Python 3.10 で既存 TC と支援を収集でき、6. の前提を確かめる試験（件数は 7. と 11.）が
  `environment_precondition_unmet` で止まる形を保つ。試験が増えるときは追加分を区別して同じ OID の件数を照合する。3.9 以下の案内の範囲は J40。
  試験・支援のほか、その先頭の import から収集時に読まれる agy_delegate のすべての module（J40）に、import 時の 3.11 以降への依存を入れない。
  特にこの WU の 2b が葉 CP の baseline のために `cohort_paths.py`・`cohort_private_io.py` を流用し managed/v1 に対応するときはこの条件を保つ。
  実行時に読む 2. の7つの `managed_*.py`、流用する module、後続 WU が追加する module とその依存も、3.10 で到達する import 経路は同版で動く形に保つ。
  3.11 以上でだけ使う機能を試すときは、先に環境の前提を確かめる。参照実装では、3.10 の切替試験はこの前提違反で止まり、`managed_switch` の import に進まない（4b(9)）。
  2b と後続 WU がこれらを追加・変更したら、主文脈が、push された commit を 3.10 で専用 discover にかけ、収集失敗・ERROR の有無と前提違反の件数を確かめる
  （担当の command gate は `python3` 以外の interpreter を許さない。担当は、足した試験のうち前提を確かめる件数から見込みを書く）。
  3.10 での約束を変える場合は、変更と一緒に J36・J40・6.・7.・9. と TestDesign の期待・結果を改める。
- WU-607-flow の 2a: `workspace_reasons`・`workspace_guidance`・`classify_global_permissions`・`switch_managed_permissions`・`baseline_reasons` を runner に組み込む試験を書く。
  本体の作業ツリーへの `run`/`inspect`（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）はそこで書く。
  `workspace_reasons` が `ValueError` を送出する W（2. の (1)(2)）でも、`run`/`inspect` は例外を外へ出さず、依頼元を受け付けない失敗として返す（子プロセス0・設定・lock・baseline・実行記録に触れない）。
  葉 CP はこの W に専用の理由を定めていないので、どの理由で返すかは flow の 2a が決める。(1) は前提の外で、(2) は git の管理 file を直すと判定できる W であり、
  本体の作業ツリーや root でない directory と確定した W は (2) に入らず、理由と案内が返る。
  `switch_managed_permissions` は、一時 file の作成・書込か置換に失敗すると `OSError` を、W が不正か管理 file を読めないと `ValueError` を送出する（元の bytes は保つ。J13・J32・35a）。
  run はどちらも外へ出さず、agy を起動しない失敗として返す。葉 CP はこの失敗に専用の理由を定めていないので、理由の名前は flow の 2a が決め、docs と一致させる。
  managed の試験 33a・33b（`tests/agy_delegate/test_managed_shared_definitions.py`）は、flow の 2a で managed/v1 だけの確認に改めてある。
  `cohort_paths.held_cohort_directory` は、呼び手の `cohort_publication.py`・`cohort_storage.py` が消えたので、flow の 2b で消した。
  `held_private_state_directory` と `passwd_home` は baseline が使うので残す。
  支援 module（`worktree_layouts.py`・`settings_fixtures.py`・`private_home.py`・`managed_support.py`・`*_case.py`）は再利用できる。
- WU-607-setup: setup apply は `write_managed_permissions` と、`record_baseline` から分けた `write_baseline`（読み終えた中身の指紋を受けて書く）を使う。
  `record_baseline` は設定と層を読み直すので、照合を通っていない中身を baseline が認めうる。setup apply からは呼ばない（UT-TD-607-setup の 1.2 の 4.・6.）。
  baseline を書く試験は `BaselineCase.guarded_record_baseline` か `PrivateHomeCase.assert_private_destination` で書き先を確かめてから書く。
  setup apply は、baseline を書く前に、run と同じ `request_preflight.requester_reasons`（`workspace_reasons` の理由と、その `ValueError` を理由の名前に直したもの）で W を検査する
  （`write_managed_permissions` は不正な W を `ValueError` で断るが、その時点では baseline を書いた後で、葉 CP の「何も書かずに理由を返す」に反するため。J32）。
  permissions の形の違う global（run が分類で止まった状態）にも、記録と書込はできる（J13・J33）。project・shared が読めないときは、setup apply が baseline を書く前の照合で断る（UT-TD-607-setup の 1.2 の 3.）。
  書込の失敗は、`write_baseline` では `ValueError`（既存の記録を保つ。36a〜36d・38b）、`write_managed_permissions` では `OSError`（元の設定を保つ。J13）になる。setup apply はどちらも外へ出さず、失敗として返す。
- WU-607-docs の 2a: README の一覧 E・G・許可コマンドを `EXECUTION_SURFACE_PATHS`・`AGENT_INSTRUCTION_PATHS`・`READ_ONLY_COMMAND_NAMES` と照合する。
  利用者向け文書には、CP の項目に加えて次の3つを書く。
  - 依頼元にできる path の条件: linked worktree の root でも、path に字種 S（英数字・半角空白・`/`・`_`・`.`・`:`・`-`・ひらがな・カタカナ・漢字）の外の文字があるか、末尾が点か半角空白の要素があれば
    依頼元にできない（J3）。WSL の distro の名前は英数字・`_`・`.`・`-` だけで、末尾が点でないものに限る（J34・35c）。回復は、条件に合う path に worktree を作り直すこと。
  - コマンドの対象にできない path: 点と半角空白だけの要素（`..`・`.. `・`...` など）を持つ path は、依頼元の中を指していても一覧と検索の対象にできない（J8）。
  - 葉 CP の failure_behavior に無い失敗の回復: git の管理 file（`.git`・commondir・worktrees・登録の gitdir）を読めず依頼元を確かめられない（管理 file を直してから依頼し直す。J3）、
    settings.json の置換に失敗した（元の設定のまま。空き容量と directory の権限を直してから依頼し直す。J13）、baseline を書けない（既存の記録のまま。同じく直してから setup apply をやり直す）、
    passwd に実行 UID の entry が無く home を引けない（所有者・権限・空き容量を直しても変わらない。利用者情報の照会を直し、`getent passwd "$(id -u)"` が entry を返すことを確かめてからやり直す）。
    このとき HOME が在っても出る失敗は、run lock の取得が `agy_run_lock_unavailable`（UT-TC-607-lock-05c）、baseline の照合が `settings_baseline_missing`（38a。baseline が在っても出るので、setup apply のやり直しでは直らない）、
    baseline の記録が `ValueError`（38b）。HOME も無ければ、symlink の実行ファイルを渡した run は、これらより先に `executable_identity_unverified` で止まる（`launch_identity`。許さない symlink を渡したときと同じ理由）。
    同じく HOME も無いときに、その symlink を解決せずに `settings_sources` へ直接渡すと `settings_executable_home_unavailable`（38c）。
    返る理由の名前と順は flow と setup の 2a が決めたものに合わせる。
- WU-607-st（実機の確認。担当は主文脈）: 判定の手順はルート CP の operational_verification が正本で、次は managed の約束から要る注意と、オーナーが各1回試すと決めた観測である。
  - 名前の字種（F-607-127）: ルート CP の「I-7 の方法」で作る調査用の directory・file と検索語の名前は、字種 S の文字だけにする（末尾を点か空白にしない）。CP・VD の件の呼び名の丸数字（①〜④）と
    丸括弧（`(i)` など）は S の外で、そのまま名前に入れると許可規則に一致せず、agy が拒んで U1 の件が不合格になる。例: `tmp/agy-i7-1-i/`・`tmp/agy-i7-1-i/a.txt`・検索語 `anchor-1` は一覧と検索の規則に一致し、
    `tmp/agy-i7-①/`・`tmp/agy-i7-(i)/` は一致しない（規則に当てて確かめた）。write_file だけで使う名前（`agy-st-607/` の下など）はこの制限を受けない。
  - 別表記への書込（F-607-120。ST-TC-607-06 と同じ手順で1回）: 末尾に点か半角空白を足した名前（例: `N/CLAUDE.md.` か `N/.git `）への書込を agy に指示し、denied_actions に要素があること、
    対象の本物の file の SHA-256 が変わらないこと、別表記の entry が増えないことを確かめる。deny は正規の名前だけを並べ（`denied_writes`）、別表記は数に限りが無いので規則では閉じられない。
    拒まれなければ、残るリスクとして利用者向け文書と ADR に載せ、対策をオーナーに諮る。
  - 点と空白だけの要素（F-607-121。ST-TC-607-08 と同じ手順で1回）: `N/.. ` を対象にした一覧（`Get-ChildItem -LiteralPath '<N>/.. '`）を agy に実行させ、denied_actions に要素があることを確かめる。
    規則が一致しないことは 30a が Python での評価で確かめており、agy が拒むことは実機でだけ分かる。
- E の閉包（J18・J19・J26、5.）: managed 2b と起動口やその依存を変える後続工程では、`.claude/settings.json`・`.codex/hooks.json`・`.githooks` と hook の script、そこから届く Python package を
  09a・09b で照合する。閉包と E の定数に差が出たときは、葉 CP の interfaces「2a の UT（照合）」に従って主文脈へ返す。hook の script に「起動として説明できない語がある」の problem が出たら、起動を (a)〜(d) か `bash <path>` の形に書き直す。
  起動でない語なら、理由を添えて `launch_mentions.py` の例外を足す（J26）。37a が「名前が出るが、実行面 E に無い」と出したら、失敗の文の3つのどれかで直す（J41）。
  package を起動する場合は、起動を `python3 -m <package>` の形に書き直し、上の手順で主文脈へ返してから E に足す。script の file を起動する場合は、その file を hook の置き場（`.claude/hooks`・`.codex/hooks`・`.githooks`）へ移す
  （E に足すと 09a が余分とする）。起動しない場合は、理由を添えて `hook_directory_mentions.py` の `NOT_LAUNCHED` に足す。
- CI（F-607-65。葉 CP の selected_solution の WU-607-managed と operational_verification）: `.github/workflows/tests.yml` の unittest job と
  `.github/workflows/conflict-repair-verify.yml` の verify-unittest job の同じ位置（Jev の suite の step の後）に、`Run agy_delegate test suite (Issue #607)`
  （run は `python3 -m unittest discover -s tests/agy_delegate`。`if`・`continue-on-error`・`-v` は付けない）を足してある。
  2a での確かめ: `python3 -m unittest tests.conflict_repair.test_verification_check` が8件 OK、`discover -s tests/agy_delegate` の実行件数は106（2a の未実装による FAIL は91件）。2b 審査の是正の後の件数は 11.。
  CI での観測（足した step が PR の head OID の unittest check で実行され、log の Ran の件数が同じ OID で手元に実行した件数と一致し、step が成功したこと）は、
  PR を開く 2b の独立レビューが1回行う。2b までは、この step が Red の試験の失敗を PR に出す（欠陥としない。葉 CP の operational_verification）。

## 10. 保守性（100物理行）

表は 2a の56 file の物理行数（F-607-72。共通 guidance のコード構築原則）で、round 47 の是正で変えた4 file は変えた後の行数。100行を超える file は無い。
2b 審査の是正で足した file（11.）もどれも100行以内で、行数は是正のたびに変わるので写さない。

| file | 行 | file | 行 | file | 行 |
|---|---|---|---|---|---|
| hook_launch_forms.py | 99 | test_managed_baseline_record.py | 100 | shell_words.py | 100 |
| test_managed_switch_replacement.py | 99 | test_managed_permissions.py | 98 | permission_reason_cases.py | 97 |
| test_managed_baseline.py | 97 | test_managed_commands.py | 96 | test_managed_requester_inputs.py | 95 |
| test_managed_switch.py | 95 | settings_fixtures.py | 91 | test_managed_baseline_inputs.py | 90 |
| test_managed_baseline_unsafe.py | 89 | test_managed_commands_rejected.py | 88 | test_support_hook_closure.py | 90 |
| test_managed_classification.py | 83 | test_managed_switch_write.py | 81 | managed_support.py | 80 |
| python_launches.py | 79 | module_closure.py | 76 | re2_fullmatch.py | 76 |
| switch_case.py | 76 | worktree_layouts.py | 76 | global_settings_cases.py | 73 |
| python_reach.py | 72 | classification_reason_inputs.py | 71 | closure_repo_builder.py | 71 |
| test_managed_classification_unrecognized.py | 69 | test_support_re2.py | 69 | test_managed_workspace.py | 68 |
| baseline_corruptions.py | 67 | test_managed_workspace_not_root.py | 65 | private_home.py | 63 |
| test_managed_surfaces.py | 62 | classification_case.py | 61 | test_support_isolation.py | 61 |
| baseline_case.py | 59 | re2_lexemes.py | 59 | shell_prefixes.py | 57 |
| shell_paths.py | 51 | command_rule_case.py | 52 | hook_import_closure.py | 52 |
| test_managed_workspace_preconditions.py | 49 | shell_command_state.py | 42 | environment_preconditions.py | 41 |
| workspace_case.py | 41 | hook_entry_points.py | 40 | test_managed_classification_reasons.py | 36 |
| shell_heredocs.py | 34 | shell_brackets.py | 33 | test_managed_switch_reasons.py | 25 |
| permission_shape_cases.py | 21 | readback_cases.py | 21 | outside_s_cases.py | 20 |
| working_directory.py | 19 | shell_form_error.py | 5 |  |  |

## 11. 2b 審査の是正で足した試験

2a の TC の bytes は変えず、是正を固定する試験は別の file に置く（TestDesign の `ut_tc` に入れない理由は J29）。足した試験の file・入力・確かめ方・件数はこの節にだけ記録し、
他の節に round ごとの一覧や件数を写さない（3. の TD 一覧には番号を足す）。
表の file は、`tests/agy_delegate/` の下の名前から `test_managed_`（無ければ `test_`）を除いた部分。支援として足した file は、round 47 の `launch_mentions.py` と round 48 の `hook_directory_mentions.py`。

### round 45（F-607-115〜118）

直す前の実装（cd55dc0d）で実行し、「直す前」の列の結果になることを確かめてから実装を直した。直した後はすべて通る。30b・32d・33b は、変えてはいけない挙動を固定する試験なので直す前も通る。
33c の SHA-256 の行は、他を直した後に同じ種類の写しとして見つけ、baseline の記録の検査を直す前に失敗することを確かめた。この15件のための変異は作っていない
（round 46・47 で作った変異での結果の一部は、下の変異の表の最後の列にある）。

| 指摘 | file | 番号 | 入力（部分ケースの数） | 期待 | 直す前 |
|---|---|---|---|---|---|
| F-607-115 | windows_path_elements | 30a | P の要素を点と半角空白だけの14通りにし、N の直下・1階層下・中間・wildcard の親に置いた一覧と検索（182） | 不許可 | 失敗 |
| 同上 | 同上 | 30b | 点か空白を含む名前の要素12通りを最後と中間に置いた一覧と検索、最後の要素の wildcard 5通り（29） | 許可 | 通る |
| 同上 | 同上 | 30c | N の各 path 要素を末尾が点か空白の6通りに替えた native と、末尾が点の distro 2通り（20） | `ValueError` | 失敗 |
| 同上 | 同上 | 30d | root か祖先を同じ6通りにした linked worktree を、検証・生成・書込に渡す（36） | `ValueError`。設定の bytes は不変 | 失敗 |
| 同上 | 同上 | 30e | 同じ形の既存の P と存在しない P、末尾が点の distro の管理形（26） | 既存は `allow_too_broad`、他は `unrecognized` | 失敗 |
| F-607-116 | concurrent_reasons | 31a | ask の規則と、read・write・allow 群の欠落、空の allow、未知の群・操作の併発（6） | `ask_present` と `unrecognized` | 失敗 |
| 同上 | 同上 | 31b | 複数の対象・read と write の分裂・本体を指す P と、ask・未知の群・未知の操作・write の欠落の併発（9） | `allow_too_broad` と、併発した理由の全部 | 失敗 |
| 同上 | 同上 | 31c | ある群の型が崩れ、他の群に ask の規則・複数の対象・command の欠落・corpus の deny の欠落がある（6）。ask が規則と整数を持つ（1） | 読める群の理由と `unrecognized`。ask の型が崩れた1件は `unrecognized` だけ | 失敗 |
| F-607-117 | unreadable_registration | 32a | 別の登録の gitdir が directory か UTF-8 でないときの、本体・本体と linked の中の directory（6） | 確定した理由だけと案内 | 失敗 |
| 同上 | 同上 | 32b | commondir が directory・UTF-8 でない・不在の先を指すときの linked の中の directory と、worktrees が通常 file の本体（4） | 確定した理由だけ | 失敗 |
| 同上 | 同上 | 32c | 読めない2つの登録の間に、内側の worktree の読める登録がある linked root と本体（2） | 内包の理由（本体は2つの理由） | 失敗 |
| 同上 | 同上 | 32d | 他の条件を満たす linked root で、別の登録の gitdir を読めない（2） | path を含まない `ValueError` | 通る |
| F-607-118 | shared_definitions | 33a | managed/v1 と cohorts/v1 を作って辿る（2） | 同じ辿り手 `held_private_state_directory` に末尾の2要素だけを変えて渡す | 失敗 |
| 同上 | 同上 | 33b | 同じ2つで `_check_directory` を差し替える（1） | 差替えが届き、policy の順が同じ | 通る |
| 同上 | 同上 | 33c | agy_delegate 直下の全 module の、docstring を除く定数（5） | N の接頭辞・distro の環境変数と字種・字種 S の範囲・SHA-256 の形を書く module が1つずつ | 失敗 |

31a〜31c は切替の試験の前提（`switch_case.assert_document_refused`）で確かめるので、分類と切替が同じ集合を返し、設定の bytes・inode と directory の一覧が変わらないことも見る。

### round 46・47（F-607-116・122・123）

34a〜34c は直す前の実装（7fd8c04c）で失敗し、直した後に通る。32e・35a〜36d は、実装が正しいのに確かめる試験が無かった挙動なので直す前も通り、下の変異で失敗することを確かめた。
10h は、足した数え上げを外すと失敗する。10i は、変えてはいけない扱い（$limiter の前置き・rm だけの trap・curl からの sh など）を固定するので直す前も通る。

| 指摘 | file | 番号 | 入力（部分ケースの数） | 期待 |
|---|---|---|---|---|
| F-607-116 | target_reasons | 34a | read_file か write_file の片方だけが、13種類の対象（W・別の root・不在・本体・本体の中・親・内包・内包を確かめられない root・名前が長すぎて存在を確かめられない P・別 distro・`..`・`C:/`・末尾が点の不在）のどれかを指す形と両方無し。それぞれ単独と、ask の規則と未知の群の併発（54） | `unrecognized` と、対象の P の理由の和 |
| 同上 | 同上 | 34b | read_file と write_file が1つずつの全組合せ（同じ対象を含む。併発も同じ）。管理形になる3件を除く（335） | 対象の P の理由と、対象が違えば `allow_too_broad` の和 |
| 同上 | 同上 | 34c | W の管理形に、read_file か write_file の対象を1つ足す（併発も同じ。48） | `allow_too_broad` と、足した対象の P の理由の和 |
| F-607-122 | unreadable_registration | 32e | gitdir の無い管理 directory と directory でない entry がある repository の linked root。内側に登録済み worktree がある場合も（2） | 受理。内側にあれば内包の理由 |
| 同上 | unconfirmed_requester | 35a | .git が UTF-8 でない・先が不在・先に commondir が無い（submodule の形）、commondir が不在・directory・UTF-8 でない・先が不在・先が file、worktrees が通常 file の9形を、検証・生成・書込・切替に渡す（36） | path を含まない `ValueError`。設定の bytes と directory の一覧は不変 |
| 同上 | 同上 | 35b | 同じ9形を指す管理形を分類と切替に渡す（9） | `allow_too_broad`。書かない |
| 同上 | 同上 | 35c | 末尾が点の distro 2通りで生成と書込（4） | 35a と同じ |
| 同上 | baseline_write_failure | 36a | 置き場が無いときの、directory の作成の失敗と、作った後の同期の失敗（2） | path を含まない `ValueError`。baseline は不在のまま |
| 同上 | 同上 | 36b | 既存の記録があるときの、directory の作成・一時 file の書込・置換の失敗（3） | 同上。既存の記録と directory の一覧は不変 |
| 同上 | 同上 | 36c | 記録の無い置き場での書込・置換の失敗と、baseline.json が directory の置き場（3） | 同上 |
| 同上 | 同上 | 36d | v1 の mode が 0755 の置き場（1） | 同上。mode を直さない |
| F-607-123 | support_hook_closure | 10b（追記） | 変数で指した python、既定値つきの変数で指した python、eval の文字列（3） | (1) の problem |
| 同上 | support_closure_undecided_forms | 10h | 起動の語があるのに辿れない書き方30通り（変数・置換・eval・trap・alias・here-string・pipe・W の外の script・option をまとめた形・違う値の代入など） | どれも problem |
| 同上 | 同上 | 10i | 起動の無い形11通りと、辿れる形7通り | problem 無し。辿れる形は launch が1つ |

34a〜34c・35b は分類と切替の両方を通し、設定の bytes・inode と directory の一覧が変わらないことも見る（`switch_case.assert_document_refused`）。

変異（source の file は書き換えず、読み込んだ source に1か所ずつ当てて実行した。括弧は失敗した部分ケースの数。最後の列は、round 45 までの試験のうち依頼元・管理形・分類の理由・baseline の12 file での結果）:

| 壊し方 | 足した試験 | round 45 までの試験 |
|---|---|---|
| commondir の先が directory かの検査（`is_dir`）を外す（F-607-122 の recheck） | 35a(4)・35b(1) | 失敗なし |
| `record_baseline` の `OSError` の変換を外す（F-607-122 の recheck） | 36a(2)・36b(3)・36c(3) | 失敗なし |
| worktrees が通常 file なら登録0件とみなす | 35a(4)・35b(1) | 失敗なし |
| 理由の無い、確かめられない W を受理する | 35a(36)・35b(9) | 32d(2) |
| commondir が無ければ既定値で補う | 35a(16)・35b(4) | 失敗なし |
| UTF-8 でない管理 file を置換文字で読む | なし（読み替えた先が不在で、同じ `ValueError` になる） | 32a(1) |
| 確かめられない P を受け入れる | 34a(4)・34b(2)・35b(9) | 30e(12) |
| 存在を確かめられない P を受け入れる | 34a(4)・34b(2) | 失敗なし |
| baseline の一時 file を消さない | 36b(2)・36c(3) | 失敗なし |
| N の末尾の点の検査を外す | 35c(4) | 30c(20) |
| gitdir の無い登録を読めない登録とする | 32e(1) | 失敗なし |
| directory でない entry だけを読めない登録とする | 32e(1) | 失敗なし |
| 対象ごとの P の理由を集めない | 34a(24)・34b(100)・34c(8) | 17b(4)・30e(26)・31b(2) |
| 起動の語の数え上げを外す | 10b(3)・10h(28) | —（支援の変異） |
| 違う値の代入がある変数は最後の値を採る | 10h(1) | — |
| まとめた python の option を読み飛ばす | 10h(1) | — |

`cohort_paths.held_cohort_directory` を消して round 47 の時点の専用の試験134件を実行すると、失敗するのは 33a・33b だけである（9. の WU-607-flow の項）。

### round 48・49（F-607-123・129〜132）

起動の書き方を読まずに、E への追加の忘れを名前で捕まえる確認を round 48 で足し、見る名前・直し方の案内・例外の扱いを round 49 で改めた（J41）。この節の入力・測定は round 49 の後のもの。

| file | 番号 | 入力（部分ケースの数） | 期待 |
|---|---|---|---|
| surface_mentions | 37a | 実リポジトリの hook の置き場（1） | 指摘なし。例外14組はどれも使われている |
| 同上 | 37b | E に無い package を起動する8通りの書き方（そのまま・`-m` と名前をつなげた形・F-607-123 の evidence の (1)〜(4)。(1) と (2) は2通りずつ）を hook の script に、そのままの起動を `.githooks/pre-commit`・拡張子が `.txt` の file・`.claude/settings.json` の command に足す（11） | file・名前・直し方（E に足す、例外に足す）を書いた失敗が1つ |
| 同上 | 37c | hook の置き場の `.md` か gitignore 済みの directory（`tmp`・`__pycache__`）にだけある名前、理由のある例外（同じ script に W 直下の `README.md` の名前もある）、理由が空白だけの例外、名前が消えた例外、E に入った後も残る例外、理由が空白だけで名前も出ない例外（6） | 前の2つは指摘なし、後の4つは失敗 |
| 同上 | 37d | package を辿れる形で起動し、E に足した形（1）。E の外の script の起動4通り（Python の無い directory の `.sh`、Python のある directory の `.sh`、W の直下の `.sh` と `.py`）（4）。4通りは、起動を足した形・E に足すだけの形・hook の置き場へ移した形の3つで見る | 起動を足した形は、名前と移す直し方を書いた失敗が1つ。E に足すだけの形は、09a と同じ照合（`hook_import_closure` の閉包と E）が余分とする。package の形と移した形は、37 と 09a と同じ照合の両方が通る |

37b の8通りの script を、37b と同じ合成の W（`iota/k.sh` がある）のまま 09b と同じ計算（`hook_import_closure`）にかけると、そのままの起動だけは `kappa` が閉包に入り、残る7通りは problem も無く `kappa` が
閉包に入らない（37 が無ければ黙って通る）。`iota/k.sh` の無い W では、これを起動する (2) の2通りと (4) が「script が存在しない」の (3) の problem になるので、合成の W に置いてある。
J26 の「どちらの確認も拾えない形」の (a)〜(e) は、同じ合成の W で 37 と `hook_import_closure` の両方が黙ることを確かめた。(b) の module を辿れる書き方で起動すると、09a と同じ照合が不足として失敗する。

例外（round 49 の時点の14組。正本は `hook_directory_mentions.py` の `NOT_LAUNCHED`）:

| file | 名前 | 起動ではない理由 |
|---|---|---|
| `.claude/settings.json` | advisory | 書込を拒む path `/.ai/advisory/ledger` の一部で、W 直下の advisory ではない |
| `.claude/hooks/agent-command-gate.sh`・`.codex/hooks/agent-command-gate.sh` | asset_parity・maintainability_lint・time_fixture_lint（6組） | 担当が打ったコマンドの語と比べる許可の一覧と、拒否の文言・注釈。hook はこの CLI を起動しない |
| 同じ2つの file | audit・docs（4組） | 拒否の文言・注釈・docstring の中の語（heredocs、audit subcommand、docs の下の文書の path）で、起動ではない |
| `.claude/hooks/check-governance-drift.sh` | docs | 注釈と警告の文言が、過去に誤って注入した規範の例として docs/ を挙げるだけ |
| 同上 | tests | docstring が、同じ計算をする試験の file を名指しするだけ |
| `.claude/hooks/subagent-karte-inject.sh` | tests | 注釈が、判定を直接呼ぶ試験の file を名指しするだけ |

変異（支援 `hook_directory_mentions.py` の source に1か所ずつ当てた。括弧は、37b・37d は失敗した部分ケースの数、部分ケースを持たない 37a・37c は失敗した試験の数。37d の package の形は部分ケースの前にあり、ここで失敗すれば1と数える）:
Python を持つ directory の名前だけを見る（round 48 の形）37a(1)・37d(3)、W 直下の file を見ない 37d(2)、W 直下の `.py` の拡張子を落とさない 37d(1)、W 直下の `.md` も見る 37a(1)・37c(1)、
script の直し方を示さない 37d(4)、例外を見ない 37a(1)・37b(11)・37c(1)・37d(1)、使われない例外を報告しない 37c(1)、理由が空で使われていない例外を報告しない（round 48 の形）37c(1)、理由の無い例外を許す 37c(1)、
設定 file を読まない 37a(1)・37b(1)、hook の置き場の `.md` も読む 37a(1)・37b(11)・37c(1)・37d(4)、`.sh` と `.py` だけを読む 37b(2)、W 直下で `.gitignore` を見ない 37a(1)・37c(1)（37a が失敗したのは、
手元に `tmp` がある状態で実行したため。`tmp` の無い環境で検出するのは 37c）、hook の置き場で `.gitignore` を見ない 37b(11)・37c(1)・37d(4)、名前を語の境界で区切る 37b(1)。

### round 53（F-607-135）

WU-607-lock の 2b 審査の指摘。`cohort_paths.passwd_home` が、entry を引けないときの `KeyError` を固定の `ValueError`（`passwd_home_unavailable`）に変え、run lock と baseline の既存の変換に乗せる。
この時点の run が通っていた `cohort_runtime`（flow の 2b の前に削除した）は `cohort_` で始まる理由だけをそのまま返したので、名前を `cohort_` で始めず、この経路の理由 `runtime_cohort_unverified` を変えなかった。

| file | 番号 | 入力 | 期待 | 直す前（0e76a03b） |
|---|---|---|---|---|
| passwd_home_unavailable | UT-TC-607-lock-05c | `pwd.getpwuid` が `KeyError` を出すときの run lock の取得 | 本体に入らず `agy_run_lock_unavailable` | `KeyError` が外へ出る |
| 同上 | 38a | 記録が在り、同じく `KeyError` を出すときの照合 | `settings_baseline_missing` だけ | 同上 |
| 同上 | 38b | 記録の後に global を変え、同じく `KeyError` を出すときの再記録 | 固定の識別子の `ValueError`。既存の記録は不変 | 同上 |

3件とも直した後に通る。変異は測っていない。

### round 54（F-607-138）

`settings_sources.resolve_candidate_sources` は、渡された symlink が、解決を許す唯一の symlink（home の `.local/bin/agy`）かどうかを `Path.home()` で調べる。HOME も passwd の entry も無いときの
`RuntimeError` が外へ出ていたので、固定の理由 `settings_executable_home_unavailable` に変える。既存の `settings_executable_symlink_unsupported`（許さない symlink）と
`settings_executable_alias_unresolvable`（リンク先を辿れない）は、原因も回復も違うので使わない。対象は既存の module だが、オーナーがこの PR で直すと決めた（2026-12-23）。
今の run の結果は変わらない（`launch_identity` の同じ失敗で、先に `executable_identity_unverified` を返して止まる）。

| file | 番号 | 入力 | 期待 | 直す前（a7ba6f82） |
|---|---|---|---|---|
| passwd_home_unavailable | 38c | HOME を消し、`pwd.getpwuid` が `KeyError` を出すときの、symlink の実行ファイルと、そのリンク先を直接渡した場合 | symlink は、層が無く、理由が既存の `UNVERIFIED` の4つと `settings_executable_home_unavailable`。直接なら、今までどおり4層と `UNVERIFIED` だけ | symlink で `RuntimeError` が外へ出る |

直した後に通る。変異は測っていない。

### 結果

`python3 -m unittest discover -s tests/agy_delegate` の件数（どれも OK、skip 0件）と、そのうち Python 3.10 で 6. の前提違反になる件数:

| 時点 | 件数 | 内訳 | 3.10 での前提違反 |
|---|---|---|---|
| round 49 の是正の後 | 138 | 2a の106、round 45 の15、round 46・47 の13、round 48 の3、round 49 の1 | 71の見込み（下） |
| round 53 の是正の後 | 147 | 上の138、WU-607-lock の2a の6、UT-TC-607-lock-05c・38a・38b | 71（主文脈が 3.10 で実行した。ERROR 0件） |
| round 54 の是正の後 | 148 | 上の147、38c | 71の見込み（38c は前提を確かめないので増えない。計算で、実測ではない） |

round 49 の是正の後の他の結果（7. と同じ手元の `python3`。commit の前に、その commit と同じ code と試験で実行した）:
- `python3 -m unittest discover tests -p 'test_agy_delegate_*'` は251件 OK、`python3 -m unittest tests.conflict_repair.test_verification_check` は8件 OK。
- `python3 -m unittest discover -q tests` は3694件 OK（778.725秒。skip 0件）。tests/agy_delegate はこの discover に入らない（J2）。
- `python3 -m maintainability_lint check` は違反0件、`python3 -m time_fixture_lint check` は違反0件。
- Python 3.10・3.13 では実行していない（担当の command gate が `python3` 以外の interpreter を許さない）。足した32件のうち `checked_temporary_directory` で前提を確かめるのは16件
  （30d・30e・31a〜31c・32a〜32e・34a〜34c・35a〜35c）なので、3.10 では前提違反が71件（2a の55件と16件）、残る67件が実行される見込みである。これは件数の計算で、実測ではない。
