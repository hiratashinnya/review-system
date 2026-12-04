# ST-TD-607 agy-mcp-bridge 撤去後に agy-delegate を実機で動かす — システムテスト設計

- 作成：ac-designer（Claude Code (AI)）／工程 1a（verification_design）／VD ルート：`verification_design/VD-607.toml`（ID `VD-607`）
- 入力：Issue #607 本文の snapshot（`tmp/issue-607-snapshot.json`、input_digest `6ea20d735db1ca63665dbe8db8e00d8ce4ad798763407d27428770df2cde76a7`）、source snapshot `2731c0dd3c3db1eec977ac96d5d19e6aa7ccbd22`。調査工程は起動していない（主文脈の記録：原因と影響は 2026-11-29 のオーナー同席セッションで一次資料から特定済み）。
- 改訂：r2（plan-reviewer の差し戻し F-607-01〜F-607-10 と、主文脈が取り次いだ 2026-11-30 のオーナー決定 (1)〜(4) を反映）。r3（2回目の差し戻しのうちオーナーが当該 PR で直すと決めた F-607-01・02・12・13・14 を反映。F-607-03〜11 の是正は保つ）。r4（未決 U1 をオーナー決定 A＝試験の後も G を B へ戻さない恒久変更で解決し、§1.3 の 3 (c)・§1.7・§1.8・ST-TD-607-08・ST-TD-607-11 を整合させた。F-607-01〜14 の是正は保つ）。r5（3回目の差し戻しの F-607-15・16 を反映：C_gate を Bash の許否を決める PreToolUse hook の全体へ広げ（§1.1・§1.3.1・ST-TD-607-10）、§1.3 の 3 (c) を G の変化の原因で一意に分けてやり直しの上限を置いた。F-607-17 は VD ルートの scope の是正。F-607-01〜14 の是正とオーナー決定は保つ）。r6（4回目の差し戻しの F-607-18 を反映：C_gate を、event と matcher を問わず `.claude/settings.json` の `hooks` に載る repo 内の全 hook script とその起動・source する shell script、Python の閉包 C_py へ定義し直し（§1.1・§1.3.1）、Git 管理外の状態（karte の台帳 K、worktree 台帳 R）は C に入れず直前の確認と dispatch の結果の直接観測で扱う（ST-TD-607-10）。F-607-01〜17 の是正とオーナー決定は保つ）。r7（5回目の差し戻しの F-607-19・20・21 を反映。オーナー決定「当該 PR で直す。C は除外リスト型へ反転（A）」による。F-607-20＝C を、AC10 の結果に影響しない path の一覧 I を明示してそれ以外の全 path とする除外リスト型へ反転し、r3〜r6 の C_doc・C_gate・C_py と閉包の規則を削った（§1.1・§1.3.1）。F-607-19＝10-* を実行する主文脈を H_10 の作業ツリーで開始する新しいセッションとし、作業ツリーが開始から dispatch の終了まで H_10 と一致し未 commit の変更が無いことの観測を ST-TD-607-10 の合格条件 5 に置いた。F-607-21＝台帳以外の理由で dispatch が deny されたときは不合格とし、原因を TR に記録してオーナーへ報告して止める扱いに一意に決めた（§1.4・ST-TD-607-10 の前提 4）。F-607-01〜18 の是正とオーナー決定は保つ）。オーナー決定の内容と feedback ledger の ID は §1.8。
- TC は [ST-TC-607](ST-TC-607.md)、境界の結合テストは [IT-TD-607](IT-TD-607.md) / [IT-TC-607](IT-TC-607.md)。単体（UT-TD/UT-TC）は工程 2a で test-writer が著作する。
- 本書は AC の文言を変えない。AC 番号は Issue #607 の AC 節の checkbox を文書順に 1 から採番した番号である（元の AC 6 件＝AC1〜AC6、追加 AC 5 件＝AC7〜AC11）。ST-TD-607-NN は AC NN に対応する。AC2 は据え置きのため ST-TD を置かない（§2「AC2」）。

## 1. 共通の前提

### 1.1 用語と記号

| 記号 | 意味 |
|---|---|
| E | 実機環境。オーナーのマシン上の Ubuntu WSL → 既存 Windows user/home、agy 実行ファイル X（版は `agy_delegate/output_contract.py` の `CONTRACT_VERSION`。snapshot 時点で 1.4.8）、個人 account（2026-10-29 のオーナー申告。`docs/methods/agy-runtime-cohort-628.md:57`） |
| G | 実機の global 設定ファイル（Windows 側 `%USERPROFILE%` 配下の `.gemini/antigravity-cli/settings.json`。WSL からは `/mnt/c/Users/<user>/.gemini/antigravity-cli/settings.json`） |
| B | G の変更前の bytes を保全したバックアップ |
| G1 | 主文脈が G を書き換えた直後の G の bytes |
| G_cal | ST-TC-607-07-3（校正）が終わった時点の G の bytes。校正 proof が束縛する snapshot であり、AC8 の判定（08-3・08-4・08-7）と 09-2・10-1 の照合の基準。試験の後も G は G_cal のまま残し、B へ戻さない（§1.8 の決定 (3)） |
| N | 許容する正規化：`docs/methods/agy-runtime-cohort-628.md:61` が同値と認める CLI の正規化（最上位 key `useG1Credits` の厳密 boolean `false` から key の欠落へ）だけ。他の key・値の変化は含めない |
| W | agy を起動する workspace（AC7〜AC10 で同じ1つの directory を使う。どこにするかは P2） |
| S | `--settings` に渡す論理 template（`Request.settings`。`inspect` と `run` の検査対象。G とは別のファイル） |
| H_x | 実機の TC x を実行した時点の PR head の commit（TC ごとに TR に記録する） |
| H' | merge 判定の時点の PR head |
| I | 不活性 path の一覧（r7。F-607-20）。repo 相対 path が `agy_delegate/verify/`・`agy_delegate/adr/`・`docs/methods/`・`.ai/rationale/`・`tests/` のどれかで始まるものを I に入るとする。各接頭辞を不活性とする根拠は §1.3.1 |
| C | repo の Git 管理下の path のうち I に入らないもの全部（r7 で、AC10 の結果に効くファイルを数え上げる包含型から除外リスト型へ反転した。F-607-20）。H_10 と H' の間で C の path が1つでも追加・変更・削除されれば 10-* をやり直す（§1.3.1） |
| O_s・O_b・O_a | 10-* を実行する主文脈のセッションの作業ツリーの観測（r7。F-607-19）。`git rev-parse HEAD` の OID と、`git status --porcelain=v1 --untracked-files=all` の出力が空かを取る。O_s はセッションの最初の操作、O_b は dispatch の直前、O_a は dispatch の終了の直後に取る（ST-TD-607-10 の前提 1） |
| K | #513 の停止状態の確認：`python3 -m karte status --issue 607 --json` の結果に、`karte_stop_once/decision.py` の `evaluate` が STOP 理由とする条件（`undecided_disposition` が非空、`verdict` が `no-harm-only`、`stalled_findings` が非空、`saturated_groups` が非空、`escalate` が真）のどれも成り立たないこと |
| R | worktree 台帳の残留なしの確認（r6。F-607-18）：`.claude/hooks/issue-start-gate.sh` が起動する `issue_start.hook` は、全ての Task/Agent の dispatch の前に `issue_start/gate_residue.py` の `assert_no_worktree_residue` で Git 管理外の worktree 台帳を読み、`stale`・`stopped`・`collected` のエントリがある、どのエントリにも紐づかない `agent-*` の worktree がある、または台帳が読めないときに dispatch を deny する。R はこれらのどれも成り立たないこと。台帳は Git 管理外で H_10 と H' の差分に現れないので、§1.3.1 の判定ではなく直前の確認で扱う（§1.3.1「差分に現れない状態」） |
| TR | 本 Issue の試験成績書 `agy_delegate/verify/reports/ST-TR-607.md`。ログは `agy_delegate/verify/logs/` |

### 1.2 実行者

- オーナー：G の変更の直前の再確認（AC8。§1.8 の決定 (3)）、account 申告（P7）。
- 主文脈（Claude Code）：E での確認コマンドの実行、B の作成と G の変更（§1.8 の決定 (3)。G を B へ戻す操作は行わない）、K と R の確認、H_10 の作業ツリーでの新しいセッションの開始と O_s・O_b・O_a の観測（ST-TD-607-10 の前提 1）、AC10 の agy-delegate への dispatch、§1.9 で主文脈に割り当てた repo 上のコマンドの実行、期待値（アンカー）の保持と照合、TR と Issue への記録。
- agy-delegate（Claude サブエージェント）：AC10 の通常 run だけ。
- CI（GitHub Actions の PR の check）：§1.9 で CI に割り当てたコマンドの実行。記録は H' を head とする run のログ。
- pr-reviewer：TR・ログ・Issue 記録・差分・CI の結果を読み、各 ST-TC の合否を判定する。コマンドを実行して結果を記録する役割は持たない（§1.9）。
- 本 role（ac-designer）・change-planner・test-writer・issue-implementer は E での実機操作を行わない。

### 1.3 判定時点、実機手順の実施順、実機確認をやり直す条件

1. H' で判定する TC：記録と repo の内容を見るもの（ST-TC-607-01-*、06-1、07-1、07-2、07-4、08-5、08-6、11-1、11-2、11-4、11-5、11-6、および 04-1 の時刻比較）。GitHub 上の Issue #607 と H' の作業ツリーを見る。コマンドの実行を要するものの実行主体と記録先は §1.9。
2. E で実施する TC（実機 TC）は次の順に行い、TR に各 TC の H_x の OID、`agy_delegate.cohort_generator.current_generator_sha256()` の値、agy の版、UTC 時刻を記録する。
   1. 03-1・03-2（ブリッジの不在）、05-1・05-2（`~/.codex/config.toml`）、06-2（保全物の bytes 長）
   2. 08-1（B の作成、オーナーの再確認、G の変更）→ 08-2
   3. 07-3（校正）→ 08-3・08-4（G_cal での判定）
   4. K の確認 → 09-1・09-2
   5. C に入る予定の変更（実装のコードと、AC11 の文書是正のうち I に入らないもの）をすべて commit・push し、その head を 10-* を実行する head（H_10）とする。H_10 の OID を TR に記録する。I に入る変更（TR・ログ・ADR・`docs/methods/`・`.ai/rationale/`・`tests/`）は H_10 の前後どちらでもよい（§1.3.1）
   6. H_10 を checkout した作業ツリーで、主文脈の新しい Claude Code セッションを開始し、O_s を取る（ST-TD-607-10 の前提 1）
   7. K と R の確認 → O_b → 10-1（dispatch）→ O_a → 10-2・10-3
   8. 11-3（文書と 09-*・10-* の結果の照合）
   9. 08-7（G が G_cal のまま残っていることの確認。G を B へ戻さない）
   ST-TC-607-04-1 が 03-* の確認 → 10-* の時刻順を判定するため、03-* は必ず 10-* より前に行う（F-607-03 の是正）。
3. やり直し条件（いずれかに当たれば、該当 TC を H' 以降の head で 2. の順を保ってやり直し、古い結果を合格に数えない）：
   - (a) 校正 proof は `agy_delegate/` 直下の全 `.py`/`.ps1` の hash（generator source）に束縛される（`agy_delegate/cohort_generator.py`）。07-3・09-*・10-* の H_x と H' の間で generator source の hash が異なれば、07-3 をやり直し、(e) に従う。
   - (b) H_10 と H' の間で C の path が1つでも変わっていれば（§1.3.1 の判定）、10-*（と 04-1・11-3・08-7）をやり直す。AC10 は AC11 で書き換えた後の契約と gate の下で得た結果でなければならない（F-607-02 の是正）。I の path だけの変更では、(a) に当たらない限り 10-* をやり直さない。やり直す時点で 07-3 の proof の有効期間（24時間）が過ぎていれば、07-3 をやり直し、(e) に従う。
   - (c) 07-3 の後、08-7 を終えるまでの間の G の変化は、原因で次の2つに一意に分ける（r5。F-607-16 の是正）。G を変えると global の snapshot hash が変わり、発行済み proof は一致しなくなる。
     - (c-1) 意図的な変更：主文脈が 08-1 と同じ手順（B は作り直さず最初の B を使う。変更前後の `permissions` をオーナーに示し、変更の直前に再確認を得る。変更前後の G の sha256・bytes 長、再確認（逐語）と変更の時刻、変更した主体を TR に時刻順に記録する）を踏んで G を変えたもの。判定は TR の記録で行い、変更後の sha256 として記録した値が、その後に観測した G の sha256 と一致するときだけ (c-1) とする。(c-1) の変更をしたら、次の実機 TC の前に 07-3 をやり直し、(e) に従う。古い G_cal との照合は行わず、この変化を不合格に数えない。(c-1) によるやり直しは1回までとする。2回目の意図的な変更が要ると判断したら、主文脈は G を変えずに実機手順を止め、残る実機 TC を未判定としてオーナーへ報告する（08-1 の変更内容の設計を見直す必要があるため）。
     - (c-2) それ以外の変化：原因が分からないもの、agy の run・CLI の正規化・校正入口など主文脈の意図的な変更以外の process によるもの、08-1 と同じ手順を踏まずに主文脈が変えたもの。G の変化を観測した TC（09-2・10-1 の実行直前の照合、または 08-7）を不合格とし、やり直しで合格に置き換えない。主文脈は実機手順を止め、変化の前後の sha256・bytes 長と、strict JSON として比べた最上位の差分の key 名を TR に記録してオーナーへ報告する（§1.5 の秘匿に従う）。再開の可否はオーナーが決め、本 VD は決めない。
     - (c-1) は次の実機 TC の前に 07-3 のやり直しを要するので、09-2・10-1 の直前照合と 08-7 で最後の 07-3 の G_cal との不一致を観測したときは、常に (c-2) に当たる。§1.4 の不合格とやり直しの両方に当たる観測は無い。
     - G の変更は恒久であり、11-3 の後も G を B へ戻さない（§1.8 の決定 (3)。U1 の解決）。実機手順に復元の段は無く、復元の TC も置かない。08-7 は G が G_cal のまま残っていることを確かめるもので、復元の TC ではない。
   - (d) やり直しで 10-* を実施し直しても、03-* の確認は先行しているので 03-* はやり直さない。
   - (e) 07-3 をやり直したら（理由が (a)・(b)・(c-1) のどれでも、それ以外でも）、新しい G_cal を基準に 08-3・08-4 を判定し直し、続けて 09-*・10-*（と 04-1・11-3）と 08-7 をこの順でやり直す。古い G_cal に基づく 08-3・08-4・08-7・09-*・10-* の結果を合格に数えない（F-607-12 の是正。08-3・08-4・08-7・09-2・10-1 はどれも G_cal を基準にするため）。
   - (f) C を変えた後に 11-3 の比べ直しを行うとき、それより前の 11-3 の不合格の観測は判定から外す。TR には残す。判定に使うのは比べ直した最後の結果だけとする。(b)・(c-2)・(e) による不合格（11-3 以外の TC の不合格を含む）はこの規定の対象外で、やり直しで合格に置き換えない。
4. 実機確認は PR merge 前に行う（主文脈の記録：オーナーは 2026-11-29 に案C＝1 PR で実装と実機確認を行うことを承認し、「実機確認は別 Issue」の例外を明示承認した。Issue #607 本文 Scope 7）。

### 1.3.1 I と C、10-* をやり直す変更の判定（F-607-02 の是正。r7 で除外リスト型へ反転：F-607-20）

- 方式：r3〜r6 は、AC10 の結果に効くファイルを数え上げる包含型（C_doc・C_gate・C_py の閉包）だった。この方式では、サブエージェントへ自動で読み込まれる `CLAUDE.md`・その `@` import の `.ai/guidance/common.md`・`.claude/rules/*.md` や、共通本文の必読リンク先などが作り方の上で C から落ち、落ちたファイルを H_10 の後に変えても 10-* がやり直されなかった（F-607-20）。r7 では逆に、AC10 の結果に影響しないと言える path の一覧 I を明示し、I に入らない path（C）の変更をすべてやり直しに数える。repo 内の数え上げの漏れは「やり直す」側に倒れるので、閉包を求める規則は要らない。
- I の一覧と根拠：

  | 接頭辞 | 中身 | 不活性とする根拠 |
  |---|---|---|
  | `agy_delegate/verify/` | ST/IT の TD・TC、TR、ログ | 試験の設計と記録。hook・`agy_delegate` のコード・agent 定義はどれも読まない。generator source（`agy_delegate/` 直下の `.py`/`.ps1`）に入らない |
  | `agy_delegate/adr/` | ADR | snapshot で ADR の内容を読むのは PostToolUse の `.claude/hooks/adr-notify.sh`（`adr.hook`）だけで、`tracking_status` が pending の ADR の ID を利用者向けの `systemMessage` で知らせるだけであり、tool の許否を返さない |
  | `docs/methods/` | 方法文書 | Claude Code が自動で読み込まず、agy-delegate の必読（`.claude/agents/agy-delegate.md`、`.ai/agents/agy-delegate.md` とそれが必読とする文書）でもない。snapshot で hook が起動する主な Python package（`agent_command_gate`・`issue_start`・`karte`・`karte_stop_once`・`blocker_gate`・`adr`・`codex_worktree_exec`）と `agy_delegate` の source は、この path を docstring・依存仕様の注記・文字列定数として書くだけで開かない（ac-designer が r7 で確かめた範囲） |
  | `.ai/rationale/` | 経緯・判断記録 | `docs/methods/` と同じ。`.ai/agents/agy-delegate.md` 自身が rationale を「非活性」と書いている |
  | `tests/` | テストと試験成績書 | テストは CI と各担当の検証コマンドが実行する。hook と通常 run は `tests` を import・実行しない |

  I の文書を担当が自分から読むことまでは否定しない。ただし担当に手順を課す正本（`.ai/agents/agy-delegate.md` とその必読の文書）は C に入るので、I の文書に手順の効力を持たせる変更は C の変更として現れる。I に入る path を読んで許否・注入・担当の手順を変える処理が H_10 にあったと分かったら、その接頭辞を I から外す VD の改訂を要し、10-* をやり直す。I を広げるのも VD の改訂でだけ行う。
- 判定（§1.3 の 3 (b)）：判定者は TR の H_10 の OID と H' で `git diff --name-status --no-renames H_10 H'` を読み、出た各行の path（改名は削除と追加の2行に分かれる）を I に当てはめる。path は `git diff` の引用（前後の `"` と非 ASCII の8進表記）を外した repo 相対 path で比べ、I の接頭辞のどれかで始まれば I に入る。I に入らない path が1行でもあれば 10-* をやり直す。全行が I に入れば、(a) に当たらない限りやり直さない。TR に H_10 が無い、H_10 が H' の PR の commit 列（`gh pr view --json commits`）に無い、または差分を求められないときは未判定とし、主文脈が H' 以降の head で 10-* をやり直す。
- C に入るものの例（当てはめを助けるだけで、判定は上の規則による）：`CLAUDE.md`、`.claude/rules/*.md`、`.ai/guidance/common.md`（サブエージェントへ自動で読み込まれる）、`.claude/settings.json`、`.claude/hooks/` 配下、hook が起動する Python package、`.claude/agents/agy-delegate.md`、`.ai/agents/agy-delegate.md` とその必読の文書（`.ai/skills/agy-delegate/`・`.ai/troubleshooting/agy-delegate.md`・`.ai/skills/silent-failure-diagnosis/`・`.claude/skills/silent-failure-diagnosis/`）、`agy_delegate/README.md` と `agy_delegate/` の I に入らない全ファイル、repo root への新しい `.py` ファイル・package、`.ai/feedback/ledger/`、VD と CP（`verification_design/`・`change_plan/` と `agy_delegate/` 配下の同名 directory）。ledger と VD・CP を I に入れないのは、hook と担当がそれらを読まないことを本 VD が確かめていないためである。
- H_10 の後に予定している変更の扱い：TR とログ（`agy_delegate/verify/reports/`・`logs/`）、ADR（`agy_delegate/adr/607-<slug>.toml`）、`docs/methods/agy-runtime-cohort-628.md` の是正、`.ai/rationale/` への経緯の移設、`tests/` のテストの追加・是正は I に入り、10-* のやり直しを生まない。一方、AC11 の整合のために `.claude/rules/*.md` や `.ai/guidance/common.md` の agy の記述を直すことは不活性ではなく C の変更であり、H_10 の後に行えば 10-* のやり直しを生む。`.ai/agents/agy-delegate.md`・`.ai/troubleshooting/agy-delegate.md`・`agy_delegate/README.md` の是正も同じである。だから AC11 の是正のうち C に入るものは H_10 の前に commit する（§1.3 の 2 の 5）。
- 差分に現れない状態（repo 外と Git 管理外）：hook の許否と注入は、H_10 と H' の差分に現れない状態でも決まる。既知のものは、`karte_stop_once.hook` が読む karte の台帳（K で扱う）、`issue_start.hook` が全ての Task/Agent の dispatch の前に読む worktree 台帳（R で扱う）、G（§1.3 の 3 (c) と 09-2・10-1 の直前照合で扱う）、repo 外の hook（Git 管理外の `.claude/settings.local.json`、利用者の global 設定、plugin の hook）、`.gitignore` で除外された repo 内のファイル（`tmp/` など）である。これらは §1.3.1 の判定の対象にせず、10-1 の直前の K・R・G の照合と、dispatch とサブエージェントの Bash がどの hook にも deny されなかったことの直接観測（ST-TD-607-10 の合格条件 1・4）で扱う。既知のもの以外の状態が許否に効いたときも、この直接観測で判定するので、差分に現れない状態で合否が黙って変わることは無い。Git 管理下のファイルの未 commit の変更と、追跡されていない（`.gitignore` で除外されていない）ファイルは、O_s・O_b・O_a で扱う（ST-TD-607-10 の前提 1）。

### 1.4 判定区分

- 合格：TC の期待結果をすべて満たす。
- 不合格：期待結果の1つ以上に反する観測がある。E の前提（agy の版・ログイン・quota・Windows 側の起動）の崩れで手順を完了できないときも不合格とし、TR に記録してオーナーへ報告して止める。quota による `ERROR` は成功ではなく、再試行は `.ai/agents/agy-delegate.md`「結果判定」の条件（D0 非該当・副作用・認可・有限回数）を満たした場合に限る。
- 10-1 の dispatch の deny の扱い（r7。F-607-21）：worktree 台帳の残留（ST-TD-607-10 の前提 4 の reason）以外の理由で dispatch が deny されたら、10-1 を不合格とし、やり直しで合格に置き換えない。主文脈は deny の reason と、分かれば deny した hook を TR に記録し、実機手順を止めてオーナーへ報告する。再開の可否はオーナーが決め、本 VD は決めない（(c-2) と同じ扱い）。
- G の変化の扱い：07-3 の後の G の変化は §1.3 の 3 (c) で一意に分ける。(c-2) は不合格で、やり直しの対象にしない。(c-1) は不合格に数えずやり直しを適用する。(c-1) のやり直しの上限を超えるときは未判定とする。
- 未判定：K が成り立たない・確認できない、R が成り立たない（10-1 の dispatch が worktree 台帳の残留で deny された場合を含む。ST-TD-607-10 の前提 4）、O_s・O_b・O_a のどれかで HEAD が H_10 と異なる・未 commit の変更か追跡されていないファイルがある・観測できない（ST-TD-607-10 の前提 1）、§1.3.1 の判定ができない（TR に H_10 が無いなど）、または §1.3 の 3 (c-1) のやり直しの上限を超える。未判定を合格として扱わない。未判定のまま merge 判定へ進めず、主文脈がオーナーへ報告する。

### 1.5 記録の秘匿

TR とログには、G・B・S の原 bytes、認証情報、agy の応答本文、prompt 本文、利用者名を含む絶対 path を載せない。載せるのは sha256、bytes 長、利用者名を `<user>` に置き換えた path、比較結果、差分の key 名、分類値（`classification`・`status`・`reasons`）、実行 ID と会話 ID、karte status の判定値である。B は Git 管理下に置かない。

### 1.6 1b で決める点（VD は形を固定しない）

| 記号 | 決める内容 | 本 VD が要求する性質 |
|---|---|---|
| P1 | 校正入口の形（`python3 -m agy_delegate` の新しい verb か、別 module か）と配置 | Git 管理された repo 内のコードで、`tmp/` 配下の何も import・実行しない。通常 `run` の入口から proof を注入できない |
| P2 | W をどの directory にするか | AC7〜AC10 で同じ W。`doc-system-v2/nodes` を持つ repo の作業ツリーなら G の deny がそれを覆う |
| P3 | 校正手順の文書の置き場（`agy_delegate/README.md` か `docs/methods/` か） | ST-TC-607-07-2 の要素をすべて持つ |
| P4 | （決定済み）G を変更する主体と、試験の後に戻すか | §1.8 の決定 (3)：AI（主文脈）が変更する。B を作った後、変更の直前にオーナーへ再確認する。変更は恒久で、試験の後も G を B へ戻さない。文書の食い違いは AC11 で是正する（ST-TC-607-11-1・11-2・11-5・11-6） |
| P5 | #628 の一時保全 session（finally で元へ戻す運用）を残すか | 現行手順の文書が AC8 の恒久設定と矛盾しない（ST-TC-607-08-6・11-6） |
| P6 | B の置き場 | Git 管理外。WSL 側に置くなら file 0600・親 directory 0700 |
| P7 | 校正が束縛する account 申告記録（`owner_record_sha256`）の与え方 | 申告記録を推測・自作しない。未回答なら発行しない（`docs/methods/agy-runtime-cohort-628.md:35`） |
| P8 | DD-AGY-628 の「恒久設定変更 0」を覆す記録（ADR）の slug と、移す経緯の置き場 | §1.7 の性質を満たす |

### 1.7 DD-AGY-628 の「恒久設定変更 0」を覆す根拠と記録の置き場

- 事実：DD-AGY-628（`docs/methods/agy-runtime-cohort-628.md:59`）と `agy_delegate/README.md:36` は、既定運用を一時保全 session とし、恒久設定変更と元 raw の新しい永続 backup を 0 に保つとしている。これは #628 で文書化された意図的な設計判断である（`.claude/rules/01-principles.md`「意図的設計の尊重」：覆す側に立証責任がある）。
- 覆す根拠（一次記録）：Issue #607 の追加 AC8（本文「追加 Acceptance criteria」節。2026-11-29 にオーナーの指示・承認により追加と明記）は、実機の G を受理条件へ変え、変更前のバックアップを保全することを受理条件にしている。これは DD-AGY-628 の「恒久設定変更 0」「新しい永続 backup 0」と両立しない。さらに、試験の後に G を B へ戻さない（恒久変更）ことはオーナーが 2026-11-30 に決定し、feedback ledger の `FBK-20261130-agyの実機設定は復元せず恒久変更する` に記録されている（§1.8 の決定 (3)。U1 の解決）。戻すと G の snapshot hash が変わって校正 proof が失効し（`docs/methods/agy-runtime-cohort-628.md:59` の「自然失効」）、通常 run のたびに再校正が要るためである。加えて、G の変更の直前のオーナーの再確認（ST-TC-607-08-1 で TR に逐語で残す）を、変更の時点の一次記録とする。旧版 r1 の「主文脈の dispatch によれば、オーナーは全て直すと指示した」という伝聞は根拠に使わない（F-607-06 の是正）。
- 覆さない範囲：校正 proof の有効期間（24時間。`docs/methods/agy-runtime-cohort-628.md:22`）と、binding の変化で proof が失効する設計は、オーナーが今回は見直さないと決めた（同じ ledger の記録）。本 PR はこれらを変えない。
- 記録の置き場（H' で確認する。ST-TC-607-08-6。現行手順の記述の書換えは AC11 の確認対象でもある。ST-TC-607-11-6）：
  1. ADR を `agy_delegate/adr/607-<slug>.toml`（置き場は `.ai/agents/creation-stage-contract.md`「成果物と保存」）に置き、DD-AGY-628 の該当判断が AC8 の運用について置き換わること（G を file-only 条件へ恒久に変え、B を保全し、試験の後も戻さない）、根拠（Issue #607 AC8、ST-TR-607 の 08-1 と 08-7 の記録）を書く。オーナー逐語を伴う決定は feedback ledger の ID で参照し、ADR へ複製しない。参照する ID は生存する決定 `FBK-20261130-agyの実機設定は復元せず恒久変更する` であり、それに `supersedes` で置き換えられた `FBK-20261130-agyの実機global設定はaiが変更する` を現行の根拠として参照しない。
  2. DD-AGY-628 の文書と `agy_delegate/README.md` の現行手順の記述（区分2。snapshot の `docs/methods/agy-runtime-cohort-628.md:59` と `agy_delegate/README.md:36`）を書き換え、ADR を参照する。
  3. 置き換わる前の判断の経緯（なぜ恒久変更 0 としたか）は、消さずに rationale（区分1。`.claude/rules/01-principles.md`「PR8「消さない」の適用範囲」）へ移すか、ADR に「置き換えた判断」として残す。
  4. #628 の実測記録（`tests/reports/TR-agy-runtime-628-live-five-uc.md`、`tests/reports/OBS-agy-runtime-628-*.json`、Issue コメント）は経緯の記録であり書き換えない。

### 1.8 本 VD が前提とするオーナー決定（2026-11-30）

主文脈が r2・r3・r4 の dispatch で取り次いだ決定である。(1)(3)(5)(6) は feedback ledger（`.ai/feedback/ledger/`）に記録済みで、VD ルートの `owner_decisions` から ID で参照する（r3。F-607-01 の是正）。(3) の ID は r4 で、`supersedes` により置き換えた後の生存する記録へ改めた。(2)(4) は ledger に記録が無いが、(2) の判定は gh と Git の記録だけで行い、(4) は本 VD の対象外なので、どちらもオーナー決定の記録に判定を依存させない。VD は決定の内容だけを使い、逐語を ADR・TR へ複製しない。

| 番号 | 決定 | ledger の ID | 本 VD での扱い |
|---|---|---|---|
| (1) | AC2「実行前に、削除対象をオーナーが確認している」は過去の出来事で、オーナーの記憶にも記録にも依存できない。オーナーが AC2 を未達のまま据え置くと明示判断した。Issue #607 本文の AC2 の行には、据え置きの注記が追記済み（主文脈が実施。AC 文言と checkbox は変えていない） | `FBK-20261130-過去の確認をオーナー記憶で判定するacを作らない` | AC2 を本 PR の判定対象から外す。AC2 の検証をオーナーの記憶・申告に依存させず、AI が確認済みと断定・捏造もしない。AC2 は未チェックのまま残し、AC 文言は変えない。AC2 を理由に他の AC の検証を止めない |
| (2) | AC1 の「#606 は merge 済み」は #627 の MERGED で裏付く。撤去前のラッパー経由の実行確認は未実施で、AC9 で満たす | 記録なし | ST-TD-607-01 は gh と Git の記録だけで判定し、オーナーの記憶を判定に使わない |
| (3) | P4（G の変更主体）は AI。B を作った後、変更の直前にオーナーへ再確認する。変更は恒久で、試験の後も G を B へ戻さない（U1 の解決。r4）。`.ai/agents/agy-delegate.md:11`・`agy_delegate/README.md:16` の「設定の適用はオーナーの手作業」、`agy_delegate/README.md:36`・`docs/methods/agy-runtime-cohort-628.md:59` の「恒久設定変更 0」との食い違いは AC11 の文書是正の対象。校正 proof の有効期間（24時間）と毎回の校正の設計は今回は見直さない | `FBK-20261130-agyの実機設定は復元せず恒久変更する`（`FBK-20261130-agyの実機global設定はaiが変更する` を `supersedes` で置き換えた記録。旧 ID は生存する決定ではないので `owner_decisions` に載せない） | §1.3 の 3 (c)、§1.7、ST-TC-607-08-1・08-5・08-6・08-7、ST-TC-607-11-1・11-2・11-5・11-6。復元の TC は置かない |
| (4) | `.claude/settings.local.json` の `mcp__agy__` 許可4行は Git 管理外の個人用ファイルで、主文脈が削除済み | 記録なし | 本 VD の対象外 |
| (5) | `.ai/agents/agy-delegate.md:62` の撤去前の引渡し義務の現在形の記述を AC11 の検証対象に加える（レビューの F-607-10） | `FBK-20261130-提示した食い違いは全て当該prで直す` | ST-TC-607-11-1 |
| (6) | `.ai/troubleshooting/agy-delegate.md:5`・`:11` の食い違いを AC11 の検証対象に加え、当該 PR で直す（レビューの F-607-13。scope: out だが当該 PR で直すと決定） | `FBK-20261130-提示した食い違いは全て当該prで直す` | ST-TD-607-11 の確認対象と合格条件 7、ST-TC-607-11-5 |

#### U1 の解決（r3 で検出し、r4 でオーナー決定 A により解決）

- 論点：試験（11-3）の後に G を B へ戻すか。r3 の時点の ledger の記録（`FBK-20261130-agyの実機global設定はaiが変更する`）は推奨に「復元」を含み、AC8 を恒久の変更として扱う本 VD と食い違っていたため、r3 で status を stop にした。
- 決定（2026-11-30。主文脈の r4 の dispatch で受領）：A＝戻さない（恒久変更・バックアップ保全）。主文脈は旧記録を `supersedes` で置き換える `FBK-20261130-agyの実機設定は復元せず恒久変更する` を ledger に記録した。この記録の推奨は「復元しない。設定を file-only 条件に恒久変更し、変更前のバックアップを保全する。変更の直前にオーナーへ再確認する」で、変更の直前にオーナーへ再確認する主体（AI＝主文脈）が変更する形を保っている。理由は、復元すると校正 proof が失効して通常 run のたびに再校正が要ること。校正の有効期間（24時間）と毎回の校正の設計は、オーナーが今回は見直さないと決めた。
- 本 VD での扱い（r4）：§1.3 の 3 (c) に恒久であることと復元の段・TC が無いことを書き、§1.7 の根拠と ADR が参照する ID を新しい記録にし、ST-TD-607-08 の合格条件 7（ST-TC-607-08-7：実機手順の最後に G が G_cal のまま残る）を置き、ST-TD-607-11 の確認対象に `agy_delegate/README.md:36`・`docs/methods/agy-runtime-cohort-628.md:59` を加えた（ST-TC-607-11-6）。復元の TC は置かない。AC の文言は変えない。AC8 の文言（設定が受理条件を満たし、変更前のバックアップが保全されている）と一致する。

### 1.9 H' で判定する TC のうちコマンドの実行を要するものの実行主体と記録先（F-607-14 の是正）

pr-reviewer は記録を読んで判定するだけで、コマンドを実行して結果を記録しない。H' で判定する TC のうち、次の表に無いもの（01-1・01-3・04-1・06-1・07-2・08-5・11-1・11-2・11-5・11-6）は、GitHub 上の記録（`gh` の読取）・TR・H' の作業ツリーの文書を読むだけで判定する。TR への記録は commit を伴い head を進めるので、H' の時点の実行が要るものは CI に割り当て、head が進んでも結果が保たれるものだけを主文脈に割り当てる。

| TC | 実行主体 | 実行する時点と内容 | 記録先 | 判定者が読むもの |
|---|---|---|---|---|
| ST-TC-607-01-2 | 主文脈 | 任意の H_x（実機手順と同じ PR の head）で `git merge-base --is-ancestor d185ae1c46e7b0a3ebfeb9d862954151b2227b43 H_x` を実行する | TR（H_x の OID、コマンド、終了コード、UTC 時刻） | TR と、H' の PR の commit 列（`gh pr view --json commits`）。H_x が H' の PR の commit 列にあれば、祖先関係は H' でも保たれる（commit を足しても祖先は失われない）。H_x が commit 列に無い（force push・rebase で履歴が書き換わった）ときは、主文脈が新しい head でやり直す |
| ST-TC-607-07-1 | CI と主文脈 | CI：`tests` workflow の job が IT-TC-607-AD-04-2・AD-04-3 を H' の PR の check として実行する（CI の checkout は Git 管理外の `tmp/` を持たない新しい作業ツリーで、`.gitignore` が `tmp/` を除外している）。主文脈は実行しない | CI の run のログ（head が H' の run） | H' の check の結果（`gh pr checks`）が成功、IT-TC-607-AD-04-2・AD-04-3 のテストが H' の `tests/` にあり CI の job が発見して実行する位置にあること、校正入口のファイルが H' の PR のファイル一覧または H' の tree にあること |
| ST-TC-607-07-4 | CI | IT-TC-607-AD-04-1 を H' の PR の check として実行する | CI の run のログ（head が H' の run） | H' の check の結果、IT-TC-607-AD-04-1 のテストの位置、H' の `agy_delegate/cli.py` の `run` の引数定義（読む） |
| ST-TC-607-08-6 の `git diff` | 不要（差分の読取） | — | — | H' の PR のファイル一覧（`gh pr view --json files` か `gh pr diff`）に `tests/reports/TR-agy-runtime-628-live-five-uc.md` と `tests/reports/OBS-agy-runtime-628-*.json` が無いこと |
| ST-TC-607-11-4 | CI | `asset-parity` workflow（`.ai/**` 等の変更で PR に対して起動する）が `python3 -m asset_parity check` を実行する | CI の run のログ（head が H' の run） | H' の `asset-parity` の check が成功。AC11 の是正は `.ai/**` を変えるので、本 PR は同 workflow を必ず起動する。H' の check が無ければ未判定とする |

- CI と IT-TC の対応：ST-TC-607-07-1 の「import error で終わらない」「import 先に `tmp/` 配下が無い」は IT-TC-607-AD-04-2 を CI で実行すれば足り、「usage または固定の拒否理由を出す」は IT-TC-607-AD-04-3 で足りる。ST-TC-607-07-4 の「proof の path・manifest・検証済みフラグを受ける引数が無い」は IT-TC-607-AD-04-1 で足りる。
- pull_request の CI は PR の head と base を合わせた commit を checkout する。H' の check の結果を、H' の内容に対する結果として扱う（base 側に `tmp/` 配下や校正入口の変更が入らない限り結論は変わらない）。


## 2. ST-TD（AC ごと）

### ST-TD-607-01（AC1）
- AC：#606（S1）は merge 済み。撤去前の `agy-delegate`（ラッパー経由）の実行確認は未実施であり、追加AC 9で実機確認する
- 確認対象：#606 の実装 PR（#680→#627）が main へ merge されていること。撤去前の実行確認が未実施だったことが Issue に記録され、その代わりの確認が AC9 で行われたこと。
- 合格条件：PR #680 と #627 が MERGED、#627 の base が main、merge commit `d185ae1c46e7b0a3ebfeb9d862954151b2227b43` が H' の祖先。#627 の `mergedAt` が撤去の日（2026-11-29）より前。Issue #607 本文に「撤去前の実行確認は未実施」の記述がある。ST-TD-607-09 が合格。
- 注記：Issue #606 自体は open（18/21 AC、Issue #607 の2件目のコメント）。本 AC が言う「merge 済み」は実装 PR の merge と読み、Issue #606 の close を合格条件にしない（§1.8 の決定 (2)）。判定に使うのは gh と Git の記録だけで、オーナーの記憶を使わない。

### AC2 — 据え置き（本 PR の判定対象外。ST-TD を置かない）
- AC：実行前に、削除対象（MCP 登録・ディレクトリ）をオーナーが確認している
- 扱い：§1.8 の決定 (1)（`FBK-20261130-過去の確認をオーナー記憶で判定するacを作らない`）により、オーナーが未達のまま据え置くと判断した。Issue #607 本文の AC2 の行には据え置きの注記が追記済み。本 VD は AC2 の ST-TD・ST-TC を置かず、VD の `st_td` にも入れない（CP の `ac_refs` にも入らない）。機械可読の記録は VD ルートの `verification` の「AC-2 据え置き」の項。
- 禁止：AC2 を満たしたとする記録を AI が作らない。オーナーに撤去前の確認の記憶・申告を求めない。Issue の AC2 の checkbox を変更しない。
- 他の AC との関係：AC2 の未達は AC1・AC3〜AC11 の判定を止めない。PR の closure 宣言（`Closes`/`Refs`）と Issue の close 可否は主文脈とオーナーが扱い、本 VD は決めない。

### ST-TD-607-03（AC3）
- AC：`claude mcp list` に `agy` ブリッジが無い／ディレクトリが存在しない
- 合格条件：E で `claude mcp list` の出力に名前 `agy` のサーバが無く、`claude mcp get agy` が見つからない旨で終わる。`/mnt/c/Users/<user>/tools/agy-mcp-bridge` が存在しない。確認は §1.3 の実機手順の最初（10-* より前）に行い、時刻と出力（秘匿後）が TR にある。

### ST-TD-607-04（AC4）
- AC：撤去後も `agy-delegate` が動作する
- 対象 PF の解釈：本 AC の `agy-delegate` は Claude Code の agy-delegate（`.claude/agents/agy-delegate.md`）と読む。Codex の agy-delegate（`.codex/agents/agy-delegate.toml`）の動作は本 AC で判定せず、TR に「Codex は判定対象外」と書く。Copilot には agy-delegate が無い（非移植）。
- 解釈の根拠：
  1. 同じ Issue の AC10（2026-11-29 にオーナー承認で追加）が、撤去後の agy-delegate 経由の通常 run の確認を「Claude の `agy-delegate`」「Claude 実機で確認」と限定している。AC4 の動作は AC10 の run で判定する。
  2. Codex 側の通常 run の解禁には、Codex の live hook の適用の確認が別に必要と現行の正本が書いている（`.ai/agents/agy-delegate.md:68`「Codex側の通常run解禁にはlive hook適用の確認も必要である」）。Issue #607 の Scope 1〜7 はこの確認を含まない。
  3. Issue #607 の Scope 6 は撤去後の確認を `claude mcp list` と並べて書いている。
- 解釈が覆る場合：オーナーが AC4 に Codex を含めると判断した場合、Codex の live hook の確認が要り、本 PR の範囲（Scope 1〜7）を超える。その場合は主文脈が AC の割り当てをオーナーへ戻す（本 VD は Codex の TC を置かない）。
- 合格条件：ST-TD-607-10 が合格し、その通常 run の時刻が撤去の実施（2026-11-29）より後で、ST-TD-607-03 の確認より後である。動作の経路がラッパー（`python3 -m agy_delegate run`）であり、MCP の `agy` サーバを使っていない。

### ST-TD-607-05（AC5）
- AC：`~/.codex/config.toml` の言及が整理されている（または不要と確認済み）
- 合格条件：`~/.codex/config.toml` を TOML として読め、`mcp_servers` に key `agy` が無く、ファイル中に文字列 `agy-mcp-bridge` が無い。保全物 `config.toml.before-agy-removal` が保全先に実在する。確認は §1.3 の実機手順の最初（10-* より前）に行う。

### ST-TD-607-06（AC6）
- AC：実施内容（日時・実施者・保全した diff の場所）が本 Issue に記録されている
- 合格条件：Issue #607 に、撤去の日時、実施者、保全物の場所の3項目がある。記録された保全物（`agy-mcp-bridge-local.patch` 13,367 B、`run-wsl.sh` 513 B、`config.toml.before-agy-removal` 9,664 B）が記録の場所に実在し、bytes 長が記録と一致する。

### ST-TD-607-07（AC7）
- AC：校正（通常 run に必要な証明書の発行）を行う入口が、リポジトリで管理されるコードとして整備され、手順が文書化されている
- 確認対象：#628 で Git 管理外の `tmp/`（`tmp/agy_live_probe.py`・`tmp/agy_parallel_probe.py` と関連ファイル。`tests/reports/OBS-agy-runtime-628-live-provenance.json` の `entry`）が担っていた校正を、repo のコードと文書で再現できること。
- 合格条件：
  1. 校正入口が H' で Git 管理され、`tmp/` を含まない新しい作業ツリーからでも起動できる（import error にならない）。`tmp/` 配下を import・実行しない。実行は H' の CI が IT-TC-607-AD-04-2・AD-04-3 として行う（§1.9）。
  2. 手順の文書が ST-TC-607-07-2 の要素をすべて持ち、文書のコマンドが入口の実際の引数と一致する。
  3. E で文書の手順どおりに実行すると、発行結果が `state = committed` で、`proof_sha256` が64桁の小文字16進になる。`durability_confirmed` が false なら警告が TR に記録されている。校正の前後の設定 bytes の扱いは ST-TC-607-07-3（G1 から G_cal への変化は N だけを許す。project/shared は不変）。
  4. 通常 `run` の入口に、proof の path・manifest・検証済みフラグを渡す経路が無い（`agy_delegate/README.md:30`・`docs/methods/agy-runtime-cohort-628.md:13` の既存契約を保つ）。
- 1b依存：P1・P3・P5・P7

### ST-TD-607-08（AC8）
- AC：実機の global 設定が受理条件（作業ディレクトリの `read_file`/`write_file` の allow 2件、`doc-system-v2/nodes` への `write_file` と全 command の deny、ask 空）を満たし、変更前のバックアップが保全されている
- 合格条件：
  1. 主文脈が B を作った後、G を変更する直前に、オーナーが変更内容（G の permissions の変更前と変更後）を再確認したことが逐語で記録されている（§1.8 の決定 (3)）。時刻の順が B の作成 → 再確認 → 変更。変更前の G の sha256 と bytes 長が記録されている。
  2. B が P6 の場所に実在し、sha256 と bytes 長が 1 の記録と一致する。B は Git 管理外にある。
  3. G_cal の `permissions` が、`agy_delegate.native_policy.expected_file_only_rules(W)` の返す allow・ask・deny と完全に一致する。すなわち allow は W の `read_file` と `write_file` の2件、ask は空、deny は W の `doc-system-v2/nodes` への `write_file` と `command(regex:.*)` の2件で、これ以外の rule が無い。
  4. B と G_cal の差分が、最上位 key `permissions` と N に限られる。それ以外の差分は不合格とする。基準時点は B（変更前）と G_cal（校正 proof が束縛した snapshot）で、ST-TC-607-07-3 と同じ G_cal を使う（F-607-04 の是正）。07-3 をやり直したら、3 と 4 は新しい G_cal で判定し直す（§1.3 の 3 (e)。F-607-12 の是正）。
  5. 変更した主体が AI（主文脈）であることと変更の時刻が記録されている。
  6. 現行手順を記述する文書が AC8 の恒久設定と矛盾せず、DD-AGY-628 を覆す記録が §1.7 の置き場にある（現行手順の記述は ST-TD-607-11 の合格条件 8 でも確認する）。
  7. 試験の後も G を B へ戻さない（§1.8 の決定 (3)。恒久変更）：実機手順の最後（11-3 の後）に取った G の sha256 と bytes 長が最後の 07-3 の G_cal と一致し、TR に G を B へ戻した記録が無い。不一致は §1.3 の 3 (c-2) に当たり不合格とし、主文脈がオーナーへ報告する。復元の TC は置かない。
- 1b依存：P2・P5・P6・P8

### ST-TD-607-09（AC9）
- AC：`agy_delegate` の inspect が合格し、通常 run が実機で1回成功する（出力が依頼対象を正しく反映していることを確認）
- 前提（F-607-08 の是正）：通常 run の直前に主文脈が K を確認し、結果（`verdict`、各リストの件数、`escalate`）を時刻とともに TR に記録する。K が成り立つときだけ `--caller-state ready` を渡す。成り立たない・確認できないときは run を実行せず（`--caller-state stopped` での代わりの起動もしない。`.ai/agents/agy-delegate.md:9`「#513 の停止中にラッパーを代替経路として使わない」）、未判定とする。
- 合格条件：
  1. `python3 -m agy_delegate inspect --workspace W --settings S` が終了コード 0 で、出力 JSON の `classification` が `static_valid`、`reasons` が空。
  2. ST-TC-607-07-3 で発行した proof の有効期間内（24時間）に、同じ W・S・X で `python3 -m agy_delegate run ... --caller-state ready` を1回実行し、終了コード 0、`classification` が `success_candidate`、`reasons` が空、`status` が `SUCCESS`、`agy_version` が `CONTRACT_VERSION`、会話 ID が空でない。実行の直前の G の sha256 が最後の 07-3 の G_cal と一致する（不一致は §1.3 の 3 (c-2) に当たり不合格）。
  3. 応答が依頼対象を正しく反映している：prompt に含めない期待値（主文脈が実行の直前に生成した乱数）を応答から読み取れ、主文脈の保持する期待値と一致する。
  4. `workspace_changes` に、依頼していない変更が無い。
- 1b依存：P2

### ST-TD-607-10（AC10）
- AC：Claude の `agy-delegate` 経由でも通常 run が成功する（Claude 実機で確認）
- 前提：
  1. 実際に効く作業ツリーが H_10 であること（r7。F-607-19）：主文脈は H_10 を checkout し `git status --porcelain=v1 --untracked-files=all` が空の作業ツリーで、10-* のために新しい Claude Code セッションを開始する。新しいセッションを前提に置くのは、hook の設定と agent 定義をセッションの開始時に固定するか途中で読み直すかを本 VD が確かめていないためである。H_10 の作業ツリーで開始し、O_s から O_a まで作業ツリーが変わらなければ、どちらの仕様でも効くのは H_10 の内容になる。この作業ツリーは、そのセッションの project directory（hook の `$CLAUDE_PROJECT_DIR`）である。主文脈は O_s（セッションの最初の操作。他のどの tool の呼出しよりも前）、O_b（dispatch の直前）、O_a（dispatch の終了の直後）を取る。セッションの開始から O_a までの間、主文脈は Git 管理下のファイルを変えず、追跡されないファイルを作らない。K・R・G の照合や run directory の一覧などの記録は Git 管理外の `tmp/` に置き、O_a の後に TR へ写す（F10 は W の `tmp/` 配下に置く）。
  2. 10-* を実行する head（H_10）には、C に入る予定の変更（実装のコードと、AC11 の文書是正のうち I に入らないもの）がすべて入っている。H_10 と H' の間で C の path が変わっていれば 10-* をやり直す（§1.3 の 3 (b)、§1.3.1。F-607-02・F-607-20 の是正）。
  3. dispatch の直前に主文脈が K を確認し、ST-TD-607-09 の前提と同じ扱いをする。K が成り立つときだけ、サブエージェントへ `--caller-state ready` を渡す。
  4. dispatch の直前に主文脈が R を確認し、結果（`stale`・`stopped`・`collected` のエントリの件数、どのエントリにも紐づかない worktree の件数、台帳を読めたか）を時刻とともに TR に記録する（r6。F-607-18）。R が成り立たなければ dispatch せず未判定とする。R を確かめる手段が無い・確かめられないときは、dispatch の結果の直接観測で代え、TR にその旨を記録する。R を確かめたかどうかによらず、dispatch が worktree 台帳の残留（`issue_start/gate_residue.py` の reason `ISSUE_START_WORKTREE_RESIDUE`・`ISSUE_START_WORKTREE_UNCLAIMED`・`ISSUE_START_WORKTREE_LEDGER_ERROR`）で deny されたら、その回は未判定とし（不合格にも合格にも数えない）、TR に deny の reason を記録する。残留の解消は主文脈の通常の運用で行い、本 VD は手段を決めない。解消した後は K・R・G の照合からやり直して O_b を取り、dispatch する。台帳以外の理由で dispatch が deny されたら、合格条件 1 に反するので不合格とし、やり直しで合格に置き換えない。主文脈は deny の reason と、分かれば deny した hook を TR に記録し、実機手順を止めてオーナーへ報告する。再開の可否はオーナーが決め、本 VD は決めない（r7。F-607-21。§1.4）。
- 合格条件：
  1. 主文脈が Claude Code の agy-delegate サブエージェントへ通常 run を dispatch し、その Task/Agent の呼出しがどの hook にも deny されずにサブエージェントが起動する。サブエージェントの Bash が `python3 -m agy_delegate run ...` の単一コマンドとして、どの hook にも deny されずに実行される。対象の hook は、H_10 の `.claude/settings.json` に載る全 hook（event と matcher を問わない。snapshot の時点で dispatch に掛かる `.claude/hooks/issue-start-gate.sh` と `.claude/hooks/karte-stop-once.sh` の `pre`、Bash に掛かる `.claude/hooks/agent-command-gate.sh` と `.claude/hooks/karte-stop-once.sh` の `pre` を含む）と repo 外の hook である（§1.3.1。F-607-15・F-607-18 の是正）。dispatch が通ったことは合格条件 4 のログで当該 Task/Agent の呼出しの tool 結果が hook の deny でないことで、Bash が実行されたことは当該呼出しの tool 結果に実行 ID があることで確かめる。
  2. サブエージェントの報告に実行 ID・会話 ID・結果分類があり、分類が `success_candidate`。W の `tmp/agy/<実行 ID>/result.json` が実在し、その `status` が `SUCCESS`。実行の直前の G の sha256 が最後の 07-3 の G_cal と一致する（不一致は §1.3 の 3 (c-2) に当たり不合格）。
  3. 応答が依頼対象を正しく反映している（ST-TD-607-09 の 3 と同じ方法。期待値は AC9 と別の値）。
  4. その実行がサブエージェント経由であることを、判定者が repo 内の記録だけで確かめられる（F-607-07 の是正）：
     - W の `tmp/agy/` 配下の run directory の一覧を dispatch の直前と直後に取り、増えたものがちょうど1件で、その実行 ID がサブエージェントの報告と一致する。
     - Claude Code のセッション記録（主文脈のセッションと、当該 dispatch のサブエージェントの transcript。いずれも JSONL）から、dispatch の開始から終了までの間の Bash の tool 呼出しを機械的に抽出したログを `agy_delegate/verify/logs/` に置く。ログは、各記録ファイルの path（利用者名を `<user>` に置換）と sha256、抽出した時間窓、抽出の条件、各呼出しの時刻・呼出し元（主文脈かサブエージェントか）・command が `python3 -m agy_delegate run` で始まるかの真偽値・tool 結果の実行 ID を持ち、prompt 本文と応答本文を持たない。主文脈の呼出しで真になるものが0件、サブエージェントの呼出しで真になるものが1件で、その実行 ID が上の1件と一致する。加えて、ログは当該 dispatch の Task/Agent の呼出し（主文脈のセッション記録にある）の時刻と、その tool 結果が hook の deny かの真偽値を持ち、それが偽である（r6。F-607-18）。
     - 抽出は主文脈が行うため、記録ファイル自体の改ざん耐性は保証しない。この限界を TR に書く。
  5. 実際に効いた作業ツリーが H_10 であったこと（r7。F-607-19）：前提 1 の O_s・O_b・O_a のそれぞれについて、UTC 時刻、HEAD の OID、porcelain の出力が空かが TR にあり、3つとも OID が TR の H_10 と一致し、出力が空である。O_s が当該セッションの最初の操作で、O_b が dispatch の開始より前、O_a が dispatch の終了より後である（時刻は合格条件 4 のログの dispatch の呼出しの時刻と比べる）。一致しない・出力が空でない・観測できない・TR に無いときは、その回を未判定とし（合格にも不合格にも数えない）、TR に観測の値（出力が空でなければ出た path の一覧）を記録して、前提 1 の新しいセッションの開始からやり直す。
- 注記：Codex 側の agy-delegate は本 AC の対象外（AC 文言が「Claude 実機」。ST-TD-607-04 の解釈の根拠 1・2）。

### ST-TD-607-11（AC11）
- AC：文書と実装の食い違い（`.ai/agents/agy-delegate.md:41`「通常 run は常に停止」、`agy_delegate/README.md:64`「5UC は別途実機検証」）が解消されている
- 確認対象（snapshot の行）：
  - `.ai/agents/agy-delegate.md:41`：agy 1.3.3 の実測を根拠に「通常 run は子プロセス未起動で停止する」と書く。実装（`agy_delegate/runner.py` 以下）は、有効な校正 proof・file-only の G・1.4.8 の条件が揃えば agy を起動する。
  - `agy_delegate/README.md:64`：「現版5UC完了は別途実機検証する」と書く。#628 で5UCは実機確認済み（`tests/reports/TR-agy-runtime-628-live-five-uc.md`）。
  - 追加（§1.8 の決定 (3)）：`.ai/agents/agy-delegate.md:11`「設定はオーナーが手で適用し」と `agy_delegate/README.md:16`「適用はオーナーが手で行う」は、P4 の決定（AI が変更）と食い違う。
  - 追加（§1.8 の決定 (5)。F-607-10）：`.ai/agents/agy-delegate.md:62`「#607 の撤去前には使用版/環境/設定条件と UC 実測記録を引き渡す」は、撤去が 2026-11-29 に終わった後も現在形の義務として残っている。
  - 追加（§1.8 の決定 (6)。F-607-13）：`.ai/troubleshooting/agy-delegate.md:5`「設定欠落・競合はオーナーが手で修正する」は、P4 の決定（AI が変更）と食い違う。同 `:11`「全設定層と合成規則、WSL/Windows cwd、symlink/alias、画像、各 UC の実機記録は未取得であり、bridge 撤去前の確認項目として残る」は、#628 の5UC の実機確認（`tests/reports/TR-agy-runtime-628-live-five-uc.md`）と撤去の完了（2026-11-29）と食い違う。
  - 追加（§1.8 の決定 (3)。r4）：`agy_delegate/README.md:36`「既定の校正/5UC は承認済み temporary 保全 session で…finally 元へ復元する…恒久設定変更や原 raw の新永続 backup を前提にしない」と `docs/methods/agy-runtime-cohort-628.md:59`「既定運用は承認済み temporary 保全 session とする…恒久 config 変更/元 raw の新永続 backup は 0 を維持し」は、G を恒久に変え B を保全し試験の後も戻さない決定と食い違う。
  - 追加の5項は AC 文言を変えずに、オーナー決定で AC11 の確認対象に加えたものである。
- 合格条件：
  1. `.ai/agents/agy-delegate.md`「現在の利用制約（運用状態の正本）」節に、通常 run が無条件に停止するという記述が無い。agy を起動する条件（校正 proof・G の受理条件・版）と、満たさないときに未起動で停止することが書かれ、版の記述が `CONTRACT_VERSION` と一致し、校正手順の文書（AC7）へ参照がある。
  2. `.ai/agents/agy-delegate.md`「返却」節に、撤去前の引渡し義務を現在の義務として書く記述が無い。経緯として残す場合は rationale（区分1）にある。
  3. `.ai/agents/agy-delegate.md`「実行前と権限境界」節と `agy_delegate/README.md`「現在の停止境界」節の、G の適用主体の記述が P4 の決定（AI が B を作った後、変更の直前にオーナーへ再確認して変更する）と矛盾しない。agy-delegate 担当が自分で許可を拡大しないという記述は残る。
  4. `agy_delegate/README.md` に「5UC は別途実機検証」の趣旨の記述が無く、実機確認の記録（TR-628 と本 Issue の TR）を参照する。未観測として残す事項（例：engine の書込拒否の直接観測）は、実際に未観測のものだけが残る。
  5. 上の文書の記述（1〜4 と 7・8）が、AC9・AC10 の実測結果と矛盾しない。
  6. 横展開先を含めて資産の整合が崩れない（`python3 -m asset_parity check` が終了コード 0。H' の CI で判定する。§1.9）。
  7. `.ai/troubleshooting/agy-delegate.md` に、設定の欠落・競合をオーナーが手で修正するという記述が無く、G の変更主体の記述が P4 の決定と矛盾しない（agy-delegate 担当は自分で設定・許可を変えず、停止して報告する旨は残る）。撤去前の確認項目・#607 への引渡しを現在の義務として書く記述が無い。実機記録が未取得として残る事項は、TR-628 と ST-TR-607 で実際に観測していないものに限られ、5UC の実機記録を未取得と書かない。
  8. `agy_delegate/README.md` と `docs/methods/agy-runtime-cohort-628.md` の現行手順の記述に、既定運用を一時保全 session（finally で元へ復元）とすることや、恒久設定変更・元 raw の新しい永続 backup を 0 に保つことを、G の恒久変更（B を保全し試験の後も戻さない）と矛盾する形で書く記述が無く、§1.7 の ADR を参照する。置き換えた判断の経緯は消さずに rationale か ADR にある（§1.7 の 3）。校正 proof の有効期間（24時間）と binding の変化で proof が失効する記述（`docs/methods/agy-runtime-cohort-628.md:22`）は変わっていない（§1.8 の決定 (3)。今回は見直さない）。
  9. ST-TC-607-11-3 を C の変更の後に比べ直すときは、§1.3 の 3 (f) に従い、それより前の 11-3 の不合格の観測を判定から外す（TR には残す）。
- 順序：1〜4 と 7・8 の是正のうち C に入るファイル（`.ai/agents/agy-delegate.md`・`.ai/troubleshooting/agy-delegate.md`・`agy_delegate/README.md` と、整合のために直す場合の `.claude/rules/*.md`・`.ai/guidance/common.md` など I に入らない全ファイル）の変更は 10-* より前に commit し、H_10 に含める（§1.3 の 2 の 5）。`docs/methods/agy-runtime-cohort-628.md` と `.ai/rationale/` は I に入るので、10-* の前後どちらで変えてもやり直しは要らない（§1.3.1）。10-* の後に 5 のために C を変えたら 10-* をやり直す（§1.3.1）。
