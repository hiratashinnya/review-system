# IT-TD-607 agy_delegate — 校正入口と通常 run の結合テスト設計

- 作成：ac-designer（Claude Code (AI)）／VD 葉：`agy_delegate/verification_design/VD-607.toml`（ID `VD-607-agy-delegate`）
- 対象境界：校正入口（P1）↔ `cohort_calibration.publish_session_calibration` ↔ `cohort_publication`（private state への発行）↔ 通常 `run`（`runner.run` → `runtime.verify_runtime` の proof 読取と照合）。
- 記号 P1〜P7 は [ST-TD-607](ST-TD-607.md) §1.6。TC は [IT-TC-607](IT-TC-607.md)。
- 実機（Windows・agy 実行ファイル）を使わない。Windows の read-only helper と agy 子プロセスは既存の cohort 系単体テストと同じ fake で置き換え、起動回数を数える。private state の保存先は既存テストと同じ方法で一時 home へ向ける。

### IT-TD-607-AD-01 校正入口から通常 run までの正常系
- 上位：ST-TD-607-07（3）・ST-TD-607-09（2）／Issue AC7・AC9
- 1b依存：P1・P7
- 合格条件：fake の環境で校正入口を実行すると発行結果が `committed` になり、続けて同じ workspace・settings・executable で通常 `run` を呼ぶと、proof の照合を通って agy の fake が1回起動され、`classification` が `success_candidate` になる。

### IT-TD-607-AD-02 校正入口の失敗の伝わり方
- 上位：ST-TD-607-07（2・3）／Issue AC7／`docs/methods/agy-runtime-cohort-628.md:18`（marker 作成前の失敗は not_started、作成後 unlink 前の失敗は pending）
- 1b依存：P1・P7
- 合格条件：
  1. 観測 bool の false、account 申告記録の欠落、校正中の generator source の変化のそれぞれで、校正入口は終了コード 0 以外で終わり、固定の理由を出し、stderr に `Traceback` が無い。proof と index が作られない。
  2. marker 作成後の失敗を起こすと pending のまま marker が残り、その後の通常 `run` は agy の fake を1回も起動しない。

### IT-TD-607-AD-03 発行後の設定変化で通常 run が止まる
- 上位：ST-TD-607-07（4）・ST-TD-607-08／Issue AC7・AC8／`docs/methods/agy-runtime-cohort-628.md:22`（binding の変化で即失効）
- 1b依存：P1
- 合格条件：AD-01 の発行の後で global 設定の bytes を1 byte 変える、または permissions に rule を1件足すと、通常 `run` は agy の fake を1回も起動せず、`classification` が `success_candidate` にならない。

### IT-TD-607-AD-04 通常 run の入口と校正入口の分離、`tmp/` への非依存
- 上位：ST-TD-607-07（1・4）／Issue AC7／`agy_delegate/README.md:30`（通常 run に proof path/manifest/verified flag を注入する入口は無い）
- 1b依存：P1
- 合格条件：
  1. `python3 -m agy_delegate run` の引数解析が、proof の path・manifest・検証済みフラグにあたる引数を受け付けない（未知引数として終了コード 2）。
  2. 通常 run の経路（`agy_delegate.runner` から辿れる import）に、校正の発行を始める module（`agy_delegate.cohort_calibration` と、P1 の校正入口が別 module ならその module）が無い。snapshot の時点でこの条件が成り立っていることを 2a で基準 commit 上で確かめ、成り立たなければ test-writer は STOP する。校正入口を `agy_delegate.cli` の新しい verb にする場合も、`run` の処理がそれを呼ばない。
  3. 校正入口の module とその import 先に、repo の `tmp/` 配下のファイルが無い。
