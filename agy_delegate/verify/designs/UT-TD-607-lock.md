# UT-TD-607-lock

Issue #607 の work unit **WU-607-lock** の単体テスト設計（工程2a）。対象は、マシン全体で1つの run lock の取得と解放だけである。

- 入力: 葉 CP `agy_delegate/change_plan/CP-607.toml`（digest は TestDesign の `input_digest`）の interfaces「run lock」・invariants の I5・failure_behavior の `agy_run_lock_busy`・operational_verification の「WU-607-lock の 2a」。
- 上位の検証との対応: VD の U3 (3)、ST-TC-607-11（同時の依頼とロック）、NOTE-3 の I-9 の「待たずに」。実機の確認は WU-607-st が行う。
- TC: `tests/agy_delegate/test_run_lock.py`（2b の是正で足した 05c だけは `tests/agy_delegate/test_passwd_home_unavailable.py`）。支援: `tests/agy_delegate/run_lock_case.py`（既存の `private_home.py`・`managed_support.py` を使う）。
- Red ログ: `agy_delegate/verify/logs/UT-RED-607-lock-test_run_lock.txt`。TestDesign: `test_design/TD-607-lock.toml`。
- 著作: Claude（test-writer の代行。オーナー指示により Codex を使わない）。

## 1. interface 契約（2b はこの名前と形で作る）

CP は module と関数の名前を決めていないので、ここで固定する。module は `agy_delegate/run_lock.py`、公開名は `held_run_lock()` の1つ。

`with held_run_lock():` の中が、run lock を持つ区間である。

- 取得: 置き場 `managed/v1` を（無ければ作って）辿り、その中の `run.lock` を開き、`fcntl.flock` の `LOCK_EX | LOCK_NB` を1回だけ試みる。
- 取れない: 待たずに `ValueError("agy_run_lock_busy")`。本体に入らない。保持者の lock と file には触れない。
- 保持者の有無と関係の無い失敗: `ValueError("agy_run_lock_unavailable")`。本体に入らない（3. の R3）。
- 解放: 本体が正常に終わっても例外で終わっても fd を閉じる。本体の例外はそのまま外へ通す。file は残す。
- fd は非継承。file に何も書かない（期限・PID も記録しない）。

試験が前提にする実装の形:

- 置き場は `managed_state_directory.held_state_directory(create=True)` で辿る。辿り方と検査を写さない。
- `fcntl.flock` は module 属性として呼ぶ。`from fcntl import flock` の形は試行を観測できないので、試験が最初に断る。

## 2. 試験の一覧

| TD・TC | 確かめること | 種類 | CP の根拠 |
|---|---|---|---|
| 01 | 置き場がまだ無い状態から取れる。run の間は別の fd から共有でも取れない。終わると取れ、fd が残らず、`run.lock` は同じ file のまま、空で残る | 正常・境界（最初の取得） | 置き場、LOCK_EX、fd を閉じて解放、file を消さない、期限を記録しない |
| 02 | 別の fd が保持中なら、試行1回（sleep なし）で `agy_run_lock_busy`。保持者は lock を持ったままで、file は同じで空のまま。保持者が放した後は取れる | 失敗・回復 | 1回だけ試みる、待たない、強制解除しない、file を消さない、期限を記録しない |
| 03 | run の中の `BlockingIOError` と `KeyboardInterrupt` で解放し、同じ例外が外へ出る。file は空のまま | 失敗・回復 | 例外を含む終了で解放、期限を記録しない |
| 04 | 保持者の fd が非継承 | 正常 | fd を子プロセスへ継承しない |
| 05a | 置き場を作れない（ENOSPC）・flock が busy 以外で失敗する（ENOLCK）なら `agy_run_lock_unavailable` で、本体に入らない | 失敗 | I1（run lock の保持中に限り起動する）。R3 |
| 05b | 置き場の mode が 0700 でない・`run.lock` を開けないときも同じ | 失敗 | 同上 |
| 05c | passwd に実行 UID の entry が無く、置き場を決められないときも同じ（2b 審査 round 53 の F-607-135。結果は UT-TD-607-managed の 11.） | 失敗 | 同上 |

## 3. CP の文言だけで決まらず選んだ読み

細部を作り手が決めてよいことは FBK-20261208-ロック待ちの細部は実装で決める による。

| # | 選んだ読み | 理由 |
|---|---|---|
| R1 | 失敗は、理由の名前だけを持つ `ValueError` で返す | 既存の `records.execution_lock` と同じ形で、runner は `ValueError` の文字列を理由にする |
| R2 | 取得の中で置き場の directory を作る | setup apply は、baseline を初めて書く前に run lock を取る（CP の setup apply の順）。その時点で `managed/v1` は無い |
| R3 | 置き場や file を使えない失敗（所有者・権限・空き容量などの問題と、passwd に実行 UID の entry が無く置き場を決められない場合。05a〜05c）を、`agy_run_lock_unavailable` として busy と分ける | CP に定めが無い。busy の回復は「別の run が終わってから依頼し直す」で、所有者・権限・空き容量や利用者情報の問題は待っても直らない。CP は同じ理由（回復が違う）で lock ごとに理由名を分けている |
| R4 | 「待たずに」は、flock の試行が `LOCK_NB` 付きの1回だけで、`time.sleep` を呼ばないことで確かめる | CP が形を 2a に任せている。経過時間で判定すると、マシンの負荷で結果が変わる |
| R5 | run の中で起きた例外を lock の理由に変えない | busy は「agy を起動していない」ことを意味する。起動の後の失敗を busy と返すと、依頼側が誤ってやり直す |
| R6 | 別の run は、同じプロセスの別の fd で代える | flock は開いた file ごとに効くので、別プロセスと同じ競合になる。プロセスが異常終了したときの解放は OS が行い、それを妨げるのは fd の継承だけなので 04 で固定する |

固定しないこと: `run.lock` の mode、symlink や hardlink の `run.lock` の扱い。置き場は 0700 で、その中を書き換える攻撃者は想定しない。

## 4. 環境

- lock は一時 home に置く。取得の前に、書き先が一時 home の下であることを確かめ、外れたら取得せずに失敗する。実 home には触れない。
- 開いている fd は `/proc/self/fd` で調べる（ラッパーは WSL で動く）。Python 3.10 でも、前提違反にならずに動く。
- file が空であることは、lock の保持を調べるたびに確かめる（支援の `is_held`）。前の中身と比べるだけでは、毎回同じ値を書く実装を見逃す。
- file を作り直していないことは、01 が、取得の後に付けた hardlink と同じ file かどうかで確かめる。消した file の inode の番号は再利用されるので、番号だけを比べると見逃す。

## 5. 2a の結果

- Red: 6試験すべてが `implementation_missing: agy_delegate.run_lock` だけで失敗する（ログのとおり）。
- 最小の実装: contextmanager の形と class の形の2つで、6試験すべてが通る。Python 3.10.20・3.12.3・3.13.14 で同じ。
- 変異: 最小の実装に壊し方を1つずつ入れた34個が、3つの版のどれでも、少なくとも1試験で失敗する。実装と変異は `tmp/` に置き、commit しない。

| 壊し方 | 失敗する試験 |
|---|---|
| 待つ flock・sleep を挟む再試行・sleep の無い再試行 | 02 |
| 共有 lock、PID を書いて解放のときに消す、fd を閉じる前に file を消して作り直す | 01・02 |
| fd を閉じた後に file を消して作り直す | 01 |
| lockf・lock を取らない | 01・02・05a |
| 解放のときに file を消す | 01・02・03 |
| busy のときに file を消す・消して奪う・file に書く・fd を閉じ忘れる | 02 |
| file が在れば busy とみなす | 02・03 |
| 例外で解放しない・中断だけ解放しない・run の `BlockingIOError` を busy に変える・例外のときだけ file に書く | 03 |
| 解放しない・unlock だけで fd を閉じない、取得の後に PID・期限（小数の秒、整数の秒）を書く、解放のときに file に書く | 01・02・03 |
| 本体の前に解放する | 01・02・04 |
| fd を継承させる | 04 |
| busy 以外の flock の失敗を無視して本体に入る | 05a |
| すべての失敗を busy にする・`OSError` を理由に変えない | 05a・05b |
| directory の検査の理由をそのまま出す | 05b |
| 置き場を作らない | 01・02・03・04 |
| 別の file 名を使う | 01・02・03・04・05b |
| `flock` を import 時に束縛する | 全部（最初に断る） |

## 6. 引き継ぎ

- 2b: `managed_state_directory.py` の docstring は置き場を「baseline の置き場」とだけ書いているので、run lock も置くことを足す。`run_lock.py` は Python 3.10 で import できる形に保つ（UT-TD-607-managed の 9.）。
- WU-607-flow の 2a:
  - workspace lock の後に `with held_run_lock():` に入り、版照会・Windows helper・設定の書込・agy の起動・実行記録の書込をその中に置く。取れなかったときに workspace lock を放し、記録を書かず、設定と agy に触れないことを試験する（CP の「WU-607-flow の 2a」の (1)）。
  - `lock_attempts` は、この関数からは分からない。CP は「各試行の呼出しの箇所で1要素を足す」とするので、`held_run_lock` に試行を記録する先を渡す引数を足し、flock を呼ぶ所で足すのがよい。引数の無い呼出しの振る舞いは、ここの試験のまま保つ。
  - `agy_run_lock_unavailable` も、agy を起動しない理由として返す。同じ `ValueError` が run の中からも出うるので、記録を書くかどうかは、本体に入ったかどうかで決める。
- WU-607-setup の 2a: setup apply が何も書かずに失敗する場合でも、lock の取得で `managed/v1` の directory と空の `run.lock` はできる。「何も書かない」の試験は、設定と baseline について行う。
- WU-607-docs: `agy_run_lock_unavailable` の回復を troubleshooting に足す。主な原因は次の2つで、どちらも直してから依頼し直す。
  - 置き場の所有者・権限・空き容量の問題: それを直す。
  - passwd に実行 UID の entry が無く、置き場を決められない（05c）: 利用者情報の照会を直し、`getent passwd "$(id -u)"` が entry を返すことを確かめる。同じ原因で出る他の失敗は UT-TD-607-managed の 9.。
