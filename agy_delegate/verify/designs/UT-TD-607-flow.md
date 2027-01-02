# UT-TD-607-flow

Issue #607 の work unit **WU-607-flow** の単体テスト設計（工程2a）。設定の管理（managed）と run lock の部品を agy の run に組み込み、校正 proof の経路を外したときの振る舞いを固定する。

- 入力: 葉 CP `agy_delegate/change_plan/CP-607.toml`（digest は TestDesign の `input_digest`）、ルート CP `change_plan/CP-607.toml` の「承認を求める削除」、VD `agy_delegate/verification_design/VD-607.toml` の IT-TC-607-01。前の WU からの引き継ぎは UT-TD-607-managed の 9. と UT-TD-607-lock の 6.。
- TC: 新しい試験は `tests/agy_delegate/`（2.）、改訂した残す試験は `tests/unit/`（3.）。TestDesign: `test_design/TD-607-flow.toml`。Red ログ: `agy_delegate/verify/logs/UT-RED-607-flow-*.txt`。
- 著作と計測: Claude（test-writer の代行。計測の実行者を代行の担当とすることは、オーナーの 2026-12-23 の決定）。

## 1. interface 契約（2b はこの名前と形で作る）

CP が決めた名前と欄はそのまま使う。CP が決めていない名前を、ここで固定する。

### 1.1 公開名

| module | 名前 | 約束 |
|---|---|---|
| `types` | `Request` | 欄は `workspace`・`executable`・`prompt`・`print_timeout`・`conversation`・`images`・`brain`・`caller_state` |
| 同上 | `Result` | 葉 CP の interfaces「Python API」が足す欄。`guidance` と `lock_attempts` は list。`lock_attempts` の要素は鍵 `lock`・`blocking`・`acquired` の dict |
| `runner` | `run(request)`・`run_in_order(requests)`・`_run(request)` | `run_in_order` は、`runner._run` を入力の順に1件ずつ、依頼だけを渡して呼ぶ。`run_parallel` は無い |
| `runtime` | `verify_runtime(request, executable_digest)` | 設定を書く前の照合（1.2 の 8.・9.）。当たる理由の list。正常なら空。run もこの関数を使う。`executable_digest` は WSL 側で計算した実行ファイルの SHA-256 |
| `records` | `execution_lock(root)` | 1引数で呼べる。1回だけ試み、`tmp/agy/workspace.lock` が在れば待たず、消さずに `ValueError("workspace_lock_busy")` |
| 同上 | `save_record(root, request, result)` | `result.agy_prompt_launches` が 0 なら `result.json` だけを書き、会話記録も印も書かない |
| `run_lock` | `held_run_lock()` | 引数なしの呼出しは今のまま。試行を記録する先を渡す引数を足してよい |
| `windows_probe` | `read_windows_binding(request)` | 照合の失敗は `ValueError("windows_binding_unverified")`（`cohort_windows_binding_unverified` を改める） |
| `windows_binding_values` | `validated_windows_reply(value, nonce)` | 応答の欄に `agy_process_running`（真偽値だけ）を足す。`windows_binding.ps1` の成功の応答も同じ欄だけを返す |
| `cli` | `run`・`run_in_order` を module 属性として呼ぶ | 引数は葉 CP の interfaces「CLI」。`--settings` と `--max-concurrency` は未知の引数 |

試験が前提にする呼出しの形（外れると試験が失敗する）:

- 子プロセスは `subprocess.run` を module 属性として呼ぶ。`fcntl.flock`・`os.replace` も同じ。
- `runner` は `save_record` と `confirm_record` を自分の module 属性として呼ぶ。`records` は `_private_write` で file を書き、`remove_marker` で印を消す。
- 継続の印は、今の `conversation_continuation._atomic_private_write` で書く。workspace lock は、今のとおり `mkdir` で取り、`Path.rmdir` で放す。
- ほかに試験が差し替えるのは、今の `atomic_record_write._sync_parent_directory`・`artifacts.read_images` と、`records`・`atomic_record_write`・`conversation_continuation`・`cohort_private_io`・`image_source`・`workspace_changes` の `os`（前の2つは `Path` も）。名前を module に残し、同じ呼出しをその属性で行う（`workspace_changes` は、依頼元の中の各 entry を、名前の文字列と親の directory の fd で `open` する）。helper の起動は、先頭の引数の `windows_probe.POWERSHELL` で見分ける。
- 試験が直接呼ぶ、次の module の今の公開名は、引数と返す値を変えない（1.4 で消すものを除く）: `artifacts`・`cli`（`main`）・`cohort_executable`・`cohort_private_io`・`cohort_schema`・`conversation_continuation`・`image_source`・`launch_identity`・`launch_profile`・`native_paths`・`output_contract`・`permission_paths`・`records`（`state_root`）・`results`・`settings_file_read`・`settings_sources`・`version`・`workspace_changes`。managed の module と `cohort_paths` は UT-TD-607-managed の 2.。

### 1.2 検査の順序

番号の順に行う。理由が1つでも出たら、その段で止まって返る。同じ段で当たる理由は全部返す。

| 段 | 行うこと | 主な理由 |
|---|---|---|
| 1 | 受付の時刻を取り、事前検査をする: 呼出元の状態、依頼元の条件、実行ファイルの有無、print_timeout、prompt、brain | `caller_stopped`・`workspace_is_main_worktree` など。`workspace_is_main_worktree` と `workspace_not_linked_worktree` には `guidance` を付ける |
| 2 | 実行ファイルを canonical path に固定し、配置を確かめる（`launch_identity`・`settings_sources`） | `executable_identity_unverified`・`settings_executable_layout_unsupported` など |
| 3 | 受付時の設定と書込範囲の指紋を記録する | 止まらない（読めなければ null） |
| 4 | `state_root` を作り、workspace lock を1回だけ試みる | `workspace_lock_busy`・`record_path_symlink`・`execution_io_error` |
| 5 | 旧会話記録を検証する（読むだけ） | `conversation_previous_failure` など |
| 6 | run lock を1回だけ試みる | `agy_run_lock_busy`・`agy_run_lock_unavailable` |
| 7 | 実行ファイルの SHA-256 を WSL 側で計算する | `executable_identity_unverified` |
| 8 | 現在の global の分類と、baseline の照合 | `settings_global_*`・`settings_*_layer_changed`・`settings_baseline_missing` |
| 9 | Windows helper の照合と、agy の残存、helper の実行ファイルの SHA-256 と 7. の値の比較 | `windows_binding_unverified`・`agy_process_still_running`・`executable_identity_mismatch` |
| 10 | global を W の管理形に切り替え、読み直す（既に W の管理形なら書かない） | `settings_global_write_failed`・`settings_global_write_unverified` |
| 11 | 画像と作業ツリーの、実行前の snapshot | 既存の理由 |
| 12 | 版照会 | `agy_version_unverified_or_mismatch` |
| 13 | 再照合: global の bytes が 10. の後と同じで W の管理形、baseline、実行ファイルの SHA-256 | 8. の理由・`settings_global_changed_during_run`・`executable_identity_mismatch` |
| 14 | 継続の印を書き、依頼を渡す agy を起動する | 印の書込の失敗は `execution_io_error` |
| 15 | 終了直後の観測、差分と画像の回収、`finished_utc`、実行記録、run lock の解放、workspace lock の解放、印の確定 | 既存の理由 |

- 1.・2. で止まる run は、設定も lock も読み書きせず、W の中に何も作らない。
- run lock を取った run は、どの理由で返るときも `result.json` を書いてから解放する。取らなかった run は何も記録しない。
- helper と版照会の時間切れ・起動の失敗と、依頼の path や依頼元の中を読み書きできない失敗は、例外を外へ出さず、その段の理由にする（後者の理由名は R13）。例外の文面は理由にしない（R15）。UTF-8 で表せない文字が来ても、実行記録と出力を残す（R14）。
- 5. と 6. のどちらを先にするか（どちらも workspace lock の保持の中）、7. の時点（run lock の取得の後で、helper の起動の前であればよい）、起動しなかった run の `classification`（印の書込の失敗だけは `failed`。ほかは成功以外）、同じ段の中の理由の並びは固定しない。

### 1.3 観測の欄で、CP の文言から決めた細部

- `agy_launches`・`agy_prompt_launches` は、起動を試みた数。起動そのものが例外になっても数える。
- 依頼を渡す起動が例外で終わっても、`agy_finished_utc` と exit の指紋を記録する。
- `*_at_launch` と `*_at_exit` は、依頼を渡す agy を起動した run だけが持つ。exit の値が launch と違っても、その run は止めない（次の run が 8. で止まる）。

### 1.4 2b で一緒に消すもの

ルート CP の削除で呼び手が無くなる関数と欄。どの試験も参照しない。

`cohort_paths` の `workspace_id`・`held_cohort_directory`・`COHORT_LEAF`、`cohort_private_io` の `require_no_marker` と `private_file_bytes` の引数 `sync`、`native_paths` の `os_binding`・`wsl_user_binding`、`permission_rules.expected_path_rules`、`cohort_validation` の `checked_protocol`・`checked_lifetime`・`_utc_time`、`cohort_fields` の proof の定数、`process.execute`（校正用の入口）、`workspace_batch.wait_budget`、CP が名指しする関数。`settings_decoders` は、削除の一覧に無く試験も残るので消さない。

### 1.5 CLI が stdout に書く文字（2b の審査 round 65 で足した。8.）

- `inspect`・`run`・`setup` の報告は、どれも `command_output.report_line` で1行の JSON にする。操作ごとに書き方を分けない。
- 文字はそのまま書く。stdout の符号化で元のまま伝わらない文字が1つでもあれば、その行の全体を ASCII だけで書く（JSON の escape）。表せない文字のほか、符号化はできても読むと別の文字になるもの（cp932 の「〜」U+301C、shift_jis の U+00A5 など）も含む。どちらの行も、JSON として読めば同じ値に戻る。
- `--help` は、stdout に書けないときだけ、表せない文字を escape（Python の backslashreplace）にして書き直す。
- stdout が閉じていれば（shell の `>&-`。`sys.stdout` は None）、報告は書かず、終了コードは理由だけで決まる。`--help` は argparse が stderr に出す。
- 報告の書込の失敗（読み手が先に閉じた pipe、空きの無い disk）は、Python の既定のままにする。届かなかった報告を成功と読ませないためで、終了コードは 0 にならない（終了時の書出しなら 120、buffer しない stdout なら traceback と 1）。試験では固定しない。

## 2. 新しい試験の一覧

file は `tests/agy_delegate/`。番号は `UT-TC-607-flow-` に続く部分。種類は、正=正常、境=境界、失=失敗、回=回復、冪=冪等。どの試験も検査を差し替えず、起動（`subprocess.run`）と、失敗や割込みを起こす file の操作だけを差し替えて、production の run を通す。例外は 14 で、`Path` の照会を新しい版の形に差し替え、14a・14b は `workspace_reasons` を直接呼ぶ。

| 番号 | 種類 | 確かめること | CP の根拠（VD の対応） | file |
|---|---|---|---|---|
| 01a〜01c | 正・冪 | helper → 設定の書込 → 版照会 → 依頼の順と、その間の2つの lock の保持。書くのは permissions だけで、run の後も残す。既に W の管理形なら書かない。記録は run lock の解放前 | I1・I3・I5・interfaces「run lock」（ST-TC-607-05） | `test_run_order.py` |
| 02a〜02c | 正・失 | 成功した run の全観測と、記録との一致。agy が設定を変えたときの exit の値。事前検査で止まった run の欄 | interfaces「Python API」（ST-TC-607-05・11 が読む欄） | `test_run_observations.py` |
| 03a〜03c | 失 | 管理形でない global（7つの理由）、project・shared の変化、他メンバの変化、baseline の欠落、併発。子プロセス0で、設定は不変 | failure_behavior（ST-TC-607-10 の s1〜s6） | `test_run_settings_stops.py` |
| 04a〜04c | 失・回 | 置換の失敗、読み直しの不一致、照合の間に W が不適格になったとき。版照会も起動しない | I1・I3・failure_behavior | `test_run_settings_write.py` |
| 05a〜05f | 失 | agy の残存、helper の照合の失敗、実行ファイルの SHA-256 の不一致と計算の失敗、版照会の後の global・層・実行ファイルの変化、版の違い | I1・selected_solution「実行ファイルの同一性」「agy の残存」 | `test_run_runtime_stops.py` |
| 06a〜06e | 失・境 | 依頼元の条件を満たさない W への run と inspect。理由と案内、子プロセス0、設定・baseline・lock・W の中の不変 | I2・failure_behavior | `test_run_requester.py` |
| 07a〜07e | 失・回 | 2つの lock の busy と、run lock の置き場の不備。待たない、試行は1回、記録しない、自分の lock は解放し他者の lock は残す。時間切れ・例外・中断の後の解放。複数の依頼のうち lock に当たった依頼だけの失敗 | I5・operational_verification の flow の (1)〜(3)（ST-TC-607-11） | `test_run_locks.py` |
| 08a〜08d | 正・失・回 | 印の前の7つの原因で止まった run の後の、旧会話記録の不変、実行記録、継続。印の位置。印の後の失敗と、印の書込の失敗 | I10・operational_verification の (1)〜(6) と反対側 | `test_run_continuation.py` |
| 09a〜09d | 正・失 | inspect の報告と、書かない・起動しないこと。CLI の出力の欄と、path の秘匿 | interfaces「CLI」 | `test_inspect_command.py` |
| 10a | 正 | helper の script と Python の検査が、同じ応答の欄を持つ（script は Windows でしか動かないので、式の欄の名前を読む） | selected_solution「agy の残存」 | `test_windows_helper_script.py` |
| 11a〜11c | 失・回 | helper と版照会の時間切れ・起動の失敗、home を引けないときの symlink の実行ファイル、lock を取る間際に失敗になった旧会話記録 | failure_behavior「既存の理由は維持する」・I10 | `test_run_disturbed_checks.py` |
| 12a〜12e | 失・回 | path を辿れない依頼元・実行ファイル・brain（run・inspect・複数の依頼の残り）。lock と記録を置けない依頼元、開けない brain | interfaces「Python API」・selected_solution「1回の呼出しの複数の依頼」（例外にせず理由を返し、残りを止めない） | `test_run_unreachable_paths.py` |
| 13a〜13d | 正・失 | UTF-8 で表せない文字を持つ file と画像の名前・agy の応答、長すぎる会話 ID、起動に渡せない依頼、印の直前に壊れた旧会話記録 | interfaces「Python API」（どの理由でも実行記録を書く）・「CLI」（JSON の行） | `test_run_recorded_text.py` |
| 14a〜14c | 失 | .git を読めない依頼元、その先を読めない symlink の .git、循環する symlink を通る登録で、理由が Python の版で変わらない | I2・failure_behavior の `workspace_not_linked_worktree` | `test_requester_path_queries.py` |
| 15a・15b | 失 | 再帰の上限より深い依頼元と、深い入れ子の応答 | 13 と同じ | `test_run_deep_inputs.py` |
| 16a〜16d | 正・失 | stdout が日本語を表せないか、別の文字に変えても、inspect と run（理由と案内、変わった file の名前）は読めば同じ値に戻る JSON を、`--help` は使い方を返す。表せる文字はそのまま出す。stdout が閉じていても、終了コードは同じ | interfaces「CLI」（JSON の行と終了コード）・failure_behavior（依頼元の理由と案内） | `test_command_output.py`（8.） |
| IT-TC-607-01 | 失 | 停止中の呼出元では何も起動せず、同じ依頼が ready では agy に渡る | VD の IT-TD-607-01・I2 | `test_caller_stopped.py` |

支援: `synthetic_machine.py`（依頼元・設定の3層・baseline の配置）、`child_boundary.py`（起動の差替えと helper の偽の応答）、`run_flow_case.py`（lock と記録の観測）、`encoded_output.py`（表せない文字を書くと、実際の stdout と同じく失敗する出力先。16 と UT-TC-607-setup-08 が使う）。既存の支援は変えていない。
配置は一時 directory と一時の passwd home の中だけに作る。実時間の待機は無い。

## 3. 改訂した残す試験

file の名前は変えていない。各試験の扱いは、ルート CP の「改訂する残すテスト」のとおりで、表には CP の文言に無いことだけを書く。2b で消える関数・欄だけを試す確認は外した。

| file（`tests/unit/`） | CP の項 | CP の文言に足したこと |
|---|---|---|
| `agy_delegate_fixtures.py`・`agy_runtime_cohort_fixture.py`・`test_agy_delegate_cohort_fixtures.py` | 同名の項 | `FakeWorkspace` も検査を差し替えない正常な配置にした。`windows_reply` と起動の差替えの本体は `child_boundary.py` にある |
| `test_agy_delegate_windows_boundary.py` | 同名の項 | 正常な応答の受理と、残存の欄が真偽値でない応答の拒否を足した |
| `test_agy_delegate_runtime_cohort.py`・`_runtime_cohort_changes.py` | 同名の項 | 呼出元が ready でない run が設定・lock・記録に触れないこと、古い記録で止まらないことを足した。package の差替えは、変えた写し（UTF-8 で表せない path に置く）から正常系を別プロセスで実行する |
| `test_agy_delegate_merge_guard.py`・`_merge_guard_contract.py`・`_permission_root.py` | 同名の項 | `checked_directory` が循環する symlink を拒むことを足した（`_permission_root`） |
| `test_agy_delegate_cohort_paths.py`・`_cohort_private_io.py`・`_cohort_storage.py`・`_cohort_stability.py` | 同名の項 | 理由名は現行の値に固定した: mode 違い・別 UID は `cohort_file_owner_or_mode_invalid`、hardlink・FIFO は `cohort_file_type_invalid`、不在・symlink・directory は `cohort_file_unavailable`。上限ちょうどの受理を足した |
| `test_agy_delegate_native_boundaries.py`・`_runtime_candidates.py`・`_path_contract.py` | 同名の項 | 足したもの: WSL の中の実行ファイルの射影と `\` を含む path の拒否（`_native_boundaries`）。許した symlink からの run の成功、ほかの symlink・行き先の無い shim・存在しない実行ファイルの拒否（`_runtime_candidates`）。字種の外の path を持つ依頼元の拒否（`_path_contract`） |
| `test_agy_delegate_parallel_execution.py`・`_workspace_batch.py`・`_workspace_lock.py`・`_runner.py` | 同名の項と「workspace lock を待つ前提の試験」「会話の継続の印の位置に関わる試験」 | 10秒を超える実行の示し方は R9。2件目が lock を待たないことは、試行の記録で見る。`_runner` の「未確認の runtime では起動しない」は、baseline の無いマシンで確かめる |
| `test_agy_delegate_api_contract.py`・`_cli.py`・`_record_privacy.py`・`_stderr_contract.py`・`_version_contract.py` | 「run_parallel と --max-concurrency を使うテスト」「run の引数に --settings を持つテスト」 | 足したもの: 複数の prompt と `--conversation` の併用が引数の誤りになること（`_api_contract`）、正常でない設定での inspect の停止（`_cli`）、`confirm_record` の直接の呼出し（`_record_privacy`）、版照会の 0 でない終了コードと標準エラーの拒否（`_version_contract`） |
| `test_agy_delegate_gates.py`・`_hook_python_isolation.py`・`_launch_origin.py` | 「command gate の試験の COMMAND」 | なし |
| `test_agy_delegate_records.py` | 「会話の継続の印の位置に関わる試験」 | 印の書込の失敗は `_atomic_private_write` で起こす。`save_record` を直接呼ぶ2件と `_record_privacy` の1件は、起動した run の `Result` を渡す |
| `test_agy_delegate_process.py`・`_measured.py`・`_json_contract.py`・`_workspace_changes.py`・`_local_reads.py` | 「上のほか…期待値が変わるテスト」 | 停止理由と、差し替える位置を新しい流れに合わせた。校正の無い runtime で止まる試験は、Windows 側の環境（`_process`）と実行ファイルの配置（`_measured`）で止まる試験に替えた。差分から除く `.git` は file で置き、実行後の差分の失敗は読めない file で起こす（`_workspace_changes`）。深すぎる入れ子の出力の拒否を足した（`_json_contract`） |

ほかに `tests/agy_delegate/test_managed_shared_definitions.py` の 33a・33b を、managed/v1 だけの確認に改めた。`held_cohort_directory` を消すので（1.4）、UT-TD-607-managed の 9. の条件に当たる。

## 4. CP の文言だけで決まらず選んだ読み

細部を作り手が決めてよいことは FBK-20261208-ロック待ちの細部は実装で決める による。

| # | 選んだ読み | 理由 |
|---|---|---|
| R1 | 事前検査と配置（1.2 の 1.・2.）で止まる run は設定を読まず、受付時の指紋は null | I2 は「設定に触れず」とする。ST が受付時の値を読むのは、lock に当たった run と、起動した run だけ |
| R2 | 依頼元の検証が `ValueError` にする W の理由は、その固定の名前（`permission_path_invalid`・`workspace_path_unstable_on_windows`・`worktree_metadata_unreadable`）。W が無ければ `workspace_missing` | CP に専用の理由が無い。名前ごとに直し方が違う |
| R3 | 設定か層の理由があれば、Windows helper を起動しない | 改訂する試験が「子プロセスを起動しない」を求める。設定が悪い run で Windows 側を見ても、返す結果は変わらない |
| R4 | 実行ファイルの同一性の不一致は、helper との比較も版照会の前後も `executable_identity_mismatch`。版照会の前に計算できなければ、既存の `executable_identity_unverified`（版照会の後に計算できなければ、不一致とする） | CP は1つの項にまとめ、名前を実装に任せる。不一致なら依頼し直せばよいが、計算できないのは、実行ファイルを直すまで続く |
| R5 | 設定を書けない失敗は `settings_global_write_failed` | 引き継ぎが flow の 2a に任せた。照合の間に W が依頼元の条件を外れたときも同じ。元の設定のままなので、書いた後の不一致（`write_unverified`）と直し方が違う |
| R6 | 版照会の後の global が、管理形のままでも書いた bytes と違えば `settings_global_changed_during_run` | I1 は SHA-256 の一致も求めるが、分類の理由だけでは表せない |
| R7 | helper の理由名から cohort の語を外し、`windows_binding_unverified` にする | cohort の仕組みは廃止する。利用者が読む理由名に残さない |
| R8 | `agy_run_lock_unavailable` も、busy と同じく記録せずに返す | run lock を取っていないので、記録を書く条件に当たらない |
| R9 | 「1件目が10秒より長くかかっても」は、起動の間に時計を11秒進めて示す | 葉 CP は、どの試験にも実時間の待機を入れないとする |
| R10 | 会話記録を書くかどうかは、依頼を渡す起動の数で決める | 印の書込に成功した run は、必ず起動を試みる。旧会話記録を変えてよい run と一致する |
| R11 | 依頼を渡す起動が例外で終わった run は、旧会話記録をその run の失敗の要約で書き換える（今の実装と同じ） | 葉 CP は、この場合の記録を `conversation_continuation_in_progress` とも書く。その理由名は起動の時点の印にあり（08b）、要約を書けなかったときに残る。どちらでも次の継続は拒まれる |
| R12 | inspect の `write_root_sha256` は、渡した W ではなく、現在の設定が指す依頼元 | 欄の意味を run の観測とそろえる。別の依頼元の管理形でも `managed` になる |
| R13 | path を辿れなければ（途中の directory の権限、長すぎる名前）、依頼元は `permission_path_invalid`、実行ファイルは `executable_unavailable`、brain は `brain_unavailable`。依頼元の中に lock と記録を置けなければ `record_path_symlink` か `execution_io_error`、深すぎて差分を取れなければ `workspace_snapshot_incomplete` | 依頼元の検証（`checked_directory`）は、辿れない W を既にこの名前の `ValueError` にする（R2 と同じ扱い）。無いと確かめたのではないので `workspace_missing` にしない。ほかも、その段が今使う名前である |
| R14 | 変わった file と回収した画像の名前、agy の応答のうち、UTF-8 で表せない文字だけを `\udcff` の形の6文字（Python の backslashreplace）に替えて Result に入れ、理由にはしない。画像は、写した file も同じ名前にする。`wrapper_root_sha256` は path の bytes から計算する（UTF-8 の path なら CP の定義と同じ値） | 記録と CLI の出力は Result の値を写すので、同じ表し方になる。置換文字では別々の名前が同じに見え、JSON の escape で残すと、Result を受け取った側の出力が同じ例外になる。葉 CP は差分を観測の欄とし、名前についての理由を定めていない |
| R15 | 固定の名前を持たない例外（OS の失敗、起動に渡せない文字を持つ依頼、検証の後に壊れた旧会話記録）は `execution_io_error` | 1.2 の 14. と同じ名前。例外の文面には、依頼や記録の中身が入りうる |

## 5. 2a の結果

### 5.1 Red（production の code は開始時の commit のまま。Python 3.12.3）

- 新しい試験: 16 file の55件がすべて失敗する。`test_windows_helper_script.py` は script の応答に残存の欄が無いことで、14a・14b は今の `worktree_registry` の判定が版で変わることで失敗し、ほかは `implementation_missing`（`Request` に `settings` と `permission_root` が残っている、`run_in_order` が無い）で失敗する。
- 改訂した試験: 3. の file と、改訂した fixture を使う `test_agy_delegate_usage.py`・`test_agy_delegate_launch_profile.py` の33 file の161件のうち、105件が失敗し、56件は通る。失敗の理由は、`implementation_missing`（上と同じ。それを待ち受ける merge guard の contract の2件と、写しで正常系を実行する1件を含む）、workspace lock を待つ今の実装（`waited_for_lock`）、残存の欄を知らない今の応答の検査（`cohort_windows_reply_invalid`）のどれかである。
- 上の試験に、収集の失敗・環境の不備・skip は無い。`discover -s tests/agy_delegate` の203件で失敗するのは新しい試験だけ、`discover tests` で失敗するのは agy の試験だけである。
- 削除一覧のテスト11 file は、改訂した共通の fixture から消えた proof と旧い欄を使うので、主文脈が消すまでの間は多くが失敗する（import で失敗する file もある）。

### 5.2 参照実装での確認

`tmp/` に置いた最小の実装（commit しない。削除一覧の module 15件を除いた写しに、1. の形を入れたもの）で、6.1 の範囲の399件がすべて通る（3.12.3）。1.2 の「固定しない」の各項を変えた形でも、差分を再帰しない形で取る作りでも、すべて通る。
Python 3.10 の `discover -s tests/agy_delegate` は、13〜15 を足す前は、収集の失敗と ERROR が無く、合成のマシンを使う試験など117件が `environment_precondition_unmet` で止まった。足した9件も同じ前提で止まる見込み（計126件）で、主文脈が確かめる。

### 5.3 変異

参照実装に壊し方を1つずつ入れた103個は、どれも少なくとも1試験で失敗する。表は、壊し方と、それを検出した試験（`tests/agy_delegate/` は番号、`tests/unit/` は file 名の末尾）。

| 不変条件 | 壊し方 → 検出した試験 |
|---|---|
| I1（照合） | global の分類を見ない → 03a・03c・08a ほか／baseline を見ない → 03b・03c ほか／helper を起動しない → 01a・05a・05b ほか／残存を見ない → 05a・08a／helper の SHA-256 と比べない → 05a／残存の欄の型を見ない → 05b・`_windows_boundary`／script から残存の欄が抜ける → 10a |
| I1（順序と再照合） | 設定を書いてから helper を照合する → 01a・05a ほか／版照会を lock の前に行う → 07a・01a ほか／分類と baseline を lock の前だけで見る → `_runtime_cohort_changes`／再照合をしない・global の bytes・baseline・実行ファイルのどれか1つを見ない → 05d・05e・08a ほか／版の違いを通す → 05f・08a ほか／書込の失敗か読み直しの不一致を無視する → 04a〜04c |
| I2 | 呼出元の状態を見ない → IT-TC-607-01・06e ほか／依頼元の条件を見ない・案内を付けない・検証の例外を外へ出す → 06a〜06e／検証の前に W/tmp/agy を作る → 06a〜06d・IT-TC-607-01 ほか／辿れない依頼元の例外を外へ出す・`workspace_missing` とする → 12a〜12c／`.git` の種別を `Path` の照会で決める・symlink の先まで辿る・確かめられないのを無いとみなす、循環する登録を `resolve` に任せる → 14a〜14c |
| I3 | 切替を lock の前に行う → 07a・07b ほか／変わった global を書き戻す → 05d・05e・`_runtime_cohort`／run の後に元の設定へ戻す → 01a・02a ほか |
| I5 | workspace lock を待つ・消す → 07b・`_workspace_lock`・`_runner`／run lock を取れないとき workspace lock を残す → 07a・07c／lock の順を逆にする・試行を記録しない・blocking と記録する → 07a・07b・02a／lock を取れなくても記録を書く → 07a・07b・08a／記録を解放の後に書く → 01c／中断のとき lock を残す → 07d／残存の確認を lock の前に行う → 07a・07b ほか／lock の fd を子へ渡す → 01a |
| I6 | 拒否された操作を成功とする → `_runner`・`_measured`・`_process`／失敗した依頼をやり直す → `_runner` |
| I7 | 古い baseline で止まる・package の内容の違いで止まる → `_runtime_cohort_changes` |
| I10 | 印を workspace lock の直後・版照会の前・再照合の前に書く → 08a・08b・08d／印を書かない・起動の後に書く・書込の失敗を無視する → 08b・08d・`_records`／旧会話記録を lock の前に検証する・検証しない → 11c／未確定の印を lock の解放の前に消す → `_records`／起動しなかった run も会話記録を書く・会話 ID の不一致を足す → 08a・08d |
| 観測と理由 | helper・版照会の時間切れか起動の失敗、home を引けない symlink、大きすぎる実行ファイルを固定の理由にしない → 11a・11b・05c・05e／辿れない実行ファイルか brain・長すぎる名前・記録の置き場の失敗・深すぎる依頼元・開けない brain の例外を外へ出す → 12a〜12e・15a／例外の文面を理由にする・壊れた旧会話記録の例外を外へ出す → 13d／版照会を数えない・exit を起動の前に採る・`finished_utc` を記録の後に決める・受付時の値を lock の後に採る・案内に path を入れる・同じ段の理由を1つだけ返す・lock の時刻に workspace lock の時刻を入れる・止まった run（例外で止まった run を含む）を記録しない → 02a・02b・03c・05a・06a・07a・07d・08a ほか |
| 外から来た文字列 | 表せない文字をそのまま入れる（file・画像の名前、応答の全部か response のほか）・置換文字にする・実行記録だけを escape で書く・画像の写しの名前を替えない・変更を落とすか理由にする・長すぎる会話 ID の記録を探す → 13a〜13c／深い入れ子の応答を止めない → 15b／置き場の指紋を UTF-8 の文字列から計算する → `_runtime_cohort_changes` |
| 複数の依頼と CLI | スレッドで並列に実行・失敗で残りを止める・逆の順に返す・祖先と子孫を例外で拒む → 07e・`_parallel_execution`・`_workspace_batch`／廃止した引数を受け付ける → `_cli`／inspect の終了コードを常に 0・baseline を見ない → 09b・09c |

## 6. 削除の前のカバレッジの保存の記録

ルート CP の「削除の前のカバレッジの保存の確認」の記録。生の結果は `agy_delegate/verify/logs/UT-COV-607-flow-before.json`（順序の (1)）と `UT-COV-607-flow-after.json`（(3)。最後に試験を足した後の測り直し）。

### 6.1 実行の範囲

- 削除の前は、開始時の commit `f0fe3a47734616862a4ca9dbdb9e79f30e9502d1` のまま、作業ツリーに何も加える前に1回だけ測った。11 file の53件がすべて通った（import・setUp の失敗は無い）。
- 削除の後は、削除一覧を除く agy の test file 89件。計測の前に `git diff --name-only f0fe3a47` と未追跡の file を調べ、計測の対象の module（`tests/` の外の Python module）が無いことを確かめた。

起動したコマンド行（repo の root で、bash。`$1` は出力先）:

```bash
python3 tmp/flow607/measure_lines.py "$1" \
  tests/unit/test_agy_delegate_cohort_calibration.py \
  tests/unit/test_agy_delegate_cohort_current_binding.py \
  tests/unit/test_agy_delegate_cohort_current_files.py \
  tests/unit/test_agy_delegate_cohort_generator.py \
  tests/unit/test_agy_delegate_cohort_generator_stability.py \
  tests/unit/test_agy_delegate_cohort_publication.py \
  tests/unit/test_agy_delegate_cohort_publication_failures.py \
  tests/unit/test_agy_delegate_cohort_schema.py \
  tests/unit/test_agy_delegate_parallel_cohort.py \
  tests/unit/test_agy_delegate_permissions.py \
  tests/unit/test_agy_delegate_settings_layers.py
```

```bash
python3 tmp/flow607/measure_lines.py "$1" \
  tests/unit/test_agy_delegate_{api_contract,artifacts,cli,cohort_paths,cohort_private_io,cohort_stability,cohort_storage,current_observation,gates,\
hook_python_isolation,json_contract,launch_origin,launch_profile,local_reads,measured,merge_guard,merge_guard_contract,\
native_boundaries,parallel_execution,path_contract,permission_root,process,record_privacy,records,records_atomic,\
reference,results,runner,runtime_candidates,runtime_cohort,runtime_cohort_changes,settings_decoders,stderr_contract,\
usage,version_contract,windows_boundary,workspace_batch,workspace_changes,workspace_lock,workspace_safety}.py \
  tests/agy_delegate/test_{caller_stopped,inspect_command,managed_baseline,managed_baseline_inputs,managed_baseline_record,managed_baseline_unsafe,\
managed_baseline_write_failure,managed_classification,managed_classification_reasons,managed_classification_unrecognized,\
managed_commands,managed_commands_rejected,managed_concurrent_reasons,managed_permissions,managed_requester_inputs,\
managed_shared_definitions,managed_surface_mentions,managed_surfaces,managed_switch,managed_switch_reasons,\
managed_switch_replacement,managed_switch_write,managed_target_reasons,managed_unconfirmed_requester,\
managed_unreadable_registration,managed_windows_path_elements,managed_workspace,managed_workspace_not_root,\
managed_workspace_preconditions,passwd_home_unavailable,requester_path_queries,run_continuation,run_deep_inputs,\
run_disturbed_checks,run_lock,run_locks,run_observations,run_order,run_recorded_text,run_requester,run_runtime_stops,\
run_settings_stops,run_settings_write,run_unreachable_paths,\
support_closure_undecided_forms,support_hook_closure,support_isolation,support_re2,windows_helper_script}.py
```

### 6.2 計測の方法

Python 3.12.3 の標準ライブラリだけを使う。test file ごとに別のプロセスで、CI と同じ discover の形で実行し、`sys.settrace` と `threading.settrace` で、計測の対象の module の frame だけを記録する。分岐は、同じ関数の中で続けて実行した行の対。
結果の `lines` は、行番号と、その行を最初に通した試験の名前。commit した2つの結果では、値を変えずに、試験ごとの行番号の範囲へまとめ直してある。
script（`tmp/flow607/measure_lines.py`）の全文:

```python
"""残す module の通った行と、同じ関数の中で続けて実行した行の対を test file ごとに記録する。

起動（repo の root で）: python3 tmp/flow607/measure_lines.py OUTPUT.json TEST_FILE [TEST_FILE ...]
"""
import json
import subprocess
import sys
import threading
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path.cwd().resolve()
DELETED = {f"agy_delegate/{name}.py" for name in (
    "cohort_calibration", "cohort_current_binding", "cohort_generator", "cohort_offline",
    "cohort_publication", "cohort_publication_io", "cohort_publication_types", "cohort_runtime",
    "cohort_storage", "logical_settings", "native_policy", "permissions", "request_policy",
    "settings_layers", "settings_reads")}
OUTSIDE = "(import・fixture)"

current_test = OUTSIDE
target_paths = {}
seen = {}


def target_path(filename):
    """計測の対象の module なら root からの相対 path、対象の外なら None を返す。"""
    if filename not in target_paths:
        path = Path(filename)
        inside = path.is_absolute() and path.is_relative_to(ROOT)
        relative = path.relative_to(ROOT).as_posix() if inside else ""
        outside = not relative or relative.startswith(("tests/", "tmp/")) or relative in DELETED
        target_paths[filename] = None if outside else relative
    return target_paths[filename]


def trace_call(frame, event, argument):
    """関数の開始ごとに、直前の行を覚える追跡を作る。generator の再開では同じ追跡を続ける。"""
    path = target_path(frame.f_code.co_filename)
    if path is None or frame.f_trace is not None:
        return frame.f_trace
    previous = 0

    def trace_line(frame, event, argument):
        nonlocal previous
        if event == "line":
            seen.setdefault((path, previous, frame.f_lineno), current_test)
            previous = frame.f_lineno
        return trace_line

    return trace_line


class NamedResult(unittest.TextTestResult):
    """実行中の試験の名前を記録へ渡す。"""

    def startTest(self, test):
        global current_test
        current_test = test.id()
        super().startTest(test)

    def stopTest(self, test):
        global current_test
        super().stopTest(test)
        current_test = OUTSIDE


def run_one(test_file):
    """1つの test file を CI の discover と同じ形で実行し、通った行と対を返す。"""
    path = Path(test_file)
    start = "tests/agy_delegate" if path.parts[1] == "agy_delegate" else "tests"
    sys.path.insert(0, str(ROOT))
    threading.settrace(trace_call)
    sys.settrace(trace_call)
    suite = unittest.TestLoader().discover(start, pattern=path.name)
    result = unittest.TextTestRunner(stream=sys.stderr, resultclass=NamedResult).run(suite)
    sys.settrace(None)
    threading.settrace(None)
    lines, pairs = defaultdict(dict), defaultdict(set)
    for (module, before, after), test in seen.items():
        lines[module].setdefault(after, test)
        if before:
            pairs[module].add((before, after))
    return {
        "tests_run": result.testsRun,
        "failures": sorted({test.id() for test, _ in result.failures}),
        "errors": sorted({test.id() for test, _ in result.errors}),
        "skipped": sorted({test.id() for test, _ in result.skipped}),
        "modules": {module: {
            "lines": {str(line): test for line, test in sorted(found.items())},
            "pairs": " ".join(f"{before}>{after}" for before, after in sorted(pairs[module])),
        } for module, found in sorted(lines.items())},
    }


def git(*arguments):
    return subprocess.run(["git", *arguments], capture_output=True, text=True, check=True).stdout.rstrip()


def main():
    output, *test_files = sys.argv[1:]
    if output == "--one":
        print(json.dumps(run_one(test_files[0]), ensure_ascii=False))
        return
    measured = {}
    for test_file in test_files:
        child = subprocess.run([sys.executable, __file__, "--one", test_file],
                               capture_output=True, text=True, check=True)
        measured[test_file] = json.loads(child.stdout.splitlines()[-1])
    Path(output).write_text(json.dumps({
        "head_oid": git("rev-parse", "HEAD"),
        "changed_paths": git("status", "--porcelain").splitlines(),
        "python": sys.version.split()[0], "test_files": measured,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


main()
```

### 6.3 file ごとの判定

「確かめる行」は、(1) で通り (3) で通らない行と分岐から、ルート CP が名指しする関数（`validate_proof` など6つ）の中のものを除いたもの。計は、行 183（(b) 71・(c) 112）、分岐 182（(b) 83・(c) 99）。

| 削除一覧の file（`tests/unit/`） | 行 (b) | 行 (c) | 分岐 (b) | 分岐 (c) | 判定 |
|---|---|---|---|---|---|
| `test_agy_delegate_cohort_calibration.py` | 55 | 111 | 63 | 98 | 2b で確かめる file |
| `test_agy_delegate_cohort_current_binding.py` | 13 | 0 | 10 | 0 | 2b で確かめる file |
| `test_agy_delegate_cohort_current_files.py` | 13 | 0 | 10 | 0 | 2b で確かめる file |
| `test_agy_delegate_cohort_generator.py` | 0 | 0 | 0 | 0 | 2a で確認済み |
| `test_agy_delegate_cohort_generator_stability.py` | 0 | 0 | 0 | 0 | 2a で確認済み |
| `test_agy_delegate_cohort_publication.py` | 22 | 0 | 19 | 0 | 2b で確かめる file |
| `test_agy_delegate_cohort_publication_failures.py` | 21 | 0 | 19 | 0 | 2b で確かめる file |
| `test_agy_delegate_cohort_schema.py` | 20 | 0 | 17 | 0 | 2b で確かめる file |
| `test_agy_delegate_parallel_cohort.py` | 59 | 112 | 68 | 99 | 2b で確かめる file |
| `test_agy_delegate_permissions.py` | 6 | 0 | 6 | 0 | 2b で確かめる file |
| `test_agy_delegate_settings_layers.py` | 23 | 3 | 22 | 1 | 2b で確かめる file |

見立て (a) の行は、次の2つの試験を足して覆ったので残っていない: `test_agy_delegate_record_privacy.py` の `RecordConfirmationTests`（`records.confirm_record`・`atomic_record_write.remove_marker`）と、`test_agy_delegate_native_boundaries.py` の WSL の中の実行ファイルの確認（`native_paths.native_executable_path`）。

### 6.4 2b の照合の見込み

参照実装の上で同じ script を使い、同じ規則で照合を予行した（gates・hook・閉包など、確かめる行に関わらない試験を除いた範囲）。行も分岐も、すべて「消えた」か「通る」になった。

ただし、残る関数の中へ新しい文を差し込むと、その前後の行の対が続けて実行されなくなり、分岐がルート CP の文言では「満たさない」になる。避けるには、次のように、今ある行の式を変える（変えた行とその対は「消えた」になるので、6.5 では (b) とした）。

- `records.save_record`: 起動しなかった run の会話記録を省く条件は、73行の集合を作る式に入れる。
- `windows_binding_values.validated_windows_reply`: `agy_process_running` の検査は、20行の条件に足す。

### 6.5 2b で確かめる行

行番号は開始時の commit のもの。「正常系」は、`test_agy_delegate_runtime_cohort.py` の `test_supported_snapshot_runs_without_runtime_mock` と `tests/agy_delegate/test_run_order.py` を指す。(c) の行が今通らないのは、別の理由を書いたものを除き、`Request` の旧い欄で run が前に止まるからである。分岐は「遷移元→遷移先」で、両端の行の内容は、その関数の一覧にある（無いときは分岐の後ろに書く）。分岐の見立ては、一覧にある両端の行のどちらかが (b) なら (b)、そうでなければ (c)。

`agy_delegate/cohort_paths.py` の `workspace_id` — (b) 呼び手が削除する module だけになる: cohort_publication・cohort_storage。cohorts/v1 の index の名前だけに使う（葉 CP の interfaces「baseline」の directory の変更）。
```text
18: try:
19: if not workspace.is_absolute() or workspace != workspace.resolve(strict=True):
21: if not workspace.is_dir():
25: return hashlib.sha256(str(workspace).encode("utf-8")).hexdigest()
分岐: 18→19、19→21、21→25
```

`agy_delegate/cohort_paths.py` の `held_cohort_directory` — (b) 呼び手が削除する module だけになる: cohort_publication・cohort_storage。辿り手 held_private_state_directory は残る（33a・33b と cohort_paths の試験が通す）。
```text
38: return held_private_state_directory(COHORT_LEAF, create=create, home_invalid="cohort_home_invalid",
39: unavailable="cohort_directory_unavailable")
分岐: 38→39、39→38
```

`agy_delegate/cohort_private_io.py` の `private_file_bytes` — (b) 引数 sync を渡すのは削除する cohort_publication_io だけ。
```text
19: os.fsync(stream.fileno())
分岐: 18→19（if sync: → os.fsync(stream.fileno())）
分岐: 19→14（os.fsync(stream.fileno()) → with os.fdopen(descriptor, "rb") as stream:）
分岐: 19→20（os.fsync(stream.fileno()) → after = os.fstat(stream.fileno())）
```

`agy_delegate/cohort_private_io.py` の `require_no_marker` — (b) 呼び手が削除する module だけになる: cohort_storage。publication の未確定の印だけを見る。
```text
37: try:
38: os.stat(f"{wid}.publishing", dir_fd=directory_fd, follow_symlinks=False)
39: except FileNotFoundError:
40: return
43: raise ValueError("cohort_publication_pending")
分岐: 37→38、38→39、38→43、39→40
```

`agy_delegate/cohort_validation.py` の `checked_protocol` — (b) ルート CP「比較から外すもの」の既知の例。呼び手は validate_proof と cohort_storage だけ。
```text
20: if type(value) is not int or value != 1:
21: raise ValueError("cohort_protocol_invalid")
分岐: 20→21
```

`agy_delegate/cohort_validation.py` の `checked_lifetime` — (b) 同上。呼び手は validate_proof だけ。
```text
25: if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
26: raise ValueError("cohort_clock_invalid")
27: start, end = _utc_time(created), _utc_time(expires)
28: if not start < end or end - start > timedelta(hours=24):
29: raise ValueError("cohort_lifetime_invalid")
30: if not start <= now.astimezone(timezone.utc) < end:
31: raise ValueError("cohort_expired_or_future")
分岐: 25→26、25→27、27→28、28→29、28→30、30→31
```

`agy_delegate/cohort_validation.py` の `_utc_time` — (b) 同上。呼び手は checked_lifetime だけ。
```text
35: if type(value) is not str or not re.fullmatch(
36: r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|\+00:00)", value
38: raise ValueError("cohort_time_invalid")
39: try:
40: return datetime.fromisoformat(value.replace("Z", "+00:00"))
41: except ValueError:
42: raise ValueError("cohort_time_invalid") from None
分岐: 35→36、35→38、35→39、36→35、39→40、40→41、41→42
```

`agy_delegate/conversation_continuation.py` の `mark_continuation_started` — (c) 正常系が通す。
```text
16: if request.conversation is None:
17: return
分岐: 16→17
```

`agy_delegate/launch_identity.py` の `canonical_launch_request` — (c) test_agy_delegate_local_reads.py の test_only_known_leaf_shim_is_canonicalized_before_runtime が通す。
```text
11: executable = request.executable
12: for part in (executable, *executable.parents):
13: if part.is_symlink() and (part != executable or part != Path.home() / ".local/bin/agy"):
15: try:
16: canonical = executable.resolve(strict=True)
19: return replace(request, executable=canonical)
分岐: 11→12、12→13、12→15、13→12、15→16、16→19
```

`agy_delegate/native_paths.py` の `wsl_user_binding` — (b) 呼び手は、ルート CP の予定差分で消える windows_binding_values.current_binding_values だけ。
```text
56: return digest_value({"uid": os.getuid(), "home": pwd.getpwuid(os.getuid()).pw_dir,
57: "windows_principal_sha256": windows_principal_sha256})
分岐: 56→57、57→56
```

`agy_delegate/native_paths.py` の `os_binding` — (b) 同上。
```text
62: return digest_value({"wsl_release": os.uname().release,
63: "distribution": os.environ.get("WSL_DISTRO_NAME", ""),
64: "python": list(sys.version_info[:2]), "windows_os_sha256": windows_os_sha256})
分岐: 62→63、63→64、64→62
```

`agy_delegate/permission_rules.py` の `expected_path_rules` — (b) 呼び手が削除する module だけになる: native_policy・permissions・logical_settings。許可の規則は managed_permissions が作る。
```text
14: if not isinstance(path, str) or not SAFE_PATH.fullmatch(path):
15: raise ValueError("unsafe_workspace_path")
16: command = "Get-ChildItem -Name '" + path + "'"
17: pattern = "^" + re.escape(command) + "$(?![\\s\\S])"
18: return {"allow": [f"read_file({path})", f"write_file({path})", f"command(regex:{pattern})"],
19: "ask": [], "deny": [f"write_file({path}/doc-system-v2/nodes)"]}
分岐: 14→15、14→16、16→17、17→18、18→19、19→18
```

`agy_delegate/process.py` の `_execute_prompt` — (c) test_agy_delegate_process.py と test_agy_delegate_runner.py が通す。版の記録（31行）は run の流れへ移りうる。
```text
21: argv = native_arguments(request.executable, "--output-format", "json",
22: "--print-timeout", f"{request.print_timeout}s")
23: if request.conversation is not None:
25: argv.extend(["-p", request.prompt])
26: try:
27: child = subprocess.run(argv, cwd=request.workspace.resolve(), capture_output=True,
28: encoding="utf-8", errors="replace", check=False,
29: timeout=request.print_timeout + 10, env=child_environment())
30: result = normalize(run_id, child.stdout, child.stderr, child.returncode)
31: result.agy_version = version
32: return result
分岐: 21→22、21→23、22→21、23→25、25→26、26→27、27→28、27→30、28→29、29→27、30→31、31→32
```

`agy_delegate/record_data.py` の `execution_record` — (b) 葉 CP の interfaces（実行記録から permission_root を除く）。effective_permission_root は縮小で消え、12行は permission_root の欄を外した形になる。
```text
11: root = effective_permission_root(request.workspace, request.permission_root)
12: return asdict(result) | {"workspace": str(request.workspace), "permission_root": str(root)}
分岐: 11→12
```

`agy_delegate/records.py` の `check_conversation` — (c) 正常系が通す。
```text
27: if request.conversation is None:
28: return
分岐: 27→28
```

`agy_delegate/records.py` の `save_record` — (c) test_agy_delegate_records.py（成功した run の後の各試験）が通す。test_agy_delegate_record_privacy.py は直接呼ぶ。
```text
66: data = execution_record(request, result)
67: result_path = root / result.run_id / "result.json"
68: success = result.classification == "success_candidate"
69: initial = (data | {"classification": "failed", "reasons": result.reasons + ["result_unconfirmed"]}
70: if success else data)
71: _private_write(result_path, json.dumps(initial, ensure_ascii=False))
72: markers = []
74: if valid_id(identity):
75: path = root / f"conversation-{identity}.json"
76: if path.is_symlink():
78: marker = _save_conversation_summary(path, {name: data[name] for name in RECORD_TYPES})
79: if marker is not None:
80: markers.append(marker)
81: if success:
82: result_marker = result_path.with_suffix(".pending")
83: _private_write(result_marker, "")
84: _private_write(result_path, json.dumps(data, ensure_ascii=False))
85: markers.insert(0, result_marker)
86: return markers
```

同じ関数の (b) 葉 CP の interfaces「run lock」（印より前に返る run は会話記録を書かない）。6.4 のとおりに条件を足すと、この行の式が変わる。
```text
73: for identity in {result.conversation_id, request.conversation} - {None}:
分岐: 66→67、67→68、68→70、69→71、70→69、71→72、72→73、73→74、73→81、74→75、75→76、76→78、78→78、78→79、79→80、80→73、81→82、82→83、83→84、84→85、85→86
```

`agy_delegate/records.py` の `_save_conversation_summary` — (c) test_agy_delegate_records.py（成功した run の後の各試験）が通す。
```text
96: marker = path.with_suffix(".pending") if summary["classification"] == "success_candidate" else None
97: if marker is not None:
98: _private_write(marker, "")
99: _private_write(path, json.dumps(summary, ensure_ascii=False))
100: return marker
分岐: 96→97、97→98、98→99、99→100
```

`agy_delegate/runner.py` の `run` — (b) 葉 CP の interfaces「workspace lock」。待機の上限の引数（_wait_budget）が無くなる。
```text
21: return _run(request, _wait_budget(request))
```

`agy_delegate/runner.py` の `_run` — (c) 正常系が通す。画像の行は test_agy_delegate_runner.py の画像の2件、会話の行は test_agy_delegate_records.py。
```text
25: result = Result(uuid.uuid4().hex, workspace_change_limitations=["observation_not_performed"])
26: result.reasons = _preflight(request)
27: if result.reasons:
28: return result
29: try:
30: request = canonical_launch_request(request)
37: try:
38: root = state_root(request.workspace.resolve())
40: check_conversation(root, request)
42: run_dir = root / result.run_id
43: run_dir.mkdir(mode=0o700, exist_ok=False)
44: try:
45: before = image_snapshot(request.brain, request.conversation) if request.images else {}
46: result.workspace_change_limitations = list(LIMITATIONS) + ["observation_incomplete"]
47: workspace_before = snapshot(request.workspace)
48: try:
51: result.workspace_change_limitations = list(LIMITATIONS) + ["observation_incomplete"]
52: workspace_after = snapshot(request.workspace)
53: result.workspace_changes = changes(workspace_before, workspace_after)
54: result.workspace_change_limitations = list(LIMITATIONS)
55: if request.conversation and result.conversation_id != request.conversation:
59: if request.images and result.conversation_id:
64: if result.reasons and result.classification == "success_candidate":
66: markers = save_record(root, request, result) or []
68: confirm_record(markers)
72: return result
```

同じ関数の (b) 葉 CP の interfaces「run lock」と I1・I10 の順序。runtime の照合は lock の後、印は起動の直前へ移り、待機の引数は無くなる。57行は、会話 ID の形を先に見る条件を足すと式が変わる（7.）。
```text
34: result.reasons = verify_runtime(request)
35: if result.reasons:
36: return result
39: with execution_lock(root, wait_seconds=wait_seconds):
41: mark_continuation_started(root, request)
49: result = execute(request, result.run_id)
57: if not request.conversation and (root / f"conversation-{result.conversation_id}.json").exists():
分岐: 25→26、26→27、27→28、27→29、29→30、30→34、34→35、35→36、35→37、37→38、38→39、39→40、39→68、40→41、41→42、42→43、43→44、44→45、45→46、46→47、47→48、48→49、49→51、51→52、52→53、53→54、54→55、55→57、57→59、59→64、64→66、66→39、68→72
```

`agy_delegate/runner.py` の `_preflight` — (c) test_agy_delegate_runner.py の test_bad_permissions_stopped_caller_and_bad_environment_never_launch と正常系が通す。81行と87行も、辿れない path の例外を理由に変えるときに式が変わりうる（R13）。
```text
76: reasons = []
77: if request.caller_state != "ready":
81: if not request.executable.is_file() or not os.access(request.executable, os.X_OK):
83: if type(request.print_timeout) is not int or not 1 <= request.print_timeout <= 3600:
85: if not request.prompt:
87: if request.images and (not isinstance(request.brain, Path) or not request.brain.is_dir()):
93: return reasons
```

同じ関数の (b) 削除する request_policy.policy_snapshot を呼ぶ経路。依頼元の検証は managed_workspace に替わる。79行は、辿れない依頼元を区別するために式が変わる（R13 と 7.）。
```text
79: if not request.workspace.is_dir():
89: try:
90: policy_snapshot(request)
91: except (OSError, RuntimeError, ValueError) as error:
92: reasons.append(str(error) if isinstance(error, ValueError) else "permission_path_invalid")
分岐: 76→77、77→79、79→81、81→83、83→85、85→87、87→89、89→90、90→91、90→93、91→92、92→93
```

`agy_delegate/runtime.py` の `resolve_settings_layers` — (c) 正常系が通す。
```text
14: return resolve_candidate_sources(request.executable)
```

`agy_delegate/runtime.py` の `verify_runtime` — (c) 正常系が通す。配置の理由だけを選ぶ部分は残りうる（test_agy_delegate_measured.py の配置の試験も通す）。
```text
19: resolution = resolve_settings_layers(request)
25: unsupported = [reason for reason in resolution.reasons if reason not in UNVERIFIED]
26: if unsupported:
```

同じ関数の (b) ルート CP の既知の例（旧い層監査の経路）。policy_snapshot・expected_file_only_rules・calibrated_runtime_reasons の module を削除する。
```text
20: try:
21: root, _, roots = policy_snapshot(request)
22: expected = expected_file_only_rules(root, corpus_roots=roots)
23: except (OSError, RuntimeError, ValueError):
24: expected = None
28: reasons = calibrated_runtime_reasons(request, resolution)
29: if reasons:
30: return list(dict.fromkeys(inspect_layer_resolution(resolution, request.workspace, expected=expected) + reasons))
31: return []
分岐: 19→20、20→21、21→22、22→23、22→25、23→24、24→25、25→25、25→26、26→28、28→29、29→30、29→31
```

`agy_delegate/verified_process.py` の `execute_verified` — (b) 葉 CP の I1。版照会の前後の照合は、設定を書く前の照合と版照会の後の再照合に分かれる。
```text
11: from .runner import verify_runtime
12: reasons = verify_runtime(request)
13: if reasons:
19: reasons = verify_runtime(request)
20: if reasons:
```

同じ関数の (c) 正常系が通す。
```text
15: try:
16: version = process.verified_version(request)
22: return process._execute_prompt(request, run_id, version)
分岐: 11→12、12→13、13→15、15→16、16→19、19→20、20→22
```

`agy_delegate/version.py` の `verified_version` — (c) test_agy_delegate_launch_profile.py の test_version_uses_same_selector_and_child_update_environment と test_agy_delegate_version_contract.py が通す。
```text
10: child = subprocess.run(native_arguments(request.executable, "--version"),
11: cwd=request.workspace.resolve(), capture_output=True,
12: encoding="utf-8", errors="replace", timeout=10, check=False,
13: env=child_environment())
14: if child.returncode or child.stderr.strip() or child.stdout.strip() != CONTRACT_VERSION:
16: return CONTRACT_VERSION
分岐: 10→11、10→14、11→12、12→13、13→10、14→16
```

`agy_delegate/windows_binding_values.py` の `validated_windows_reply` — (b) 葉 CP の selected_solution「agy の残存の確認」（応答に agy_process_running を足す）。6.4 のとおりに条件を足すと、この行の式が変わる。
```text
20: if reply["ok"] is not True or reply["nonce"] != nonce:
```

同じ関数の (c) test_agy_delegate_windows_boundary.py の test_nonce_unknown_members_and_bool_numeric_coercion_are_rejected が通す。今は新しい欄 agy_process_running を知らず、最初の検査で拒む。
```text
22: for name in ("windows_os_sha256", "windows_principal_sha256", "executable_sha256"):
23: checked_hash(reply[name])
24: validated_files(reply["files"])
25: for name, expected in (("admin_gateway_candidate_absent", True),
28: if type(reply[name]) is not bool or reply[name] is not expected:
30: if any(type(reply[name]) is not int or reply[name] != 0
31: for name in ("settings_writes", "agy_launches")):
35: return reply
分岐: 20→22、22→23、22→24、23→22、24→25、25→28、25→30、28→25、30→30、30→31、30→35、31→30
分岐: 19→20（reply = exact_object(value, REPLY_FIELDS) → if reply["ok"] is not True or reply["nonce"] != nonce:）
```

`agy_delegate/windows_probe.py` の `read_windows_binding` — (c) test_agy_delegate_windows_boundary.py の test_real_adapter_sends_path_as_data_and_uses_child_environment が通す。
```text
19: try:
20: worker = Path(__file__).with_name("windows_binding.ps1")
21: nonce = uuid.uuid4().hex
22: payload = {"nonce": nonce,
23: "native_executable": native_executable_path(request.executable.resolve(strict=True)),
24: "native_workspace": native_workspace_path(request.workspace)}
25: child = subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
26: "-File", native_workspace_path(worker)],
27: input=(json.dumps(payload) + "\n").encode("utf-8"), cwd=request.workspace.resolve(strict=True),
28: capture_output=True, timeout=20,
29: check=False, env=child_environment())
30: if child.returncode or child.stderr.strip() or len(child.stdout) > 65536:
32: return validated_windows_reply(load_json(child.stdout.decode("utf-8-sig")), nonce)
分岐: 19→20、20→21、21→22、22→23、22→25、23→24、24→22、25→26、25→27、25→30、26→25、27→28、28→29、29→25、30→32
```

`agy_delegate/workspace_batch.py` の `wait_budget` — (b) 葉 CP の interfaces「workspace lock」（wait_budget を外す）。ルート CP の既知の例。
```text
9: return request.print_timeout + 10 if type(request.print_timeout) is int else 130
```

## 7. 引き継ぎ

- WU-607-flow の 2b:
  - 始まりは、主文脈がルート CP の一覧（module 15件・fixture 2件・テスト12件）を消した後の状態である。`runner` などが消えた module を import しているので、agy の試験の多くは import で失敗する。1. の形へ直すと戻る。
  - 参照実装は、`runner.py` のほかに、事前検査・観測の記録・run lock の中の流れ・inspect・外から来た文字列の扱いの5つの module へ分けて、どれも100行以内に収まった。分け方は固定しない。
  - 設定の3層の path を、版照会の後に解決し直さない。実行ファイルが消えていると解決に失敗し、理由を返せない（05e）。
  - `windows_binding.ps1` は試験で動かせない。残存の確認は、同じ path の `agy.exe` のプロセスを大文字小文字を区別せずに探し、path を読めない `agy.exe` があれば残っているとみなす（止まる側）。入力の JSON の欄は変えない（実機の手順が使う）。失敗の応答の `reason` も `windows_binding_unverified` に合わせる。10a は欄の名前しか比べないので、2b の独立レビューは残存の判定の式を読み、定数や、当たることの無い比較でないことを確かめる（実機での確認は WU-607-st）。
  - 1.4 の関数と欄を消す。UT-TD-607-managed の 2.「依存の約束」は `held_cohort_directory` を挙げているので、消すときに直す。
  - path の在否と種別を、`Path.is_dir` などの照会が例外を出すかどうかで決めない。辿れない path で、Python 3.13 までは例外を出し、3.14 からは False を返す（CI は 3.x の最新）。依頼元の在否は、`stat` が `FileNotFoundError` か `NotADirectoryError` のときだけ `workspace_missing` にすると、どの版でも R13 の理由になる。形の正しくない会話 ID では、同じ ID の記録の在否を調べない（長すぎる ID で同じ差が出る。13c）。
  - 完了済みの `worktree_registry.py` を同じ理由で直す（14a〜14c）。`is_main_worktree` と `linked_admin_directory` は、`.git` の種別を `lstat` で決め、上の2つのほかの失敗を外へ出す。管理 file の指す path が循環する symlink を通れば、どの版でも失敗にする（`Path.resolve` は 3.13 から例外を出さない）。直したら、UT-TD-607-managed の 2. と 6. の「flow の 2b までは」の記述を外す。
  - R14 の文字は、Result に入れる値を作る `workspace_changes.changes`・`artifacts.collect_images`・`results.normalize` で替える。`results.normalize` は、記録に写せないほど深い入れ子の応答も断る（15b）。
  - `workspace_changes.snapshot` は、directory の深さが再帰の上限に届く依頼元で `RecursionError` を出す。`workspace_snapshot_incomplete` に変えるか、再帰をやめる（15a）。
  - Green 化の後に、6. の script と範囲をそのまま使って照合する。command gate は、この script の起動を Claude の issue-implementer に許さない。実行者は、2026-12-27 9:11 JST までは、2b を代行する Claude（実装と続けて行う。オーナーの決定で、Issue #607 の issuecomment-7991227090）。その後は、ルート CP の「計測の実行者」による。
  - Python 3.10 での専用 discover は主文脈が実行する（UT-TD-607-managed の 9.）。
- WU-607-setup の 2a: CLI に `setup` を足しても、`inspect` と `run` の引数は 1. のまま保つ。lock は引数なしの `held_run_lock()` で取れる。setup apply と run が同時に来たときの run の理由は `agy_run_lock_busy`。
- WU-607-docs: 葉 CP の failure_behavior に無い理由の回復を troubleshooting に足す。
  - `settings_global_write_failed`: 設定は元のまま。空き容量と directory の権限を直してから依頼し直す。照合の間に依頼元が条件を外れた（worktree を消した・動かした）ときも出る。次の run が依頼元の理由を返すので、それに従う。
  - `settings_global_changed_during_run`: run の間に別のプログラムが global を書き換えた。それを止めてから依頼し直す。管理形でなくなっていれば、次の run が分類の理由で止まる。
  - `executable_identity_mismatch`: agy の更新などで、run の間に実行ファイルが変わったか消えた。終わってから依頼し直す。版が変わっていれば、次の run が版の理由で止まる。
  - `executable_identity_unverified`: 許さない symlink（home を引けず確かめられないときを含む）か、SHA-256 を計算できない（読めない・256 MiB を超える）実行ファイル。
  - `windows_binding_unverified`: Windows 側の照合の失敗（時間切れを含む）。`agy_version_unverified_or_mismatch` は、版の違いのほか、版照会の時間切れ・起動の失敗・標準エラーへの出力でも出る。時間切れなら、どちらも依頼し直せばよい。
  - `permission_path_invalid`・`workspace_path_unstable_on_windows`・`worktree_metadata_unreadable`・`agy_run_lock_unavailable`: UT-TD-607-managed の 9. と UT-TD-607-lock の 6. の回復を書く。`permission_path_invalid`・`executable_unavailable`・`brain_unavailable` は、path の途中の directory に権限が無いか、名前が長すぎるときも出る。path か権限を直す。
- WU-607-st: 事前検査で止まった run（1.2 の 1.・2.）は、受付時の指紋が null になる。残存の確認は実機でしか動かないので、最初の成功した run で `agy_process_still_running` が誤って出ないことと、次の1回で残存を検出することを確かめて記録する。
  - ST-TC-607-11 の (A) か (B) で、P の agy が動いていて Q が返った後に、A を cwd にして、ラッパーと同じ引数・環境変数・入力で helper の script を1回だけ直接起動する（`N` は A の native 表記 `//wsl.localhost/<distro><A の path>`）。`inspect` は子プロセスを起動せず、P の間の `run` は lock で止まるので、CLI では残存の欄を見られない。script は読取だけで、agy を起動せず、設定も lock も書かず、run も増えない。
    ```bash
    AGY_CLI_DISABLE_AUTO_UPDATE=true WSLENV=AGY_CLI_DISABLE_AUTO_UPDATE/w /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File 'N/agy_delegate/windows_binding.ps1' <<< '{"nonce":"00000000000000000000000000000000","native_executable":"C:\\Users\\<利用者>\\AppData\\Local\\agy\\bin\\agy.exe","native_workspace":"N"}'
    ```
    応答の JSON の `ok` と `agy_process_running` がどちらも true なら合格。`ok` が false か、実行の前後の UTC の時刻が P の `agy_started_utc` から `agy_finished_utc` までに入らなければ判定不能とし、もう一方の (A)・(B) で行う（P の依頼は、これに足りる時間続く内容にする）。時刻が入っていて `agy_process_running` が false なら、残った agy を見落とすので、以後の run を止めて script を直す。
- 後続 WU 共通: 新しい支援 `synthetic_machine.py`・`child_boundary.py`・`run_flow_case.py` と、`tests/unit/agy_delegate_fixtures.py`・`agy_runtime_cohort_fixture.py` を使うと、正常な環境から1か所だけ崩した run を試せる。

## 8. 2b 審査の是正で足した試験（Python 3.12.3）

round 65（F-607-162）: 日本語を表せない stdout では、inspect と run の報告（依頼元の案内、変わった file の日本語の名前）と `--help` の説明文が `UnicodeEncodeError` になり、理由・結果・使い方を返さなかった。setup の報告だけが持っていた書き方を `command_output.py` に移して、inspect・run にも使い、`--help` の書き直しを足した（1.5）。setup の側の是正（F-607-163）は UT-TD-607-setup の 7.。

- 足したのは 16a〜16d の4試験。TestDesign の `ut_tc` には入れない（理由は UT-TD-607-managed の J29 と同じ）。
- 直す前（4c724a14）は、16a の2つの操作、16b の「ASCII」と「cp932 で別の文字になる名前」、16c の「ASCII」が失敗する（cp932 は、別の名前で報告される。ほかは `UnicodeEncodeError`）。16b の残る2つ（表せる名前）と 16c の「UTF-8」は変えてはいけない出力を、16d は変えてはいけない終了コードを固定するので、直す前も通る。直した後は、すべて通る。
- 変異: 常に ASCII で書く → 16b／常にそのまま書く・表せない文字を `?` に替える → 16a・16b／符号化できるかだけを見る → 16b／stdout が在ることを前提にする → 16d／`--help` を書き直さない・常に escape にする・書けなければ黙る → 16c。
- Python 3.10 では、足した4試験も `environment_precondition_unmet` になる見込み（実測ではない）。
