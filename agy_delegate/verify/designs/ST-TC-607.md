# ST-TC-607 agy-mcp-bridge 撤去後に agy-delegate を実機で動かす — システムテストケース

- 作成：ac-designer（Claude Code (AI)）／TD：[ST-TD-607](ST-TD-607.md)。記号 E・G・B・G1・G_cal・N・W・S・H_x・H'・C・K・TR と P1〜P8 は ST-TD-607 §1 の定義。改訂 r2。
- 判定時点・実機手順の実施順・やり直し条件・判定区分・秘匿は ST-TD-607 §1.3〜§1.5 による。結果は TR（`agy_delegate/verify/reports/ST-TR-607.md`）に、TC ごとに実施時刻（UTC）・実施者・H_x・観測（秘匿後）・判定を記録する。
- 実機 TC の実施順（ST-TD-607 §1.3 の 2）：03-1・03-2・05-1・05-2・06-2 → 08-1 → 08-2 → 07-3 → 08-3・08-4 → K → 09-1・09-2 → C に入る AC11 の文書是正を commit・push → K → 10-1・10-2・10-3 → 11-3。G を変えると global の snapshot hash が変わり、それ以前に発行した proof は一致しなくなるため、校正は G の変更が終わった後に行う。07-3 以降に G を変えたら 07-3 からやり直す。
- AC2 は据え置き（ST-TD-607 §1.8 の決定 (1)）のため TC を置かない。

| TC | TD | 前提・手順 | 期待結果（合格条件） |
|---|---|---|---|
| ST-TC-607-01-1 | 01 | `gh pr view 680 --json state,baseRefName,mergeCommit,mergedAt` と `gh pr view 627 --json state,baseRefName,mergeCommit,mergedAt` を実行する | 両方 `state` が `MERGED`。#627 の `baseRefName` が `main`、`mergeCommit.oid` が `d185ae1c46e7b0a3ebfeb9d862954151b2227b43`、`mergedAt` が 2026-11-29 より前 |
| ST-TC-607-01-2 | 01 | H' の作業ツリーで `git merge-base --is-ancestor d185ae1c46e7b0a3ebfeb9d862954151b2227b43 H'` を実行する | 終了コード 0 |
| ST-TC-607-01-3 | 01 | Issue #607 本文を読み、ST-TC-607-09-* の判定を見る | 本文に「撤去前の実行確認は未実施」の記述があり、ST-TC-607-09-1・09-2 がともに合格 |
| ST-TC-607-03-1 | 03 | 実機手順の最初に、E で `claude mcp list` と `claude mcp get agy` を実行する | `mcp list` の出力に名前 `agy` のサーバが無い。`mcp get agy` が見つからない旨を返す。TR の時刻が 10-* のどの時刻よりも前 |
| ST-TC-607-03-2 | 03 | 03-1 と同じ時点で、E で `/mnt/c/Users/<user>/tools/agy-mcp-bridge` の存在を確認する（`test -e`） | 存在しない（終了コード 1）。TR の時刻が 10-* のどの時刻よりも前 |
| ST-TC-607-04-1 | 04 | H' で、TR の 03-* と 10-* の時刻と、TR に書いた Codex の扱いを読む | 10-* の通常 run が 2026-11-29 の撤去と 03-* の確認の後で、10-* がすべて合格。TR に「Codex の agy-delegate は判定対象外」とある（ST-TD-607-04 の対象 PF の解釈） |
| ST-TC-607-05-1 | 05 | 実機手順の最初に、E で `~/.codex/config.toml` を Python の `tomllib` で読み、`mcp_servers` の key を列挙する。ファイル中の文字列 `agy-mcp-bridge` を検索する | TOML として読める。`mcp_servers` に `agy` が無い。`agy-mcp-bridge` が0件。TR の時刻が 10-* のどの時刻よりも前 |
| ST-TC-607-05-2 | 05 | 05-1 と同じ時点で、保全先（Issue 記録の `/home/<user>/.local/share/agy-mcp-bridge-backup/`）の `config.toml.before-agy-removal` を確認する | 通常ファイルとして実在する |
| ST-TC-607-06-1 | 06 | H' の時点で Issue #607 本文の撤去の実施記録を読む | 日時（2026-11-29）・実施者・保全物の場所の3項目がある |
| ST-TC-607-06-2 | 06 | 実機手順の最初に、06-1 の場所で3つの保全物の bytes 長を取る（symlink を辿らない） | `agy-mcp-bridge-local.patch` が 13,367 B、`run-wsl.sh` が 513 B、`config.toml.before-agy-removal` が 9,664 B。いずれも通常ファイル |
| ST-TC-607-07-1 | 07 | H' から `tmp/` の無い新しい作業ツリーを作り、校正入口を引数なし（または usage 表示の引数）で起動する。入口の module が import するものを列挙する | import error で終わらず、usage または固定の拒否理由を出す。import 先に `tmp/` 配下が無い。入口のファイルが `git ls-files` に出る |
| ST-TC-607-07-2 | 07 | H' で P3 の手順文書を読む | 次の要素がすべてある：(a) 前提（E の条件、agy の版、ST-TD-607-08 の G の状態、account 申告記録）、(b) 実行するコマンドの全文（引数は入口の argparse と一致）、(c) 期待する出力（`state`・`proof_sha256`・`durability_confirmed`）、(d) 失敗時の扱い（`not_started`・`pending` の marker と、その後の明示再校正）、(e) proof の有効期限（24時間）と再校正が要る変化（版・source・OS/user/home・exe・W・設定）、(f) 原 bytes を永続化しないこと |
| ST-TC-607-07-3 | 07 | 08-2 の合格後、E で G の sha256 を取り（G1）、project/shared の設定ファイルの存在と sha256 を取る。07-2 の文書のコマンドを書かれたとおりに実行する。実行後に G の sha256 を取り（G_cal）、project/shared をもう一度取る。G1 と G_cal が異なれば、両者を strict JSON として最上位の key ごとに比べる | 発行結果の `state` が `committed`、`proof_sha256` が64桁の小文字16進。`durability_confirmed` が false の場合はその警告が TR にある。G1 と G_cal が一致する、または差分が N だけ（ST-TD-607 §1.1）。project/shared の存在と sha256 が実行の前後で変わらない。G_cal の sha256 と bytes 長が TR にある |
| ST-TC-607-07-4 | 07 | H' で `python3 -m agy_delegate run --help` の出力を読む | proof の path・manifest・検証済みフラグを受ける引数が無い |
| ST-TC-607-08-1 | 08 | 主文脈が、変更前の G の sha256 と bytes 長を取り、B を P6 の場所に作る。次に変更前後の `permissions` をオーナーに示し、変更の直前にオーナーの再確認を得てから G を書き換える | B の作成、オーナーの再確認（逐語）、G の変更の各時刻がこの順で TR にある。変更前の sha256・bytes 長が TR にある。変更した主体が主文脈と記録されている |
| ST-TC-607-08-2 | 08 | B の sha256・bytes 長・種別・権限を取る | B は通常ファイルで、sha256 と bytes 長が 08-1 の変更前の値と一致する。B を含む作業ツリーが無い（どの Git 管理下にも無い）。WSL 側なら file 0600・親 directory 0700 |
| ST-TC-607-08-3 | 08 | 07-3 の後、G_cal を strict JSON として読み、`permissions` の allow・ask・deny を取り出す。H_x で `agy_delegate.native_policy.expected_file_only_rules(W)` を求め、比べる | 両者の allow・ask・deny が要素の集合として完全に一致する。具体的には allow が W の `read_file` と `write_file` の2件、ask が空、deny が W の `doc-system-v2/nodes` への `write_file` と `command(regex:.*)` の2件 |
| ST-TC-607-08-4 | 08 | B と G_cal を strict JSON として比べ、最上位の key ごとに差分を取る | 差分が `permissions` と N だけ。基準は 07-3 と同じ G_cal |
| ST-TC-607-08-5 | 08 | H' で TR の G の変更記録を読む | 変更した主体が AI（主文脈）で、時刻がある。オーナーの再確認の記録が変更の時刻より前にある |
| ST-TC-607-08-6 | 08 | H' で次を読む：ADR `agy_delegate/adr/607-*.toml`、`docs/methods/agy-runtime-cohort-628.md`・`agy_delegate/README.md` の現行手順の記述、経緯を移した先。`git diff 2731c0dd3c3db1eec977ac96d5d19e6aa7ccbd22 H' -- tests/reports/TR-agy-runtime-628-live-five-uc.md tests/reports/OBS-agy-runtime-628-*.json` を実行する | ADR が実在し、DD-AGY-628 の「恒久設定変更 0・新しい永続 backup 0」が AC8 の運用について置き換わることと、根拠（Issue #607 AC8、ST-TR-607 の 08-1 の記録）を書く。オーナー逐語は ADR に複製せず feedback ledger の ID で参照する。現行手順の記述に、恒久設定変更を0に保つことや一時保全 session だけを前提とすることが AC8 の恒久設定と矛盾する形で残っておらず、ADR を参照する。置き換えた判断の経緯が rationale か ADR に残っている（消していない）。#628 の記録の差分が空 |
| ST-TC-607-09-1 | 09 | H_x で `python3 -m agy_delegate inspect --workspace W --settings S` を実行する | 終了コード 0。出力 JSON の `classification` が `static_valid`、`reasons` が `[]` |
| ST-TC-607-09-2 | 09 | 07-3 の後で有効期間内に、主文脈が K を確認して結果を TR に記録する。K が成り立たなければここで止め、未判定とする。成り立てば、主文脈が G の sha256 を取り、32桁の乱数 N9 を生成して W の `tmp/` 配下（`tmp/agy` を除く。commit しない）のファイル F9 へ書き、F9 の path だけを示して内容をそのまま返すよう求める prompt を作る（N9 を prompt に入れない）。`python3 -m agy_delegate run --workspace W --settings S --executable X --prompt <prompt> --print-timeout <有限値> --caller-state ready` を1回実行し、`tmp/agy/<run_id>/result.json` の応答を読む | K の結果が TR にあり、STOP 理由が無い。実行直前の G の sha256 が G_cal と一致する。終了コード 0。stdout JSON の `classification` が `success_candidate`、`reasons` が `[]`、`status` が `SUCCESS`、`agy_version` が `CONTRACT_VERSION`、`conversation_id` が空でない。応答から N9 が読み取れ、主文脈の保持値と一致する。`workspace_changes` に依頼外の変更が無い |
| ST-TC-607-10-1 | 10 | 09-2 の後、C に入る AC11 の文書是正を commit・push した head（H_10）で行う。主文脈が K を確認して結果を TR に記録する（成り立たなければ止めて未判定）。G の sha256 を取り、W の `tmp/agy/` 配下の run directory の一覧を取る。乱数 N10（N9 と異なる）を F9 と同じ場所の別ファイル F10 へ書き、Claude Code の agy-delegate サブエージェントに、タスク（F10 の内容をそのまま返す）・W・X・S・有限の timeout・変更してよい範囲（なし）・停止条件・`--caller-state ready` を渡して dispatch する。N10 は渡さない。dispatch の開始と終了の時刻を記録する | K の結果が TR にあり、STOP 理由が無い。実行直前の G の sha256 が G_cal と一致する。H_10 と H' の間で C の差分が無い。サブエージェントの `python3 -m agy_delegate run ...` が gate に deny されない。報告に実行 ID・会話 ID・分類 `success_candidate` がある |
| ST-TC-607-10-2 | 10 | 10-1 の報告の実行 ID で `W/tmp/agy/<実行 ID>/result.json` を読み、run directory の作成時刻を取る | ファイルが実在し、`status` が `SUCCESS`、応答から N10 が読み取れて主文脈の保持値と一致する。作成時刻が dispatch の開始から終了の間にある |
| ST-TC-607-10-3 | 10 | dispatch の直後に W の `tmp/agy/` 配下の run directory の一覧をもう一度取り、10-1 の一覧と比べる。主文脈のセッション記録と当該サブエージェントの transcript（JSONL）から、dispatch の時間窓の Bash の tool 呼出しを抽出し、ST-TD-607-10 の合格条件 4 の項目を持つログを `agy_delegate/verify/logs/` に置く。判定者は H' でそのログと TR を読む | 増えた run directory がちょうど1件で、その実行 ID が 10-1 の報告と一致する。ログで、主文脈の呼出しのうち command が `python3 -m agy_delegate run` で始まるものが0件、サブエージェントの呼出しでは1件で、その tool 結果の実行 ID が増えた1件と一致する。ログに prompt 本文・応答本文・利用者名を含む path が無い。抽出を主文脈が行ったという限界が TR にある |
| ST-TC-607-11-1 | 11 | H' で `.ai/agents/agy-delegate.md` の「実行前と権限境界」「現在の利用制約（運用状態の正本）」「返却」の各節を読み、`agy_delegate/output_contract.py` の `CONTRACT_VERSION` と比べる | 通常 run が無条件に停止するという記述が無い。agy を起動する条件（校正 proof・G の受理条件・版）と、満たさないとき未起動で停止することが書かれている。版の記述が `CONTRACT_VERSION` と一致する。AC7 の手順文書への参照がある。「返却」節に、#607 の撤去前の引渡しを現在の義務として書く記述が無い。G の適用主体の記述が P4 の決定と矛盾せず、担当が自分で許可を拡大しない旨は残っている |
| ST-TC-607-11-2 | 11 | H' で `agy_delegate/README.md` を読む | 「5UC は別途実機検証」の趣旨の記述が無く、TR-628 と ST-TR-607 を参照する。未観測として残る記述は、TR-628 と ST-TR-607 で実際に観測していない事項に限られる。「現在の停止境界」節の G の適用主体の記述が P4 の決定と矛盾しない |
| ST-TC-607-11-3 | 11 | 10-* の後で、11-1・11-2 の記述と 09-*・10-* の TR の結果を比べる。この比較のために C を変えたら、10-* をやり直してからもう一度比べる | 矛盾が無い（例：TR で失敗した経路を成功と書いていない）。最後の比較の後に C が変わっていない |
| ST-TC-607-11-4 | 11 | H' で `python3 -m asset_parity check` を実行する | 終了コード 0 |

## 共通の完了条件（AC 別の TC に加える）

- H' の CI（`.github/workflows/` の全 job）が成功している。
- H' で `python3 -m maintainability_lint check` が新しい違反を出さない。baseline を更新した場合はその差分を PR に示す（`.ai/guidance/common.md`「コード構築原則」）。
- 単体と結合のテスト（2a の UT-TC、本 VD の IT-TC）が H' で成功している。
- ST-TD-607 §1.3 の 3 のやり直し条件に当たる実機 TC が残っていない（TR の各 H_x と H' の差分で確認する）。
