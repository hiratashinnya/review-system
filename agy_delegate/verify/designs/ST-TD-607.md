# ST-TD-607 agy-mcp-bridge 撤去後に agy-delegate を実機で動かす — システムテスト設計

- 作成：ac-designer（Claude Code (AI)）／工程 1a（verification_design）／VD ルート：`verification_design/VD-607.toml`（ID `VD-607`）
- 入力：Issue #607 本文の snapshot（`tmp/issue-607-snapshot.json`、input_digest `6ea20d735db1ca63665dbe8db8e00d8ce4ad798763407d27428770df2cde76a7`）、source snapshot `2731c0dd3c3db1eec977ac96d5d19e6aa7ccbd22`。調査工程は起動していない（主文脈の記録：原因と影響は 2026-11-29 のオーナー同席セッションで一次資料から特定済み）。
- TC は [ST-TC-607](ST-TC-607.md)、境界の結合テストは [IT-TD-607](IT-TD-607.md) / [IT-TC-607](IT-TC-607.md)。単体（UT-TD/UT-TC）は工程 2a で test-writer が著作する。
- 本書は AC の文言を変えない。各 ST-TD の見出しは Issue #607 の AC 節の checkbox を文書順に 1 から採番した番号である（元の AC 6 件＝AC1〜AC6、追加 AC 5 件＝AC7〜AC11）。

## 1. 共通の前提

### 1.1 用語と記号

| 記号 | 意味 |
|---|---|
| E | 実機環境。オーナーのマシン上の Ubuntu WSL → 既存 Windows user/home、agy 実行ファイル X（版は `agy_delegate/output_contract.py` の `CONTRACT_VERSION`。snapshot 時点で 1.4.8）、個人 account（2026-10-29 のオーナー申告。`docs/methods/agy-runtime-cohort-628.md:57`） |
| G | 実機の global 設定ファイル（Windows 側 `%USERPROFILE%\.gemini\antigravity-cli\settings.json`。WSL からは `/mnt/c/Users/<user>/.gemini/antigravity-cli/settings.json`） |
| W | agy を起動する workspace（AC8〜AC10 で同じ1つの directory を使う。どこにするかは P2） |
| S | `--settings` に渡す論理 template（`Request.settings`。`inspect` と `run` の検査対象。G とは別のファイル） |
| B | G の変更前の bytes を保全したバックアップ |
| H | 実機確認（AC7 の実機手順・AC8〜AC10）を行った時点の PR head の commit |
| H' | merge 判定の時点の PR head |
| TR | 本 Issue の試験成績書 `agy_delegate/verify/reports/ST-TR-607.md`。ログは `agy_delegate/verify/logs/` |

### 1.2 実行者

- オーナー：G の変更の承認（AC8）、撤去前確認の申告（AC2 で記録が無い場合）、account 申告。
- 主文脈（Claude Code）：E での確認コマンドの実行、AC10 の agy-delegate への dispatch、期待値（アンカー）の保持と照合、TR と Issue への記録。
- agy-delegate（Claude サブエージェント）：AC10 の通常 run だけ。
- pr-reviewer：TR・Issue 記録・差分を読み、各 ST-TC の合否を判定する。
- 本 role（ac-designer）・change-planner・test-writer・issue-implementer は E での実機操作を行わない。

### 1.3 判定時点と、実機確認をやり直す条件

1. 記録の確認（AC1〜AC3・AC5・AC6・AC11）は、merge 判定の時点で H' と GitHub 上の Issue #607 を見て判定する。
2. 実機確認（AC7 の実機手順・AC8〜AC10、および AC4）は H で行い、TR に H の OID、H での `agy_delegate.cohort_generator.current_generator_sha256()` の値、agy の版、各手順の UTC 時刻を記録する。
3. 校正 proof は `agy_delegate/` 直下の全 `.py`/`.ps1` の hash（generator source）に束縛される（`agy_delegate/cohort_generator.py`）。H..H' の差分がこの集合のファイルを1つでも変えていたら、ST-TC-607-07-3・ST-TC-607-09-*・ST-TC-607-10-* を H' でやり直す。`.md` だけの変更ではやり直さない（generator source に入らないため）。
4. 実機確認は PR merge 前に行う（主文脈の記録：オーナーは 2026-11-29 に案C＝1 PR で実装と実機確認を行うことを承認し、「実機確認は別 Issue」の例外を明示承認した。Issue #607 本文 Scope 7）。

### 1.4 判定区分

- 合格：TC の期待結果をすべて満たす。
- 不合格：期待結果の1つ以上に反する観測がある。
- 未判定：E の前提（agy の版・ログイン・quota・Windows 側の起動）が崩れて手順を完了できない。未判定を合格として扱わない。quota による `ERROR` は成功ではなく、再試行は `.ai/agents/agy-delegate.md`「結果判定」の条件（D0 非該当・副作用・認可・有限回数）を満たした場合に限る。未判定のまま merge 判定へ進めず、主文脈がオーナーへ報告する。

### 1.5 記録の秘匿

TR とログには、G・B・S の原 bytes、認証情報、agy の応答本文、利用者名を含む絶対 path を載せない。載せるのは sha256、bytes 長、利用者名を `<user>` に置き換えた path、比較結果、分類値（`classification`・`status`・`reasons`）、実行 ID と会話 ID である。B は Git 管理下に置かない。

### 1.6 1b で決める点（VD は形を固定しない）

| 記号 | 決める内容 | 本 VD が要求する性質 |
|---|---|---|
| P1 | 校正入口の形（`python3 -m agy_delegate` の新しい verb か、別 module か）と配置 | Git 管理された repo 内のコードで、`tmp/` 配下の何も import・実行しない。通常 `run` の入口から proof を注入できない |
| P2 | W をどの directory にするか | AC8〜AC10 で同じ W。`doc-system-v2/nodes` を持つ repo の作業ツリーなら G の deny がそれを覆う |
| P3 | 校正手順の文書の置き場（`agy_delegate/README.md` か `docs/methods/` か） | ST-TC-607-07-2 の要素をすべて持つ |
| P4 | G を変更する主体（オーナーの手作業か、オーナー承認のもとで主文脈か） | 主体と変更前のオーナー確認が記録される。主体がオーナー以外なら、`.ai/agents/agy-delegate.md:11`「設定はオーナーが手で適用」と `agy_delegate/README.md:16`「適用はオーナーが手で行う」との整合を CP で扱う |
| P5 | #628 の一時保全 session（finally で元へ戻す運用）を残すか | 現行手順の文書が AC8 の恒久設定と矛盾しない（ST-TC-607-08-6） |
| P6 | B の置き場 | Git 管理外。WSL 側に置くなら file 0600・親 directory 0700 |
| P7 | 校正が束縛する account 申告記録（`owner_record_sha256`）の与え方 | 申告記録を推測・自作しない。未回答なら発行しない（`docs/methods/agy-runtime-cohort-628.md:35`） |

### 1.7 #628 の「恒久設定変更 0」との食い違いの扱い

- 事実：#628 の現行文書は、既定運用を一時保全 session とし、恒久設定変更と元 raw の新しい永続 backup を 0 に保つとしている（`agy_delegate/README.md:36`、`docs/methods/agy-runtime-cohort-628.md:59`）。AC8 は実機の G を受理条件へ恒久的に変え、変更前のバックアップを保全することを求める。
- 扱い：主文脈の dispatch によれば、オーナーは「提示した食い違いは全て直す」と指示している。本 VD はこれを AC8 の検証に含め、現行手順を記述する文書（区分2）が AC8 の運用と矛盾しないことを ST-TC-607-08-6 で確認する。#628 の実測記録（`tests/reports/TR-agy-runtime-628-live-five-uc.md`、`tests/reports/OBS-agy-runtime-628-*.json`、Issue コメント）は経緯の記録（区分1）であり書き換えない。
- オーナー指示の一次記録（feedback ledger の ID 等）は本 VD の入力に無い。必要なら主文脈が記録する。

## 2. ST-TD（AC ごと）

### ST-TD-607-01（AC1）
- AC：#606（S1）は merge 済み。撤去前の `agy-delegate`（ラッパー経由）の実行確認は未実施であり、追加AC 9で実機確認する
- 確認対象：#606 の実装 PR（#680→#627）が main へ merge されていること。撤去前の実行確認が未実施だったことが Issue に記録され、その代わりの確認が AC9 で行われたこと。
- 合格条件：PR #680 と #627 が MERGED、#627 の base が main、merge commit `d185ae1c46e7b0a3ebfeb9d862954151b2227b43` が H' の祖先。Issue #607 本文に「撤去前の実行確認は未実施」の記述がある。ST-TD-607-09 が合格。
- 注記：Issue #606 自体は open（18/21 AC、Issue #607 の2件目のコメント）。本 AC が言う「merge 済み」は実装 PR の merge と読み、Issue #606 の close を合格条件にしない。

### ST-TD-607-02（AC2）
- AC：実行前に、削除対象（MCP 登録・ディレクトリ）をオーナーが確認している
- 確認対象：撤去（2026-11-29）の前に、オーナーが2つの削除対象を確認したことの記録。
- 合格条件：Issue #607 に、削除対象2件（Claude の user 設定の MCP 登録 `agy`、`C:\Users\<user>\tools\agy-mcp-bridge`）をオーナーが確認したことを示す記録がある。記録はオーナー自身の発言の逐語、またはオーナーによる事後の申告で、確認の時刻が撤去の時刻より前であることを含む。
- 注記：snapshot の Issue 本文には撤去の実施記録はあるが、オーナー確認の記録は見当たらない。AI がこの記録を推測で作ってはならない。記録が無ければ、主文脈がオーナーに申告を求める。

### ST-TD-607-03（AC3）
- AC：`claude mcp list` に `agy` ブリッジが無い／ディレクトリが存在しない
- 合格条件：E で `claude mcp list` の出力に名前 `agy` のサーバが無く、`claude mcp get agy` が見つからない旨で終わる。`/mnt/c/Users/<user>/tools/agy-mcp-bridge` が存在しない。確認の時刻と出力（秘匿後）が TR にある。

### ST-TD-607-04（AC4）
- AC：撤去後も `agy-delegate` が動作する
- 合格条件：ST-TD-607-10 が合格し、その通常 run の時刻が撤去の実施（2026-11-29）より後で、ST-TD-607-03 の確認より後である。動作の経路がラッパー（`python3 -m agy_delegate run`）であり、MCP の `agy` サーバを使っていない。

### ST-TD-607-05（AC5）
- AC：`~/.codex/config.toml` の言及が整理されている（または不要と確認済み）
- 合格条件：`~/.codex/config.toml` を TOML として読め、`mcp_servers` に key `agy` が無く、ファイル中に文字列 `agy-mcp-bridge` が無い。保全物 `config.toml.before-agy-removal` が保全先に実在する。

### ST-TD-607-06（AC6）
- AC：実施内容（日時・実施者・保全した diff の場所）が本 Issue に記録されている
- 合格条件：Issue #607 に、撤去の日時、実施者、保全物の場所の3項目がある。記録された保全物（`agy-mcp-bridge-local.patch` 13,367 B、`run-wsl.sh` 513 B、`config.toml.before-agy-removal` 9,664 B）が記録の場所に実在し、bytes 長が記録と一致する。

### ST-TD-607-07（AC7）
- AC：校正（通常 run に必要な証明書の発行）を行う入口が、リポジトリで管理されるコードとして整備され、手順が文書化されている
- 確認対象：#628 で Git 管理外の `tmp/`（`tmp/agy_live_probe.py`・`tmp/agy_parallel_probe.py` と関連ファイル。`tests/reports/OBS-agy-runtime-628-live-provenance.json` の `entry`）が担っていた校正を、repo のコードと文書で再現できること。
- 合格条件：
  1. 校正入口が H で Git 管理され、`tmp/` を含まない新しい作業ツリーからでも起動できる（import error にならない）。`tmp/` 配下を import・実行しない。
  2. 手順の文書が ST-TC-607-07-2 の要素をすべて持ち、文書のコマンドが入口の実際の引数と一致する。
  3. E で文書の手順どおりに実行すると、発行結果が `state = committed` で、`proof_sha256` が64桁の小文字16進になる。`durability_confirmed` が false なら警告が TR に記録されている。
  4. 通常 `run` の入口に、proof の path・manifest・検証済みフラグを渡す経路が無い（`agy_delegate/README.md:30`・`docs/methods/agy-runtime-cohort-628.md:13` の既存契約を保つ）。
- 1b依存：P1・P3・P5・P7

### ST-TD-607-08（AC8）
- AC：実機の global 設定が受理条件（作業ディレクトリの `read_file`/`write_file` の allow 2件、`doc-system-v2/nodes` への `write_file` と全 command の deny、ask 空）を満たし、変更前のバックアップが保全されている
- 合格条件：
  1. 変更の前に、オーナーが変更内容（G の permissions の変更前と変更後）を確認したことが記録されている。変更前の G の sha256 と bytes 長が記録されている。
  2. B が P6 の場所に実在し、sha256 と bytes 長が 1 の記録と一致する。B は Git 管理外にある。
  3. 変更後の G の `permissions` が、`agy_delegate.native_policy.expected_file_only_rules(W)` の返す allow・ask・deny と完全に一致する。すなわち allow は W の `read_file` と `write_file` の2件、ask は空、deny は W の `doc-system-v2/nodes` への `write_file` と `command(regex:.*)` の2件で、これ以外の rule が無い。
  4. 変更前後の G の差分が `permissions` に限られる。例外は `docs/methods/agy-runtime-cohort-628.md:61` が同値と認める CLI の正規化（`useG1Credits` の false から欠落へ）だけで、それ以外の差分は不合格とする。
  5. 変更した主体（P4）が記録されている。
  6. 現行手順を記述する文書が、AC8 の恒久設定と矛盾しない（§1.7）。
- 1b依存：P2・P4・P5・P6

### ST-TD-607-09（AC9）
- AC：`agy_delegate` の inspect が合格し、通常 run が実機で1回成功する（出力が依頼対象を正しく反映していることを確認）
- 合格条件：
  1. `python3 -m agy_delegate inspect --workspace W --settings S` が終了コード 0 で、出力 JSON の `classification` が `static_valid`、`reasons` が空。
  2. ST-TC-607-07-3 で発行した proof の有効期間内（24時間）に、同じ W・S・X で `python3 -m agy_delegate run ... --caller-state ready` を1回実行し、終了コード 0、`classification` が `success_candidate`、`reasons` が空、`status` が `SUCCESS`、`agy_version` が `CONTRACT_VERSION`、会話 ID が空でない。
  3. 応答が依頼対象を正しく反映している：prompt に含めない期待値（主文脈が実行の直前に生成した乱数）を応答から読み取れ、主文脈の保持する期待値と一致する。
  4. `workspace_changes` に、依頼していない変更が無い。
- 1b依存：P2

### ST-TD-607-10（AC10）
- AC：Claude の `agy-delegate` 経由でも通常 run が成功する（Claude 実機で確認）
- 合格条件：
  1. 主文脈が Claude Code の agy-delegate サブエージェントへ通常 run を dispatch し、サブエージェントの Bash が `python3 -m agy_delegate run ...` の単一コマンドとして `.claude/hooks/agent-command-gate.sh` を通過する（deny されない）。
  2. サブエージェントの報告に実行 ID・会話 ID・結果分類があり、分類が `success_candidate`。W の `tmp/agy/<実行 ID>/result.json` が実在し、その `status` が `SUCCESS`。
  3. 応答が依頼対象を正しく反映している（ST-TD-607-09 の 3 と同じ方法。期待値は AC9 と別の値）。
  4. その実行がサブエージェント経由であること：当該実行 ID の run directory がサブエージェントの dispatch の開始から終了までの間に作られ、主文脈自身はその間に `agy_delegate run` を実行していない。
- 注記：Codex 側の agy-delegate は本 AC の対象外（AC 文言が「Claude 実機」）。

### ST-TD-607-11（AC11）
- AC：文書と実装の食い違い（`.ai/agents/agy-delegate.md:41`「通常 run は常に停止」、`agy_delegate/README.md:64`「5UC は別途実機検証」）が解消されている
- 確認対象（snapshot の行）：
  - `.ai/agents/agy-delegate.md:41`：agy 1.3.3 の実測を根拠に「通常 run は子プロセス未起動で停止する」と書く。実装（`agy_delegate/runner.py` 以下）は、有効な校正 proof・file-only の G・1.4.8 の条件が揃えば agy を起動する。
  - `agy_delegate/README.md:64`：「現版5UC完了は別途実機検証する」と書く。#628 で5UCは実機確認済み（`tests/reports/TR-agy-runtime-628-live-five-uc.md`）。
- 合格条件：
  1. `.ai/agents/agy-delegate.md`「現在の利用制約（運用状態の正本）」節に、通常 run が無条件に停止するという記述が無い。agy を起動する条件（校正 proof・G の受理条件・版）と、満たさないときに未起動で停止することが書かれ、版の記述が `CONTRACT_VERSION` と一致し、校正手順の文書（AC7）へ参照がある。
  2. `agy_delegate/README.md` に「5UC は別途実機検証」の趣旨の記述が無く、実機確認の記録（TR-628 と本 Issue の TR）を参照する。未観測として残す事項（例：engine の書込拒否の直接観測）は、実際に未観測のものだけが残る。
  3. 上の2文書の記述が、AC9・AC10 の実測結果と矛盾しない。
  4. 横展開先を含めて資産の整合が崩れない（`python3 -m asset_parity check` が終了コード 0）。
