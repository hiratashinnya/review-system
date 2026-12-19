# UT-TD-607-managed

Issue #607 の work unit **WU-607-managed** の単体テスト設計（工程2a）。対象は、依頼元の検証、管理形と許可コマンドの生成、
実行面 E と指示文 G の定数、現在の設定の分類、設定の書込と読み直し、baseline の読み書きと照合である。
どれも新しい module に置く（葉 CP の work unit の記述）。

- 入力: 葉 CP `agy_delegate/change_plan/CP-607.toml`（id `CP-607-agy-delegate`、SHA-256 `62ae741cad97e5f33eced243e2a2bfd161b8bb3323fe4a770619011d69838c25`）。
  ルート CP `change_plan/CP-607.toml`、VD `verification_design/VD-607.toml`・`agy_delegate/verification_design/VD-607.toml`、
  ADR `agy_delegate/adr/ADR-20261205-agy常用化のため安全設計を7点見直す.toml`。
- 著作: test-writer の代行（Claude 実行者。Codex 実行者が利用上限で止まったための切替。Issue #607 のコメント 7860341680 の「2.」）。
- TC: `tests/agy_delegate/test_managed_*.py` の7件。支援 module（TC ではない）は同じ directory の他の `.py`。
- Red ログ: `agy_delegate/verify/logs/UT-RED-607-managed-<TC の stem>.txt`。TestDesign: `test_design/TD-607-managed.toml`。

## 1. 範囲外（他の work unit の担当）

| 対象 | 担当 | 理由 |
|---|---|---|
| run lock の取得と解放（`agy_run_lock_busy`） | WU-607-lock | 葉 CP の work unit の範囲 |
| runner・runtime・verified_process・cli・types・records・workspace_batch への組込み、`run`/`inspect` の CLI、`run_in_order`、workspace lock の待機の廃止、実行記録の欄、会話の継続の印、実行ファイルの同一性、Windows helper（`agy_process_still_running`）、既存テストの改訂、校正 proof の削除、IT-TC-607-01 | WU-607-flow | 同上。葉 CP の failure_behavior の「W/.git が directory の W で run と inspect を呼ぶ 2a の UT」（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）も、CLI と runner の組込みを伴うのでここ（主文脈が確認済みの読み）。この WU では判定の元の `workspace_reasons`・`workspace_guidance` で固定する |
| setup backup・setup apply の CLI | WU-607-setup | 同上。この WU の `write_managed_permissions`・`record_baseline` を使う |
| README・`.ai/agents/agy-delegate.md` の一覧（E・G・許可コマンド）と実装の定数の照合 | WU-607-docs | ルート CP の interfaces。照合の元の定数はこの WU が固定する（3. の表） |
| 実機の確認（ST） | WU-607-st | ルート CP |

## 2. interface 契約（2b の実装者はこの名前と形で作る）

CP は module と関数の名前を決めていない（「新しい module に置く」）。試験が import するので、ここで固定する。
後続の WU（flow・setup・docs）の 2a と 2b もこの名前を使う。戻り値の型名は固定せず、属性・要素だけを固定する。
理由は `^[a-z0-9_]+$` の固定の識別子（規則の文字列・home・path を含めない）で、重複の無い tuple か list。

| module | 公開名 | 形と約束 |
|---|---|---|
| `agy_delegate.managed_workspace` | `workspace_reasons(workspace: Path)` | 依頼元の理由の列。満たせば空。`workspace_is_main_worktree`（W/.git が directory）・`workspace_not_linked_worktree`（W/.git が「gitdir: 」で始まる通常 file でない）・`workspace_contains_other_worktree`（W 以外の登録済み worktree が W の内側にある）。複数なら全部。git を起動せず、W の中に何も作らない。前提を満たさない入力（相対・存在しない・symlink の別名・`..`・字種 S の外）は受け付けない（`ValueError` か空でない理由。どちらかは固定しない） |
| 同上 | `workspace_guidance(reasons)` | `workspace_is_main_worktree` か `workspace_not_linked_worktree` を含むとき、固定文の列（`git worktree add`・`--workspace`・`linked worktree` を含み、絶対 path を含まない。2つの理由で同じ文） |
| `agy_delegate.managed_surfaces` | `EXECUTION_SURFACE_PATHS` | 実行面 E（W の root からの相対名。Python package と `.git`・`.claude`・`.codex`・`.githooks`） |
| 同上 | `AGENT_INSTRUCTION_PATHS` | 指示文 G の7件 |
| `agy_delegate.managed_commands` | `read_only_command_rules(native_root: str)` | (一覧の規則, 検索の規則) の2つの正規表現本体（`command(regex:` と `)` を除く）。並びは固定しない |
| 同上 | `READ_ONLY_COMMAND_NAMES` | `Get-ChildItem` と `Select-String`（WU-607-docs が README の許可コマンド一覧と照合する正本の定数） |
| `agy_delegate.managed_permissions` | `managed_permissions(workspace: Path)` | `{"allow": [...], "ask": [], "deny": [...]}`。N は `//wsl.localhost/<WSL_DISTRO_NAME>/<W の path>`。不正な W と distro の不在は `ValueError` |
| `agy_delegate.managed_classification` | `classify_global_permissions(settings_path: Path)` | 属性 `reasons`（管理形なら空）・`write_root`（管理形のときの依頼元 P の WSL path。そうでなければ `None`）・`settings_sha256`（読めた bytes の SHA-256。読めなければ `None`）。書かず、子プロセスを起動しない |
| `agy_delegate.managed_switch` | `write_managed_permissions(settings_path, workspace)` | 現在の分類に依らず permissions だけを W の管理形にして書き、読み直す（setup apply 用）。成功は空、読み直しの不一致は `settings_global_write_unverified` |
| 同上 | `switch_managed_permissions(settings_path, workspace)` | 現在がある依頼元の管理形でなければ書かずに分類の理由を返す。既に W の管理形なら書かない。そうでなければ書いて読み直す（run 用） |
| `agy_delegate.managed_baseline` | `baseline_path()` | `<passwd の home>/.local/state/agy-delegate/managed/v1/baseline.json` |
| 同上 | `record_baseline(global_path, project_path, shared_path)` | baseline を書いて内容（dict）を返す。書けないとき・global を読めないときは `ValueError` で何も書かない |
| 同上 | `baseline_reasons(global_path, project_path, shared_path)` | 照合の理由の列。一致なら空 |

依存の約束（試験の fixture が前提にする）: baseline の home は `pwd.getpwuid(os.getuid()).pw_dir` を module 属性として引き（`HOME` は使わない）、
directory の検査は `agy_delegate.cohort_paths._check_directory` を呼出しの時点で module から引く（既存 fixture と同じく、試験は祖先の検査だけを外す）。

## 3. TD 一覧

種別: 正=正常、境=境界、失=失敗、冪=回復・冪等。ST/IT は VD の対応。CP の節は葉 CP。

| TD | 内容 | 葉 CP の節 | VD | 種別 | TC（file） |
|---|---|---|---|---|---|
| 01 | 条件を満たす linked worktree root は理由なし。外側の worktree の追加では止まらない。実 git の配置でも同じ | selected_solution 依頼元・I7 | ST-TC-607-05 | 正・境 | 01a〜01c（workspace） |
| 02 | 本体の作業ツリーは `workspace_is_main_worktree` と固定の案内。中に worktree があれば両方の理由 | selected_solution 本体の作業ツリーからの起動の防止・failure_behavior | ST-TC-607-05 | 失 | 02a〜02c（workspace） |
| 03 | 本体・linked の中の root でない directory、repository の外、`.git` が「gitdir: 」で始まらない file・symlink は `workspace_not_linked_worktree` | selected_solution 依頼元・failure_behavior | ST-TC-607-05 | 失・境 | 03a〜03c（workspace） |
| 04 | 祖先の root は `workspace_contains_other_worktree`、子孫の root でない directory は2つの理由、内側の root は理由なし（F-607-51 の祖先と子孫） | selected_solution 1回の呼出しの複数の依頼 (1)・failure_behavior | ST-TC-607-11 | 失 | 04a〜04b（workspace） |
| 05 | 相対・存在しない・symlink の別名・`..`・字種 S の外の依頼元は受け付けない | invariants I2・I4 | なし（単体の前提） | 失 | 05a〜05b（workspace） |
| 06 | 依頼元の検証は W の中に何も作らず、子プロセスを起動しない | invariants I2・interfaces run lock の「lock の前に依頼元の中に作るもの」 | なし（I2 の単体の性質） | 正 | 06a（workspace） |
| 07 | G は CP の7件と一致 | interfaces 指示文 G の 2a の UT | ST-TC-607-14（文書との一致の正本） | 正 | 07a（surfaces） |
| 08 | E の形（相対・重複なし・4件を含む・G と交わらない） | interfaces 実行面 E | ST-TC-607-14 | 正・境 | 08a（surfaces） |
| 09 | E の Python package が起動口からの import 閉包と集合として一致（期待は閉包。19件を書かない）。閉包を求められること | interfaces 2a の UT（照合） | なし（CP の機械照合） | 正・失 | 09a・09b（surfaces） |
| 10 | 閉包の計算の支援の自己検査（(a)〜(d) の受理と辿り方、(1)〜(5) の失敗） | interfaces script の辿り方・閉包の求め方・子プロセスの module・2a の UT (1)〜(5) | なし（試験の支援） | 正・失 | 10a〜10f（surfaces） |
| 11 | 許可: 一覧の24通り、N と N 配下、検索語と最後の要素の wildcard、コマンド名の定数 | interfaces 読み取り専用コマンドの許可 | ST-TC-607-08・ST-TC-607-13 | 正・境 | 11a〜11d（commands） |
| 12 | 不許可: CP が挙げる形、並び・重複・併用・未知のパラメータ・2つ目の path、S の外の文字、wildcard の位置、兄弟、前後の文字 | 同上の 2a の UT | ST-TC-607-08 | 失・境 | 12a〜12e（commands） |
| 13 | 規則は RE2 互換、N だけから決まり、N を escape する | 同上 | ST-TC-607-08 | 境 | 13a〜13c（commands） |
| 14 | 管理形の allow・ask・deny の集合が CP の形と一致（corpus・E・G の deny を含む） | interfaces 管理形・I4 | ST-TC-607-06・07・08 | 正 | 14a〜14c（permissions） |
| 15 | 生成は W だけに依る。不正な W・distro の不在は `ValueError` | selected_solution 管理形・I4 | ST-TC-607-07 | 失・冪 | 15a〜15c（permissions） |
| 16 | 管理形の分類（W・別の P・存在しない P、群ごとの集合での比較、permissions の無い・空） | selected_solution run ごとの切替・interfaces 比較 | ST-TC-607-10 | 正・境 | 16a〜16d（classification） |
| 17 | 各理由（ask・allow_too_broad・command・corpus・E の各要素・G の各要素・unrecognized・unreadable_or_invalid） | failure_behavior | ST-TC-607-10（s1〜s4） | 失 | 17a〜17g（classification） |
| 18 | 全理由を返す・書かない・時刻と worktree の追加で変わらない | failure_behavior 冒頭・I7 | ST-TC-607-10 | 正・冪 | 18a〜18c（classification） |
| 19 | 書込は permissions だけを置き換える（permissions の無い global を含む）。JSON でない global には書かない | I3・selected_solution run ごとの切替 | ST-TC-607-05 | 正・失 | 19a〜19c（switch） |
| 20 | 切替: 別の P から W へ。既に W なら書かない（2回目も）。管理形でなければ書かず分類の理由 | selected_solution run ごとの切替 | ST-TC-607-05・ST-TC-607-11 | 正・冪・失 | 20a〜20d（switch） |
| 21 | 置換は同じ directory の一時 file から。失敗時は元が残り一時 file が残らない | I3 | なし（単体の性質） | 正・失 | 21a〜21b（switch） |
| 22 | 読み直しが W の管理形と違えば `settings_global_write_unverified`、自動では戻さない | failure_behavior settings_global_write_unverified | なし | 失 | 22a（switch） |
| 23 | baseline の置き場（passwd の home）・権限（0600・0700・同 UID）・内容の形 | interfaces baseline | ST-TC-607-12 | 正 | 23a〜23c（baseline） |
| 24 | 照合: 一致、permissions だけ・鍵の順・`useG1Credits:false` の削除は一致。他メンバの変更、project・shared の変化、global を読めない | interfaces baseline・failure_behavior | ST-TC-607-10（s5・s6） | 正・失 | 24a〜24e（baseline） |
| 25 | baseline が無い・壊れている・安全でない → `settings_baseline_missing`（例外にしない） | failure_behavior settings_baseline_missing | なし | 失 | 25a〜25c（baseline） |
| 26 | 再記録は置換。書けない・global が JSON でないときは何も書かない。設定 file を変えない | interfaces baseline・I8 | ST-TC-607-12 | 冪・失 | 26a〜26c（baseline） |

IT-TC-607-01（U3 (2)）は WU-607-flow の 2a で `tests/agy_delegate/` に置く（葉 CP の operational_verification）。

## 4. 試験が固定した判断（CP が沈黙・曖昧な点）

| # | 選んだ読み | 根拠 | 代替案 | 実装が違う選択をしたときの影響 |
|---|---|---|---|---|
| J1 | module と関数の名前は 2. の表 | CP は「新しい module に置く」だけ。`managed_` の接頭辞で責務を揃え、分類と書込を別 module にした（100行の既定） | `managed_settings` に分類と書込をまとめる | 名前が違えば全試験が `implementation_missing` のまま。名前を変えるなら UT-TD と試験の改訂が要る |
| J2 | `tests/agy_delegate/` に `__init__.py` を置かない | 置くと `python3 -m unittest discover tests` が `tests/` を sys.path の先頭に入れ、この directory が package `agy_delegate` として import され、実 package を隠す（`tests/issue_envelope_tests/` が別名にしている理由と同じ）。`tests/jev_hooks/` 等と同じ扱い | 別名の directory（`tests/agy_delegate_tests/`）にする | `discover tests` はこの directory を拾わない。CI で走らせるには `python3 -m unittest discover -s tests/agy_delegate` の step が要る（7. の引き継ぎ） |
| J3 | 前提を満たさない依頼元は `ValueError` か空でない理由のどちらでもよい | CP は前提の検査の形を決めていない（runner 側の既存の拒否は WU-607-flow の改訂試験が持つ） | どちらかに固定する | 空の理由（受理）を返す実装だけが失敗する |
| J4 | 「内側の登録済み worktree」は、W が属する repository（W の .git file の commondir、無ければ最も近い祖先の .git）の `.git/worktrees/*/gitdir` から読む。本体の作業ツリーや root でない directory でも、内側に登録済み worktree があれば理由を足す | CP「登録済み worktree は本体の .git/worktrees/*/gitdir から読む」「複数に当たれば全部を返す」 | 本体の作業ツリー・root でない directory では contains を見ない | 2つの理由の両方を期待する 02c・04a・04b が失敗する |
| J5 | `.git` が symlink、または「gitdir: 」で始まらない file なら root ではない | CP「W/.git が「gitdir: 」で始まる通常 file」 | symlink を辿る | 03c が失敗する |
| J6 | 案内は固定文の列で、2つの理由で同じ文、絶対 path を含まない。contains だけのときの案内は固定しない | CP の interfaces Result.guidance | 理由ごとに文を変える | 02a・02b が失敗する |
| J7 | 許可コマンドの規則は RE2 と Python で意味が同じ構文に限る（lookaround・後方参照・`\Z`・possessive・`\w` `\d` `\s` `\b` `\p`・`\u` の escape・非 ASCII の前の `\` を使わない。日本語は文字そのものを class に書く）。評価は `$`・`\z` を `\Z` に読み替えた `re.search`（先頭と末尾の固定は規則の側に要る） | CP「RE2 互換（lookaround を使わない）で、全体一致」。試験は Python で評価するので、意味が変わる構文を除いた | RE2 の実装で評価する（標準ライブラリに無い） | 13a と、規則を評価する全試験が失敗する |
| J8 | `Select-String -Path` の wildcard は N の後の最後の要素だけ。N 自身に付けた `N*`・`N?` は不可。要素から除くのは `.` と `..` だけ（`...`・`a..b`・`.git` は可） | CP「<P> は N で始まる W 自身かその配下」「最後の要素に * と ? も使える」「. と .. を要素に持たない」。`N*` は N の兄弟に一致する | `N*` を許す | 12d が失敗する（兄弟の directory を検索できてしまう） |
| J9 | `READ_ONLY_COMMAND_NAMES` を足す | ルート CP「README の許可コマンド一覧が実装の許可一覧の定数と集合として一致」の定数が要る | WU-607-docs の 2a で決める | 11d が失敗する |
| J10 | 分類の結果の属性は `reasons`・`write_root`・`settings_sha256`。JSON でなくても読めた bytes の SHA-256 を返す | CP の inspect の出力（settings_sha256） | 読めても不正なら `None` | 17g が失敗する |
| J11 | permissions の無い・空の global は管理形ではない（理由は固定しない）。単一の変更は理由の集合を等しく比べ、対象が複数・条件を満たさない既存の依頼元は `allow_too_broad` を含むことだけを見る | CP の failure_behavior の各項。対象が複数のときは「管理形の2規則」の基準が決まらない | 全部を等しく比べる | 17b は含むことだけを見るので、他の理由が加わっても失敗しない |
| J12 | 余分な deny（未知の構文・依頼元の外・`..`・`//`・`/**`・W の中の別 path・deny の中の `read_file`）と未知の群は `settings_global_unrecognized` だけ | CP「上の分類に当たらない差」。ルート CP の permission_root 試験の改訂の読み | 余分な deny を許す | 17f が失敗する |
| J13 | 書込と切替を別の関数にする。JSON でない global への書込は `ValueError` か理由（どちらでもよいが書かない）。置換の失敗は例外か理由（元が残る）。読み直しは分類で行い、理由は `settings_global_write_unverified` だけ | CP の setup apply（現在の分類に依らず書く）と run（管理形のときだけ切り替える） | 1つの関数に flag を持たせる | 19・20・22 の呼出しが失敗する |
| J14 | baseline の project・shared が無いときは `{"exists": false, "sha256": null}`。`global_other_sha256` は直列化を固定せず、64桁の16進と、鍵の順・空白・permissions・`useG1Credits:false` の削除で変わらないことだけを見る。`recorded_utc` は UTC の ISO8601 | CP「project と shared（それぞれ exists と sha256）」「canonical JSON の SHA-256」 | canonical の直列化（`native_paths.digest_value`）を固定する | 23c・24b が失敗する |
| J15 | `useG1Credits` は厳密な `false` の削除だけを一致とし、`true`・`0`・`"false"`・`null` は変更とする。欠落から `false` を足す向きは試験しない | CP「厳密な false のときは欠落と同じ」は対称な正規化だが、#628 の fixture（`tests/fixtures/agy_delegate/windows_policy_compare.ps1` の defaultCases）は欠落→false を不一致としていた。向きを試験で固定しない | 両方向を固定する | 主文脈への要確認（7.）。実装が対称でも非対称でも試験は通る |
| J16 | 安全でない baseline（0600 でない・hardlink・symlink・v1 が 0700 でない・祖先が symlink・大きすぎる・形の違反）は例外にせず `settings_baseline_missing` を含める。大きさの上限は固定せず 2MiB で試す | CP「baseline が無いか壊れている」。既存 `cohort_private_io` の検査を流用する CP の記述 | 安全でない baseline に別の理由名を付ける | 25b・25c は含むことだけを見る |
| J17 | baseline の home は passwd の home（`HOME` は囮にして使わないことを確かめる） | 既存 `cohort_paths`（HOME の自己申告を使わない）と CP の流用の記述 | `HOME` を使う | 23a・23b が失敗する |
| J18 | 閉包を求められない形 (5) に、CP の列挙と同じ種類の `os.popen`・`os.posix_spawn*`・`__import__` を加えた | 子プロセスの起動・動的 import の同じ種類。実リポジトリの閉包には無い | CP の列挙だけにする | 将来これらが閉包に入ると 09a・09b が失敗する（黙って見落とさない） |
| J19 | `bash`・`sh` に script の operand が無い（`curl ... \| sh` のように標準入力から読む）ときは W の script を起動しないとして辿らず、失敗にもしない。`bash -c` は (3) で失敗にする。shell の (a) の `-m` が W にも標準ライブラリにも無い module なら (1) で失敗にする | `.claude/hooks/install_pkgs/install_pkgs.sh` は network から取った script を sh に渡すだけで W の script ではない（CP「install_pkgs.sh は python3 を起動しない」） | 標準入力の sh も失敗にする | `cat x.sh \| bash` のような W の script の流し込みは見落とす（実リポジトリには無い） |
| J20 | TestDesign の置き場は repo 直下の `test_design/TD-607-managed.toml` | `issue_envelope/README.md`「TD は test_design/TD-<issue>.toml に置く」。WU ごとに分けるため id に `-managed` を付けた | `agy_delegate/test_design/` に置く | どちらも `issue_envelope` の配置検査を通る |

## 5. E の閉包の差

**差は無い。** branch `issue-607-agy-daily-use` の a9e87437 の作業ツリーで、起動口から求めた閉包は CP の19件と集合として一致した
（adr・agent_command_gate・agy_delegate・ai_layout・blocker_gate・branch_source・codex_hook_trust・codex_worktree_exec・draft_display・
dsv2・feedback_ledger・gitgate・guidance_sync・harness_trace・issue_envelope・issue_start・karte・karte_notify・karte_stop_once）。
閉包を求められない形（CP の (1)〜(5)）は0件。

計算（`tests/agy_delegate/hook_import_closure.py`）:
1. 起動口: `.claude/settings.json` と `.codex/hooks.json` の各 `command`、`.githooks/pre-commit`。
2. shell の字句解析（`shell_words.py`）で heredoc・引用・`$(...)`・継続行・注釈・redirect を扱い、単純コマンドに分ける。
   前置き（代入・`exec`・`timeout`・`setsid`・`$limiter` のような変数）を外した先頭の語で、python3 の (a)〜(d)、`bash`/`sh`/直接の path の起動、
   `source`/`.` の読込を取り出す（`hook_launch_forms.py`）。`command -v python3`・注釈・文言の中の python3 は数えない。
3. path は `$CLAUDE_PROJECT_DIR`・`git rev-parse --show-toplevel`・`BASH_SOURCE`/`$0` と `dirname`・`cd ... && pwd` で W の root か script の位置から評価する（`shell_paths.py`）。
4. heredoc は AST で (b)（`sys.path.insert(0, ...)` の後の import）と (d)（標準ライブラリだけ）に分ける。
5. module は import 文（関数の中・相対を含む）を AST で辿り、python を先頭に置く argv の literal の `-m <W の package>` も起動口と同じく加える（`python_reach.py`・`python_launches.py`）。
   `-m` で起動した package だけ `__main__` も辿る（import しただけの package の `__main__` は辿らない）。
6. 3つの hook の directory の下の script のうち辿っても到達しないものも起動口にする（実リポジトリでは0件）。

主な経路（09a の失敗時の message にも経路を出す）: agent_command_gate・issue_start・codex_worktree_exec は `.claude/hooks/agent-command-gate.sh` の heredoc (b)、
agy_delegate は `.codex/hooks/agy-reference-context.py`（(c)）、gitgate は `on-rate-limit.sh` → `setsid bash resume-watcher.sh` → `$limiter python3 -m gitgate`、
guidance_sync は `.githooks/pre-commit`、karte は `karte_notify` 等からの import と `issue_start/subagent_hooks.py`・`karte_notify/hook.py`・
`codex_worktree_exec/review_ingest_process.py` の `-m karte` の argv。`codex_worktree_exec/coverage_parity.py` の `-m unittest` は閉包の外（(4) に当たるが辿られない）。

## 6. fixture と環境

- 依頼元の配置: `worktree_layouts.py` が git の file の形どおりに合成する（本体の `.git/worktrees/<name>/gitdir`・`commondir`、linked の `.git` file）。
  実 git の配置は 01c の1件だけ（`git init`・`git worktree add`。git が無ければ skip）。git は fixture の作成にだけ使い、検証の呼出しの間は子プロセスの起動を失敗にする差替え（`no_child_processes`）の下に置く。
- N の distro は `WSL_DISTRO_NAME=Test.Distro-1` に固定する（`.` と `-` を含め、escape を確かめる）。
- global の settings.json は一時 directory に置く。管理形の期待は CP の形から組み立て、コマンドの正規表現だけ実装（`read_only_command_rules`）から取る。
- baseline の private state は一時 home（`private_home.py`）。passwd の home を差し替え、祖先の所有者の検査だけを外し、`HOME` は別の囮 directory にする。実 home・実 `~/.gemini`・実 `~/.local` に触れない。
- 時刻依存のデータは使わない（`recorded_utc` は UTC の形だけを見る。18c は `time.time` を遠い未来に差し替えて結果が変わらないことを見る）。実時間の待機は無い。

## 7. 2a の時点の結果

実行: `python3 -B -m unittest tests.agy_delegate.test_managed_<x> -v`（repo root で。Python 3.12.3）。各 TC file の終了コードは 1。

| TC file | 試験 | FAIL | 失敗の理由 | 通る試験 |
|---|---|---|---|---|
| test_managed_workspace | 14 | 14 | `implementation_missing: agy_delegate.managed_workspace` | なし |
| test_managed_surfaces | 10 | 3 | `implementation_missing: agy_delegate.managed_surfaces` | 09b と 10a〜10f の7件（支援の自己検査と実リポジトリの閉包の計算。対象の module を使わないので 2a で通る） |
| test_managed_commands | 12 | 12 | `implementation_missing: agy_delegate.managed_commands` | なし |
| test_managed_permissions | 6 | 6 | `implementation_missing: agy_delegate.managed_permissions` | なし |
| test_managed_classification | 14 | 14 | `implementation_missing: agy_delegate.managed_classification` | なし |
| test_managed_switch | 10 | 10 | `implementation_missing: agy_delegate.managed_switch` | なし |
| test_managed_baseline | 14 | 14 | `implementation_missing: agy_delegate.managed_baseline` | なし |

合計80試験のうち FAIL 73件、通る7件。ERROR・収集失敗・skip は0件。各試験は最初に（commands は setUp で）対象を取るので、
未実装は subTest ごとでなく試験ごとに1件の FAIL になる。失敗はすべて対象 module の未実装による AssertionError
（`require_attr` は `ModuleNotFoundError` の名前が対象と一致するときだけ変換する。対象が在って import の中で別の例外が出れば、そのまま ERROR になる）。
既存の試験への影響: `python3 -m unittest discover tests -p 'test_agy_delegate_*'` は 251件 OK。`discover tests` はこの directory を拾わない（J2）。
`python3 -m unittest discover -s tests/agy_delegate` は80件を実行する。

## 8. 参照実装による検証と変異

作業ツリーの外の写し（commit しない）に、CP どおりの最小の参照実装（`managed_*.py` の7件）を置き、7件の TC file がすべて通ることを確かめた。
続けて参照実装を1か所ずつ壊し、対応する TC file が失敗することを確かめた（37件すべて検出。最初の実行で M35 を見逃したので 02a の案内の検査を絶対 path 全般に強めた）。

| # | 壊し方 | 検出した TC file |
|---|---|---|
| M01〜M08 | 一覧の `^` を外す・検索の `$` を外す・要素に `.` `..` を許す・一覧の path に wildcard・N を escape しない・lookahead で末尾を固定・検索語に `*`・中間の要素に wildcard | commands |
| M09〜M11 | E から guidance_sync を外す・E に tests を足す・G から CLAUDE.local.md を外す | surfaces |
| M12〜M14 | deny から G を外す・ask を空にしない・symlink の W を検査せず解決する | permissions |
| M15〜M19 | ask を見逃す・E の deny を見ない・依頼元の条件を見ない・規則を並びのまま比べる・余分な deny を見逃す | classification |
| M20〜M24 | permissions 以外を捨てる・既に W でも書く・一時 file を使わず直接書く・読み直さない・管理形でなくても切り替える | switch |
| M25〜M30 | 0644 で書く・`useG1Credits:false` を欠落と扱わない・偽値をすべて欠落と扱う・HOME を使う・保存内容を検査しない・file の検査を外す | baseline |
| M31〜M37 | 本体を判定しない・内側の worktree を見ない・git を起動する・W/tmp を作る・案内に path を入れる・`.git` の symlink を root とみなす・前提を検査しない | workspace |

## 9. 後続への引き継ぎ

- WU-607-managed の 2b: 2. の表の名前で7つの module を作る。新しい module は100物理行以内、`@dataclass` と処理の class を同じ file に置かない（I9）。
  分類の結果の型（`reasons`・`write_root`・`settings_sha256` を持つ）は dataclass にするなら別 file に置く。
- WU-607-flow の 2a: `workspace_reasons`・`workspace_guidance`・`classify_global_permissions`・`switch_managed_permissions`・`baseline_reasons` を runner に組み込む試験を書く。
  本体の作業ツリーへの `run`/`inspect`（終了コード 1・子プロセス0・設定と baseline の bytes の不変・実行記録の不在）はそこで書く。
  支援 module（`worktree_layouts.py`・`settings_fixtures.py`・`private_home.py`・`managed_support.py`）は再利用できる。
- WU-607-setup の 2a: setup apply は `write_managed_permissions` と `record_baseline` を使う前提で書ける。
- WU-607-docs の 2a: README の一覧 E・G・許可コマンドを `EXECUTION_SURFACE_PATHS`・`AGENT_INSTRUCTION_PATHS`・`READ_ONLY_COMMAND_NAMES` と照合する。
- CI: `tests/agy_delegate/` は `discover tests` に入らない（J2）。`.github/workflows/tests.yml` に `python3 -m unittest discover -s tests/agy_delegate` の step を足すまで CI では走らない。
  CI の定義はこの WU の範囲（`agy_delegate`・`tests/agy_delegate`）の外なので足していない。
