# UT-TD-607-setup

Issue #607 の work unit **WU-607-setup** の単体テスト設計（工程2a）。変更前の設定の保全（`setup backup`）と、初回の設定適用（`setup apply`）の CLI の振る舞いを固定する。

- 入力: 葉 CP `agy_delegate/change_plan/CP-607.toml`（digest は TestDesign の `input_digest`）の interfaces「CLI」の setup の2項と「baseline」、I3・I8、failure_behavior の「setup backup の失敗…」。ルート CP `change_plan/CP-607.toml` の operational_verification の手順2・3。
- 上位の検証との対応: VD `verification_design/VD-607.toml` の ST-TC-607-12（U4。変更前の保全）と、ST-TC-607-05 の状態 ①（U1。適用の直後の run）。実機の確認は WU-607-st が行う。
- TC と支援: `tests/agy_delegate/`（2.・4.）。TestDesign: `test_design/TD-607-setup.toml`。Red ログ: `agy_delegate/verify/logs/UT-RED-607-setup-*.txt`。
- 著作: Claude（test-writer の代行。オーナー指示により、2026-12-27 9:11 JST までは Codex を使わない）。

## 1. interface 契約（2b はこの名前と形で作る）

### 1.1 コマンドと出力

```text
python3 -m agy_delegate setup backup --executable PATH
python3 -m agy_delegate setup apply --executable PATH --workspace W --backup PATH --backup-sha256 HEX
```

どちらも stdout に JSON を1行だけ出し、stderr には何も出さない。終了コードは、`reasons` が空なら 0、1つでもあれば 1。引数の誤りは 2（argparse の usage）。

| 欄 | 操作 | 値 |
|---|---|---|
| `reasons` | 両方 | 理由の固定の名前の list。成功なら空 |
| `guidance` | apply | 依頼元の案内（`workspace_guidance` の値）。無ければ空 |
| `backup_path`・`sha256`・`created_utc` | backup | 保全物の絶対 path、その bytes の SHA-256、作った時刻 |
| `applied_utc` | apply | 読み直しまで済んだ時刻。成功のときだけ持つ |
| `settings_sha256_before`・`settings_sha256_after` | apply | 適用の前（保全物と同じ値）と、lock を放す前に最後に見た global の SHA-256 |
| `baseline` | apply | 記録した baseline の中身 |

- 時刻は UTC の ISO 8601（`+00:00`）。得られなかった値は null。
- **何も書かずに断ったときは、値の欄がすべて null。** 逆に apply の `baseline` が null でなければ、baseline は書いてある（1.2 の 5. から先で失敗した）。
- 設定の中身と、`backup_path` 以外の path は出さない。例外は、どの引数・環境でも外へ出さない。子プロセスは起動しない。

### 1.2 検査と書込の順序

番号の順に行い、理由が出た段で止まる。同じ段で当たる理由は全部返す。

`setup backup`:

| 段 | 行うこと | 理由 |
|---|---|---|
| 1 | 実行ファイルの配置から global の file を決め、bytes を読む（解釈しない） | run と同じ `executable_unavailable`・`settings_executable_*` など、`settings_global_unreadable_or_invalid` |
| 2 | 置き場 `~/.local/share/agy-delegate/backup` と、その全ての祖先に `.git`（種別を問わない）が無いことを見る | `settings_backup_inside_git_worktree` |
| 3 | 置き場を（無ければ 0700 で作って）baseline と同じ検査で辿り、新しい file（0600）を作って書く | `settings_backup_exists`・`settings_backup_unwritable` |

- 名前は `settings-<created_utc の YYYYMMDDTHHMMSS とマイクロ秒6桁>Z.json`。在る file は、どの場合も変えない。書込の途中で失敗したら、作った file を消す。

`setup apply`:

| 段 | 行うこと | 理由 |
|---|---|---|
| 1 | 依頼元 W（run と同じ `workspace_reasons`）と実行ファイル | `workspace_*`・`permission_path_invalid` など、`executable_unavailable`・`settings_executable_*` など |
| 2 | run lock を1回だけ試みる。3.〜7. は lock の中で行う | `agy_run_lock_busy`・`agy_run_lock_unavailable` |
| 3 | 保全物の SHA-256 が、引数とも、今の global とも同じか | `settings_backup_unreadable`・`settings_backup_sha256_mismatch`・`settings_global_differs_from_backup` |
| 同 | global が JSON object で、`useG1Credits` が欠落か厳密な false か | `settings_global_unreadable_or_invalid`・`settings_global_credits_not_disabled` |
| 同 | project・shared が無いか、空でない許可のメンバを持たない JSON object か | `settings_project_permissions_present`・`settings_shared_permissions_present`・`settings_project_layer_unreadable_or_invalid`・`settings_shared_layer_unreadable_or_invalid` |
| 4 | baseline を記録する（`record_baseline`） | `settings_baseline_unwritable` |
| 5 | 3. の照合を、もう一度全部行う | 3. と同じ |
| 6 | W の管理形を書き、読み直す（`write_managed_permissions`） | `settings_global_write_failed`・`settings_global_write_unverified` |
| 7 | baseline と照合する（`baseline_reasons`） | `settings_global_other_members_changed`・`settings_project_layer_changed`・`settings_shared_layer_changed` |

- 保全物か global を読めなければ、その比較の理由（`mismatch`・`differs`）は付けない。
- 5. から先で失敗したら、baseline は残し、設定は戻さない。

### 1.3 試験が前提にする production の名前

外れると試験が失敗する。

- `agy_delegate.cli` の `main(argv)`。
- `agy_delegate.setup_backup`: `backup_directory()`（置き場の path を返す。`passwd_home` を使い、`HOME` を使わない。試験は書く前にこれで書き先を確かめる）と、module 属性 `utc_now`（`run_observations.utc_now` を import した名前。1回だけ呼び、`created_utc` と file の名前の両方に使う）。
- `agy_delegate.setup_apply`: apply の処理を置く module。中の関数の名前は固定しない。
- module 属性として呼ぶもの: `pwd.getpwuid`・`fcntl.flock`・`os.replace`（baseline と設定の置換）・`cohort_paths._check_directory`。
- 支援が使う既存の公開名と、試験が直接呼ぶ `workspace_guidance`・`record_baseline`・`classify_global_permissions`・`runner.run` は、UT-TD-607-managed の 2.、UT-TD-607-lock の 1.、UT-TD-607-flow の 1.1 の形のまま使う。

## 2. 試験の一覧

番号は `UT-TC-607-setup-` に続く部分。種類は、正=正常、境=境界、失=失敗、回=回復。どの試験も CLI の `main` を通し、production の検査を差し替えない（差し替えるのは時計・割込み・書込の失敗だけ）。
どの呼出しも、1行の JSON・終了コード・欄・秘匿・子プロセス0を確かめ、断る試験は、依頼元・設定・一時 home の全 file が変わらないことを確かめる（中身の無い `run.lock` は除く）。

| 番号 | 種類 | 確かめること | CP の根拠 | file |
|---|---|---|---|---|
| 01a | 正・境 | 設定と同じ bytes の新しい file が1つ増えるだけで、設定は変わらない。JSON でない設定も写す。umask が 0 でも 0700 と 0600 | CLI の setup backup・I8（ST-TC-607-12） | `test_setup_backup.py` |
| 01b | 失・回 | 同じ名前の保全物を上書きしない。日時が進めば別の file に写す | 「新規作成だけ」・「保存先の file が既にある」 | 同上 |
| 01c | 失 | 設定を読めなければ、置き場も作らない | 「設定を読めない」 | 同上 |
| 02a・02b | 失・回 | 置き場か祖先の `.git`（directory・file）で断る。作業ツリーへ向かう symlink を辿らない | 「保存先の祖先に .git があれば何もせず失敗する」（ST-TC-607-12 の (1)） | `test_setup_backup_place.py` |
| 02c | 失 | 容量の不足・決められない home・0700 でない置き場。途中の file を残さない | setup backup の失敗 | 同上 |
| 04a | 正 | 何も無いマシンで、lock の中で baseline、設定の順に書く。変えるのは permissions だけ。報告が書いた file と一致し、次の run が動く | setup apply・I3（ST-TC-607-05 の ①） | `test_setup_apply.py` |
| 04b | 回 | permissions・ほかのメンバ・層が変わって止まった run が、保全と適用のやり直しで動く。空の許可のメンバ、層の不在、`useG1Credits` の欠落を受け入れる | ルート CP の「再確認の手順」 | 同上 |
| 05a | 失・回 | 保全物・引数・今の設定のどれかが食い違うか、保全物を読めない。揃えば適用できる | I8 | `test_setup_apply_refusals.py` |
| 05b | 失 | `useG1Credits` の値、解釈できない global、保全の後に読めなくなった global | setup apply の失敗 | 同上 |
| 05c | 失 | 層の許可のメンバ（4つの名前、入れ子、list の中）と、解釈できない層 | 同上 | 同上 |
| 05d | 失 | 3. の段の理由を全部返す | failure_behavior「複数に当たれば全部を返す」 | 同上 |
| 06a・06b | 失 | 依頼元の条件と案内、辿れない path・長すぎる名前・配置の違う実行ファイル | 「W が依頼元の条件を満たさない」 | `test_setup_inputs.py` |
| 06c | 失・回 | run lock の busy（1回の試行。保持者の lock を残す）と、置き場の不備 | I5・「待たない」 | 同上 |
| 06d | 失 | 操作か必須の引数の欠落、設定の path を渡す引数 | CLI | 同上 |
| 07a・07b | 失 | lock を取る直前と、照合の後に変わった設定を、上書きしない。照合の後に層へ許可が足されたら、設定を書かない | I3・「一致するときだけ」 | `test_setup_apply_disturbed.py` |
| 07c | 失・回 | baseline か設定を書けないとき、設定は元の bytes のままで、baseline は CP のとおり残る。同じ保全物でやり直せる | 「baseline を書いた後に設定の書込が失敗したとき」 | 同上 |
| 07d | 失 | 書いた直後に permissions・ほかのメンバ・層が変わったら、成功と報告しない | I3 の読み直し | 同上 |

03 は欠番。

## 3. CP の文言だけで決まらず選んだ読み

細部を作り手が決めてよいことは FBK-20261208-ロック待ちの細部は実装で決める による。

| # | 選んだ読み | 理由 |
|---|---|---|
| R1 | 保全は設定を解釈しない。壊れた JSON も写す | 保全の目的は、変える前の bytes を残すこと。適用は 3. の段で断る |
| R2 | 置き場は baseline と同じ辿り方で検査し、symlink・所有者・mode の違いは直さずに `settings_backup_unwritable` | `.git` を探す祖先は path の字面で決まる。symlink を辿ると、作業ツリーの中に書きうる |
| R3 | 「空でない permissions・allow・ask・deny のメンバ」は、どの深さでも数える。object と array しか入っていない値は空とみなす | #628 の実測（`docs/methods/agy-runtime-evidence-628.md`「段階B2a」）では、agy の画面で足した許可が root の2段下の `allow` に入り、消した後に空の入れ物が残りえた。直下だけを見ると見落とし、入れ物を断ると戻せない |
| R4 | 解釈できない project・shared は断る | 許可のメンバが無いことを確かめられない |
| R5 | baseline を記録した後に照合をやり直し（5.）、書いた後に baseline と照合する（7.） | 3. と 4. の間に層へ足された許可を baseline に取り込むことと、成功と報告した設定で次の run が止まることを防ぐ。UT-TD-607-managed の 4b(1) は、読み直しでほかのメンバの変化を見るかを固定していないので、setup の側で見る |
| R6 | 1. の段（依頼元と実行ファイル）を lock の前に見る | run と同じ順。lock の置き場も作らずに返せる。試験は順を固定しない |
| R7 | 日時をマイクロ秒まで名前に入れる | 続けて保全したときに、名前の重なりで失敗しない |

固定しないこと:

- 5. の確認から設定の置換までの間（短い）に、lock を取らないプログラムが global を変えた場合。置換は比べて書く操作ではないので、上書きを防ぎきれない。
- `--backup` の path が、保全の置き場の中か、Git の管理外か。CP の条件は SHA-256 だけで、ST-TC-607-12 の (1) が実機で見る。
- `agy-delegate` の directory の mode の扱い（0700 を求めてよい）、理由の並び。

## 4. 環境

- `setup_case.py`（共通の前提と CLI の呼出し）を足した。土台は `run_flow_case.py` の合成のマシンで、一時の passwd home から baseline と置き場を消した状態から始める。書く前に、保全の置き場が一時 home の下であることを確かめる。
- `temporary_place.py` は、祖先に `.git` の無い一時 directory の置き場を選ぶ。`/tmp/.git` が残っているマシンでは、一時 home を `/var/tmp` か `/dev/shm` に作る。どれも使えなければ `environment_precondition_unmet` で失敗する。
- 容量の不足は、書ける file の大きさの上限（`RLIMIT_FSIZE`）で起こす。書き方に依らず、途中まで書いて失敗する。
- 実時間の待機は無い。実際の home・Windows 側の設定・agy・PowerShell に触れない。

## 5. 2a の結果（Python 3.12.3）

- Red: 6 file の20試験が、すべて `implementation_missing: agy_delegate.setup_backup` だけで失敗する。既存の試験は変わらない（`discover -s tests/agy_delegate` は223件で失敗はこの20件だけ、`discover tests` は3639件が OK）。
- 最小の実装（`tmp/` に置き、commit しない）で、20試験がすべて通る。固定しない所を変えた4つの形（1. の段を lock の中で見る、保全物を一時 file からの link で作る、層を再帰せずに調べる、理由の並びを変える）でも通る。
- 変異: 最小の実装に壊し方を1つずつ入れた67個は、どれも1試験以上で失敗する。

| 守ること | 壊し方 → 検出した試験 |
|---|---|
| 保全物を Git の外に置く | `.git` を見ない・置き場だけか home までを見る・directory のときだけ断る → 02a／symlink を辿る → 02b |
| 保全物を壊さない・残さない | 在る file を上書きする・消す → 01b／途中の file を残す・mode を直す → 02c／0644 で作る → 01a |
| 保全より先に変えない | 引数か今の設定と比べない・引数だけを今の設定と比べる → 05a／設定を書き直す → 01a |
| run lock の中で書く | lock を取らない・途中で放す → 04a／照合を lock の前だけで行う → 07a／待つ・取り直す → 06c |
| 照合と書込の間の変化 | baseline の後に比べ直さない・global だけを比べ直す → 07b／書いた後に照合しない・読み直しの不一致を無視する → 07d |
| 途中の失敗 | 置換でなく直接書く → 04a・07c／失敗を成功とする・例外を出す・保全物を書き戻す・baseline を消す → 07c／適用の時刻を返す・baseline を報告しない → 07b〜07d／baseline を後に書く → 04a |
| 適用の条件 | `useG1Credits` を真偽で見る・欠落を断る → 05b・04b／層の直下だけ・`permissions` だけ・片方の層だけを見る・読めない層を無いとみなす → 05c／空の入れ物を断る → 04b／依頼元を見ない・案内を付けない → 06a |
| 報告 | 終了コードを常に 0 にする・path か中身を出す・理由を1つだけ返す・例外の文面を理由にする → 05a・05d ほか |

## 6. 引き継ぎ

- WU-607-setup の 2b:
  - 置き場の辿り方は `cohort_paths.held_private_state_directory` を、親の directory（`.local/share/agy-delegate`）を渡せる形にして使う。第1引数に末尾の要素を渡す今の呼出しは変えない（UT-TC-607-managed-33a・33b）。
  - `write_managed_permissions` は、`OSError`・`ValueError` のほか、深すぎる入れ子で `RecursionError` も出す。どれも `settings_global_write_failed` にする。層の入れ子を再帰で調べるなら、同じ例外を層の理由にする（05c）。
  - `inspect` と `run` の引数と振る舞い、agy-delegate 担当の command gate（`inspect` と `run` だけ）は変えない。
- Python 3.10 での専用 discover は主文脈が行う（UT-TD-607-managed の 9.）。足した20試験は、どれも合成のマシンの前提で `environment_precondition_unmet` になる見込みで、収集の失敗と ERROR は無い見込み。
- WU-607-docs: README の初回の設定適用に、1.1 のコマンドと欄を書く。troubleshooting に、1.2 の理由のうち葉 CP に無いものの回復を足す。
  - `settings_global_differs_from_backup`: 設定が保全の後に変わった。変化が許可を広げないことを確かめ、`setup backup` からやり直す。成功した適用の後に同じ保全物でもう一度適用したときも出る。
  - `settings_backup_unwritable`・`settings_baseline_unwritable`: 置き場の所有者・mode・symlink・空き容量か、利用者情報を直す。
  - `settings_*_permissions_present`・`settings_*_layer_unreadable_or_invalid`: project か shared に許可がある、または中を確かめられない。ラッパーは直さないので、agy の画面で許可を消すか、file を直してから保全からやり直す。
  - `settings_global_write_failed`・`settings_global_write_unverified` と 7. の理由: baseline は新しくなっている。原因を除き、`setup backup` からやり直す（設定が変わっていなければ、同じ保全物で適用してもよい）。
- WU-607-st（実施者は主文脈）:
  - 手順2の前に、`ls -ld ~/.local/share/agy-delegate ~/.local/share/agy-delegate/backup` で mode を見る。在って 0700 でなければ `settings_backup_unwritable` になりうるので、`chmod 700` で直してから保全する。無ければ、そのままでよい。
  - ST-TC-607-12 の (4) と「最初の変更の時刻」は、apply の `settings_sha256_before` と `applied_utc` を使う。apply が 5. から先で失敗したときも、その報告を記録に残す。設定が変わっていれば、最初の変更はその時である（`applied_utc` は null なので、`baseline.recorded_utc` より後と読む）。
