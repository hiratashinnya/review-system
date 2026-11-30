# ST-TC-607 agy-mcp-bridge 撤去後に agy-delegate を実機で動かす — システムテストケース

- 作成：ac-designer（Claude Code (AI)）／TD：[ST-TD-607](ST-TD-607.md)。記号 E・G・W・S・B・H・H'・TR と P1〜P7 は ST-TD-607 §1 の定義。
- 判定時点・やり直し条件・判定区分・秘匿は ST-TD-607 §1.3〜§1.5 による。結果は TR（`agy_delegate/verify/reports/ST-TR-607.md`）に、TC ごとに実施時刻（UTC）・実施者・観測（秘匿後）・判定を記録する。
- 実機手順の実施順：08-1〜08-4（G の変更）→ 07-3（校正）→ 09-* → 10-* → 08-6・11-*（文書の最終確定）。G を変えると global の snapshot hash が変わり、それ以前に発行した proof は一致しなくなるため、校正は G の変更が終わった後に行う。07-3 以降に G を変えたら 07-3 からやり直す。

| TC | TD | 前提・手順 | 期待結果（合格条件） |
|---|---|---|---|
| ST-TC-607-01-1 | 01 | `gh pr view 680 --json state,baseRefName,mergeCommit` と `gh pr view 627 --json state,baseRefName,mergeCommit` を実行する | 両方 `state` が `MERGED`。#627 の `baseRefName` が `main`、`mergeCommit.oid` が `d185ae1c46e7b0a3ebfeb9d862954151b2227b43` |
| ST-TC-607-01-2 | 01 | H' の作業ツリーで `git merge-base --is-ancestor d185ae1c46e7b0a3ebfeb9d862954151b2227b43 H'` を実行する | 終了コード 0 |
| ST-TC-607-01-3 | 01 | Issue #607 本文を読み、ST-TC-607-09-* の判定を見る | 本文に「撤去前の実行確認は未実施」の記述があり、ST-TC-607-09-1・09-2 がともに合格 |
| ST-TC-607-02-1 | 02 | Issue #607 の本文とコメントから、撤去前のオーナー確認の記録を探す | 記録があり、(a) 削除対象2件（MCP 登録 `agy`・`agy-mcp-bridge` ディレクトリ）を名指しし、(b) オーナーの逐語またはオーナーの申告であり、(c) 確認の時刻が撤去の時刻より前である。記録が無ければ不合格（AI は記録を作らず、主文脈がオーナーへ申告を求める） |
| ST-TC-607-03-1 | 03 | E で `claude mcp list` と `claude mcp get agy` を実行する | `mcp list` の出力に名前 `agy` のサーバが無い。`mcp get agy` が見つからない旨を返す |
| ST-TC-607-03-2 | 03 | E で `/mnt/c/Users/<user>/tools/agy-mcp-bridge` の存在を確認する（`test -e`） | 存在しない（終了コード 1） |
| ST-TC-607-04-1 | 04 | ST-TC-607-03-* と ST-TC-607-10-* の TR の時刻を比べる | 10-* の通常 run が 2026-11-29 の撤去と 03-* の確認の後で、10-* がすべて合格 |
| ST-TC-607-05-1 | 05 | E で `~/.codex/config.toml` を Python の `tomllib` で読み、`mcp_servers` の key を列挙する。ファイル中の文字列 `agy-mcp-bridge` を検索する | TOML として読める。`mcp_servers` に `agy` が無い。`agy-mcp-bridge` が0件 |
| ST-TC-607-05-2 | 05 | 保全先（Issue 記録の `/home/<user>/.local/share/agy-mcp-bridge-backup/`）の `config.toml.before-agy-removal` を確認する | 通常ファイルとして実在する |
| ST-TC-607-06-1 | 06 | Issue #607 本文の撤去の実施記録を読む | 日時（2026-11-29）・実施者・保全物の場所の3項目がある |
| ST-TC-607-06-2 | 06 | 06-1 の場所で3つの保全物の bytes 長を取る（symlink を辿らない） | `agy-mcp-bridge-local.patch` が 13,367 B、`run-wsl.sh` が 513 B、`config.toml.before-agy-removal` が 9,664 B。いずれも通常ファイル |
| ST-TC-607-07-1 | 07 | H から `tmp/` の無い新しい作業ツリーを作り、校正入口を引数なし（または usage 表示の引数）で起動する。入口の module が import するものを列挙する | import error で終わらず、usage または固定の拒否理由を出す。import 先に `tmp/` 配下が無い。入口のファイルが `git ls-files` に出る |
| ST-TC-607-07-2 | 07 | P3 の手順文書を読む | 次の要素がすべてある：(a) 前提（E の条件、agy の版、ST-TD-607-08 の G の状態、account 申告記録）、(b) 実行するコマンドの全文（引数は入口の argparse と一致）、(c) 期待する出力（`state`・`proof_sha256`・`durability_confirmed`）、(d) 失敗時の扱い（`not_started`・`pending` の marker と、その後の明示再校正）、(e) proof の有効期限（24時間）と再校正が要る変化（版・source・OS/user/home・exe・W・設定）、(f) 原 bytes を永続化しないこと |
| ST-TC-607-07-3 | 07 | 08-1〜08-4 の合格後、E で 07-2 の文書のコマンドを書かれたとおりに実行する | 発行結果の `state` が `committed`、`proof_sha256` が64桁の小文字16進。`durability_confirmed` が false の場合はその警告が TR にある。Windows 側の設定 bytes が実行の前後で変わらない（sha256 一致） |
| ST-TC-607-07-4 | 07 | H で `python3 -m agy_delegate run --help` の出力を読む | proof の path・manifest・検証済みフラグを受ける引数が無い |
| ST-TC-607-08-1 | 08 | G を変更する前に、主文脈が変更前後の `permissions` をオーナーに示し、オーナーの確認を得る。変更前の G の sha256 と bytes 長を取る | オーナー確認（逐語）と、変更前の sha256・bytes 長が TR にある。確認の時刻が変更の時刻より前 |
| ST-TC-607-08-2 | 08 | B の sha256・bytes 長・種別・権限を取る | B は通常ファイルで、sha256 と bytes 長が 08-1 と一致する。B を含む作業ツリーが無い（どの Git 管理下にも無い）。WSL 側なら file 0600・親 directory 0700 |
| ST-TC-607-08-3 | 08 | 変更後の G を strict JSON として読み、`permissions` の allow・ask・deny を取り出す。H で `agy_delegate.native_policy.expected_file_only_rules(W)` を求め、比べる | 両者の allow・ask・deny が要素の集合として完全に一致する。具体的には allow が W の `read_file` と `write_file` の2件、ask が空、deny が W の `doc-system-v2/nodes` への `write_file` と `command(regex:.*)` の2件 |
| ST-TC-607-08-4 | 08 | B と変更後の G を JSON として比べ、最上位の key ごとに差分を取る | 差分が `permissions` だけ。例外は `useG1Credits` の false から欠落への正規化だけ（`docs/methods/agy-runtime-cohort-628.md:61`） |
| ST-TC-607-08-5 | 08 | TR の G の変更記録を読む | 変更した主体（オーナーか主文脈か）と時刻がある。主体がオーナー以外なら、P4 の文書整合を扱った CP の項目が参照されている |
| ST-TC-607-08-6 | 08 | H' で `agy_delegate/README.md`・`docs/methods/agy-runtime-cohort-628.md` の現行手順の記述を読む。`git diff 2731c0dd3c3db1eec977ac96d5d19e6aa7ccbd22 H' -- tests/reports/TR-agy-runtime-628-live-five-uc.md tests/reports/OBS-agy-runtime-628-*.json` を実行する | 現行手順の記述に、恒久設定変更を0に保つことや一時保全 session だけを前提とすることが、AC8 の恒久設定と矛盾する形で残っていない。#628 の記録の差分が空 |
| ST-TC-607-09-1 | 09 | H で `python3 -m agy_delegate inspect --workspace W --settings S` を実行する | 終了コード 0。出力 JSON の `classification` が `static_valid`、`reasons` が `[]` |
| ST-TC-607-09-2 | 09 | 07-3 の後で有効期間内に、主文脈が32桁の乱数 N9 を生成して W の `tmp/` 配下（`tmp/agy` を除く。commit しない）のファイル F9 へ書き、F9 の path だけを示して内容をそのまま返すよう求める prompt を作る（N9 を prompt に入れない）。`python3 -m agy_delegate run --workspace W --settings S --executable X --prompt <prompt> --print-timeout <有限値> --caller-state ready` を1回実行し、`tmp/agy/<run_id>/result.json` の応答を読む | 終了コード 0。stdout JSON の `classification` が `success_candidate`、`reasons` が `[]`、`status` が `SUCCESS`、`agy_version` が `CONTRACT_VERSION`、`conversation_id` が空でない。応答から N9 が読み取れ、主文脈の保持値と一致する。`workspace_changes` に依頼外の変更が無い |
| ST-TC-607-10-1 | 10 | 09-2 の後、主文脈が乱数 N10（N9 と異なる）を F9 と同じ場所の別ファイル F10 へ書き、Claude Code の agy-delegate サブエージェントに、タスク（F10 の内容をそのまま返す）・W・X・S・有限の timeout・変更してよい範囲（なし）・停止条件・`--caller-state ready` を渡して dispatch する。N10 は渡さない | サブエージェントの `python3 -m agy_delegate run ...` が gate に deny されない。報告に実行 ID・会話 ID・分類 `success_candidate` がある |
| ST-TC-607-10-2 | 10 | 10-1 の報告の実行 ID で `W/tmp/agy/<実行 ID>/result.json` を読み、run directory の作成時刻を取る | ファイルが実在し、`status` が `SUCCESS`、応答から N10 が読み取れて主文脈の保持値と一致する。作成時刻が dispatch の開始から終了の間にある |
| ST-TC-607-10-3 | 10 | 主文脈の dispatch 中の tool 呼出しの記録を見る | 主文脈自身は dispatch 中に `agy_delegate run` を実行していない |
| ST-TC-607-11-1 | 11 | H' で `.ai/agents/agy-delegate.md`「現在の利用制約（運用状態の正本）」節を読み、`agy_delegate/output_contract.py` の `CONTRACT_VERSION` と比べる | 通常 run が無条件に停止するという記述が無い。agy を起動する条件（校正 proof・G の受理条件・版）と、満たさないとき未起動で停止することが書かれている。版の記述が `CONTRACT_VERSION` と一致する。AC7 の手順文書への参照がある |
| ST-TC-607-11-2 | 11 | H' で `agy_delegate/README.md` を読む | 「5UC は別途実機検証」の趣旨の記述が無く、TR-628 と ST-TR-607 を参照する。未観測として残る記述は、TR-628 と ST-TR-607 で実際に観測していない事項に限られる |
| ST-TC-607-11-3 | 11 | 11-1・11-2 の記述と、09-*・10-* の TR の結果を比べる | 矛盾が無い（例：TR で失敗した経路を成功と書いていない） |
| ST-TC-607-11-4 | 11 | H' で `python3 -m asset_parity check` を実行する | 終了コード 0 |

## 共通の完了条件（AC 別の TC に加える）

- H' の CI（`.github/workflows/` の全 job）が成功している。
- H' で `python3 -m maintainability_lint check` が新しい違反を出さない。baseline を更新した場合はその差分を PR に示す（`.ai/guidance/common.md`「コード構築原則」）。
- 単体と結合のテスト（2a の UT-TC、本 VD の IT-TC）が H' で成功している。
