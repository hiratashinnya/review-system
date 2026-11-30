# IT-TC-607 agy_delegate — 校正入口と通常 run の結合テストケース

- 作成：ac-designer（Claude Code (AI)）／TD：[IT-TD-607](IT-TD-607.md)。
- 本書はケース仕様である。各ケースは工程 2a で test-writer が Red の実テストとして `tests/agy_delegate/` に置く（配置は `.ai/agents/creation-stage-contract.md:45`）。既存の cohort 系単体テストの fake（Windows helper・agy 子プロセス・一時 home）を再利用してよい。
- 判定時点は H'（[ST-TD-607](ST-TD-607.md) §1.3）。実機を使わないので、CI と同じ環境で実行する。実行主体は CI で、記録は H' を head とする `tests` workflow の run のログ（ST-TD-607 §1.9）。各ケースは CI の job が発見して実行する位置と形で置く（例：`python3 -m unittest discover tests` が辿れる package 構成）。
- ST-TC との対応：IT-TC-607-AD-04-2・AD-04-3 の CI での合格が ST-TC-607-07-1 の import と起動の条件を、AD-04-1 が ST-TC-607-07-4 を裏付ける。

| TC | TD | 前提・手順 | 期待結果（合格条件） |
|---|---|---|---|
| IT-TC-607-AD-01-1 | AD-01 | fake の Windows helper が校正時と同じ binding・files を返す環境で、校正入口を実行する。続けて同じ Request で `runner.run` を呼ぶ | 発行結果の `state` が `committed`。`run` の結果の `classification` が `success_candidate`、agy の fake の prompt 起動が1回 |
| IT-TC-607-AD-02-1 | AD-02 | 観測 bool を1つ false にした場合、account 申告記録を与えない場合、generator source の hash が校正の途中で変わる場合の3通りで、校正入口を実行する。3通り目は repo のファイルを書き換えず、校正入口と `agy_delegate.cohort_calibration` がそれぞれ参照する `current_generator_sha256` を `unittest.mock.patch` で置き換え、1回目は実際の値、以後は別の64桁の小文字16進を返させる（`tests/unit/test_agy_delegate_cohort_calibration.py:65` と同じ方法） | 3通りとも終了コード 0 以外、固定の理由（3通り目は `cohort_generator_mismatch`）、stderr に `Traceback` が無い。private state に proof と index が無い。テストの前後で repo の作業ツリーに差分が無い |
| IT-TC-607-AD-02-2 | AD-02 | marker 作成後・unlink 前の段で書込を失敗させて校正入口を実行し、その後 `runner.run` を呼ぶ | 発行結果の `state` が `pending`、marker が残る。`run` で agy の fake の起動が0回 |
| IT-TC-607-AD-03-1 | AD-03 | AD-01-1 の発行の後、(a) 一時 home 内の fake の global 設定の bytes を1 byte 変える、(b) permissions の allow に rule を1件足す、の2通りで `runner.run` を呼ぶ | 2通りとも agy の fake の起動が0回、`classification` が `success_candidate` でない |
| IT-TC-607-AD-04-1 | AD-04 | `agy_delegate.cli.main` に `run` の必須引数と、proof の path にあたる未知引数（例 `--proof <path>`）を与える | `SystemExit` の code が 2 |
| IT-TC-607-AD-04-2 | AD-04 | 新しい interpreter で `agy_delegate.runner` を import し、`sys.modules` に入った module を列挙する。別に、校正入口の module を import して、`sys.modules` の各 module のファイル path を列挙する | 前者に `agy_delegate.cohort_calibration`（と P1 の別 module）が無い。後者に repo の `tmp/` 配下の path が無い |
| IT-TC-607-AD-04-3 | AD-04 | 校正入口を、新しい interpreter の子プロセスとして repo root を cwd に引数なしで起動する（P1 が `agy_delegate.cli` の verb なら、その verb を引数なしで起動する） | 終了コードが 0 以外で、stdout か stderr に usage または固定の拒否理由がある。stderr に `Traceback` と `ModuleNotFoundError` が無い |
