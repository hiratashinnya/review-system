# UT-TD-607-docs

Issue #607 の work unit **WU-607-docs** の単体テスト設計（工程2a）。利用者向け文書の3つの一覧（許可コマンド・実行面 E・指示文 G）が実装の定数と一致することを試験で固定し、2b（文書の書き換え）への引き継ぎを 3. に置く。

- 入力: ルート CP `change_plan/CP-607.toml`（digest は TestDesign の `input_digest`）の interfaces「文書（WU-607-docs）」。葉 CP `agy_delegate/change_plan/CP-607.toml` の一覧 E・G・許可コマンド・failure_behavior。2b の範囲の追加は、2026-12-28 のコメントで承認された。[オーナー決定](https://github.com/hiratashinnya/review-system/issues/607#issuecomment-8147888515)
- 上位の検証との対応: VD `verification_design/VD-607.toml` の ST-TC-607-13（U5 (1)）のうち、許可コマンドの一覧の一致。5項目の記載と、文書と実装の食い違い（U5 (2)）は、2b の独立レビューが読んで判定する。
- TC: `tests/agy_delegate/test_document_lists.py`。TestDesign: `test_design/TD-607-docs.toml`。Red ログ: `agy_delegate/verify/logs/UT-RED-607-docs-test_document_lists.txt`。
- 著作: Claude（test-writer の代行。オーナー指示により、2026-12-27 9:11 JST までは Codex を使わない）。2a 審査 round 67 の是正は Codex（gpt-6.2-sol、推論予算 xhigh。test-writer の代行が起動し、確かめて細部を直した）。

## 1. 一覧の書き方（2b が守る契約）

試験は、見出しではなく目印で一覧を見つける。目印は、定数の完全名を入れた HTML の注釈の対で、描画すると見えない。

```text
<!-- BEGIN agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS -->
- `CLAUDE.md`
- `CLAUDE.local.md`
（残りも同じ形）
<!-- END agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS -->
```

- 目印の対は、1つの文書に定数ごとに1つだけ置く。目印の例を文章に書かない（2つ目と数える）。
- 目印の間に書くのは、バッククォートで囲んだ名前と区切りだけ。名前は定数の文字列のまま（末尾に `/` を足さない）、1回ずつ書く。区切りは、箇条書きの記号（`-`・`*`・`+`）、表の罫線（`|`・`:`）、`・`・`、`・`,`・`。`、空白、改行。1行に並べてもよい。
- 説明、条件、見出しは目印の外に書く。見出しの言葉と、一覧を置く順は自由。

| 定数 | 一覧を置く文書 |
|---|---|
| `agy_delegate.managed_commands.READ_ONLY_COMMAND_NAMES` | `agy_delegate/README.md` |
| `agy_delegate.managed_surfaces.EXECUTION_SURFACE_PATHS` | `agy_delegate/README.md`・`.ai/agents/agy-delegate.md` |
| `agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS` | 上の2つと `.ai/skills/agy-delegate/SKILL.md` |

## 2. 試験の一覧

どれも、足りない・余分・重複のどれかがあるか、一覧が1つに決まらなければ失敗する。文章は見ない。

| 番号（UT-TC-607-docs-） | 確かめること | 根拠 |
|---|---|---|
| 01a | 許可コマンドの一覧（README）が、定数と集合として一致する | CP-12、ST-TC-607-13 |
| 01b | 実行面 E の一覧（2文書）が、定数と集合として一致する | CP-12（README）・CP-3 |
| 01c | 指示文 G の一覧（3文書）が、定数と集合として一致する | 同上（G は FBK-20261206-agyにエージェントへの指示文を書かせない） |

## 3. 2b への対応表

出所の記号は、次の項を上から数えた番号である。出所にある内容はここに写さず、足りない回復は 3.4 に補う。

- `CP-n`: ルート CP の interfaces「文書（WU-607-docs）」の項。
- `managed-n`: UT-TD-607-managed の 9. の「CP の項目に加えて次の3つを書く」の下の項。`lock`: UT-TD-607-lock の 6. の WU-607-docs の項。
- `flow-n`・`setup-n`: UT-TD-607-flow の 7. と UT-TD-607-setup の 6. の、WU-607-docs の項の下の項（`setup-0` は、その前の文）。`flow-1.5`・`setup-1.1`・`setup-1.2` は、その文書の節。
- `決定-n`: 入力の 2026-12-28 のオーナー決定の (n)。このコメントを、ルート CP に対する今回の範囲変更の承認記録とする。

### 3.1 `agy_delegate/README.md` だけに書く

| 書くこと | 消す・改める今の記述 | 出所 |
|---|---|---|
| CLI（`run`・`inspect`・`setup`）の引数・終了コード・出力の欄。報告は JSON として読む | 冒頭の `--settings` を両例から外し、`inspect` の例は 3.3 の担当の「起動契約」と同じ引数にする。`--caller-state` の必須指定は `run` の説明に置く。「現在の停止境界」の `inspect` の説明は依頼元・global の分類・baseline の診断に改め、手動適用の文は初回の設定適用に案内する文に替える | CP-1 の CLI、flow-1.5、葉 CP の interfaces「CLI」「Python API」 |
| 初回の設定適用の手順と欄。断ったときと途中で失敗したときに何が残るか | なし | CP-1 の初回の設定適用、setup-0、setup-1.1、setup-1.2 |
| 普段の使い方。global は run の後も最後の依頼元の管理形のまま残り、手で使う agy にも効く | 「設定層の根拠と限定cohort（§6）」の節（proof・期限・論理 template・`permission_root`・全コマンドの拒否・アカウント・一時保全・pool）。今も正しい記述（token 使用量、admin 候補の不存在と子の自動更新の無効を毎 run 確かめ、固定の project で起動すること、workspace が cwd・lock・差分・会話の単位であること）は残す | CP-1 の普段の使い方、ADR の consequences、葉 CP の「毎 run 残す照合」 |
| 許可コマンドの一覧（1.）と、それぞれの形。対象にできない path | 「許可テンプレート」の節（`permissions.expected_rules` は消えた） | CP-1 の一覧、managed-2、葉 CP の「読み取り専用コマンドの許可」 |
| 設定を元に戻す方法 | なし | CP-1 の元に戻す方法、CP-6 |
| 版が上がって止まったときの再確認。受理版の定数は `output_contract.py` の `CONTRACT_VERSION` | 「会話・並列・成果」の版確認の段落から、モデルと実測の記述と「現版5UC完了は別途実機検証する」を外す。版照会の標準出力と標準エラーは先頭・末尾の空白を除いて判定すると書く | CP-1 の再確認、CP-7、`version.py` |
| 記録は、新しい一時 file（0600）からの置換で書く | 「会話・並列・成果」の、`os.open` で作り既存の mode を直すという記述を置換の説明に替える。「成果の採用判断は…」の段落は担当文書への案内を残し、撤去した adoption API と支持 cohort の文を外す | `atomic_record_write.py`・`runtime.py` |

### 3.2 2つ以上の文書に書く（README に全部、ほかには役割の判断に要る分だけ）

「担当」は `.ai/agents/agy-delegate.md`、「SKILL」は `.ai/skills/agy-delegate/SKILL.md`。

| 書く文書 | 書くこと | 消す・改める今の記述 | 出所 |
|---|---|---|---|
| README・担当 | 依頼元の制限と案内。依頼元と distro に使える文字 | 担当の「実行前と権限境界」の「実在 workspace」は linked worktree の root に替える。実行ファイルと cwd の確認は残す | CP-2、managed-1 |
| README・担当・SKILL | 書かせられない場所: 一覧 E（README・担当）と G（3つとも）、根拠、素案を書かせる場所、G で閉じない経路 | SKILL の、書込許可は workspace 全体で corpus だけを除くという文と、担当の「設定は…を必要とする」から始まる許可の説明を、今の管理形に替える。担当の UC-3 は素案の置き場を明記し、呼出元の採用手順を残す | CP-3、葉 CP の「実行面 E」「指示文 G」 |
| README・担当 | コマンドを実行したかは、agy の応答でしか分からない | なし | CP-4 |
| README・担当 | 標準ライブラリと同名の file などの残り経路 | なし | CP-5 |
| README・担当 | 複数の依頼は1件ずつ。lock は待たない。同時実行は #891。依頼を渡す agy の起動前に止まった run の後は、同じ会話 ID で依頼し直せる | README の「会話・並列・成果」の `--max-concurrency`・待機の上限・`workspace_lock_timeout`・別 workspace の並列を外し、API の `run_parallel` を `run_in_order` に替える。複数 `--prompt`、`--conversation` との併用の拒否、入力順の JSON 行、stale lock を自動で消さないことは残す。会話記録を失敗へ更新する説明も、依頼を渡す起動の段階に入った場合に合わせる。担当の「継続・並列・画像」の2つ目の段落と UC-1・UC-4 の「有限並列」を順次実行に替える | CP-8 の並列と lock、葉 CP の I10、`cli.py`・`workspace_batch.py`・`records.py` |

### 3.3 README のほかの文書で直すこと

| 文書 | すること | 出所 |
|---|---|---|
| 担当 | 「現在の利用制約（運用状態の正本）」の本文の全部（1.3.3 の実測、全層の未確認、「子プロセス未起動で停止する」、解禁の条件）を、今の支持範囲に書き換える。見出しの言葉は残す | CP-8 の「現在の利用制約」 |
| 担当 | 許可は `run` が依頼元ごとの管理形に切り替えることと、`setup` は主文脈だけが使うことを書く。「実行前と権限境界」の全層と合成規則の特定・手動適用・deny／ask／allow の優先順位を、今の管理形と検査の説明に替える。「起動契約」の両例から `--settings` を外し、`inspect` の引数を `--workspace` と `--executable` にする。`run` の例には `--caller-state ready` を入れ、実行は呼出元が起動可能と確認した場合に限ると分かるようにする | CP-8 の権限境界・設定・「担当は setup を使わない」、葉 CP の interfaces「CLI」、`cli.py` |
| 担当 | 「返却」の未確認事項を、実際に確認できなかった点と今の残余リスクの報告に改める。「#607 の撤去前には…引き渡す」の文は全体を外す | VD の U5 (2)（撤去は 2026-11-29 に済み） |
| SKILL | 渡す入力から「適用設定の根拠」を外し、workspace を linked worktree の root にする。「設定検査は…設定を変更しない」は、検査は必須で、`inspect` は読み取りだけ、`run` は global の permissions を必要に応じて切り替えると書き換える。「根拠と引渡し条件は rationale」を ADR への参照に、done の「設定合成未確認」を今の残余リスクに改める | CP-9 の SKILL、`settings_inspection.py`・`managed_switch.py` |
| `.claude`・`.codex` の agents と、`.claude`・`.agents` の skills の入口4件 | 今の記述に食い違いは見つからなかった。共通本文を書き換えた後に読み直し、ずれた所だけ直す | CP-9 の入口 |
| `docs/methods/agy-runtime-cohort-628.md` | 短い本文にし、旧本文を `.ai/rationale/agy-runtime-cohort-628.md` へ移す | CP-10 の cohort-628 |
| `docs/methods/agy-runtime-evidence-628.md` | 冒頭に1行足す。7行目が末尾の表を「現在の支持範囲」と呼ぶので、それも #628 の時点のことだと分かる文にする | CP-10 の evidence-628 |
| `.ai/rationale/agy-delegate.md` | 3.1〜3.4 で消す記述のうち、経緯（決定の理由・却下案・過去の実測）を移す。移し方は `.ai/rationale/README.md` の3つの規律 | CP-11 |
| `agy_delegate/managed_surfaces.py` の docstring | G の一覧を写す文書に SKILL を足す（定数は変えない） | CP-3 |
| `.ai/guidance/common.md`・`.claude/rules/05-skills-agents.md` とその写し | common の「正本・実装規約」の agy の項と、rules の「サブエージェント（外部委譲）」の `agy-delegate` の項に、依頼元の実行面とエージェントへの指示文にも書けない旨を1文ずつ足す。`python3 -m guidance_sync render` で `AGENTS.md`・`.github/copilot-instructions.md` を作り直す。`.claude/hooks/governance-directives.md` は `synced-from` の値だけを更新する | 決定-1、`managed_surfaces.py`、`tests/unit/test_governance_sync.py` |
| `karte/README.md` | 「`ingest-reviewer` / `decide` / `activate`」の節にある、旧 MCP bridge を前提とした agy の記述（353〜354行）を書き換える。この連携の `agy` は `python3 -m agy_delegate` からだけ起動する子プロセスで、管理形が許す読み取り専用コマンドは `Get-ChildItem` と `Select-String` だけと書く。code と gate で確かめられる事実だけにし、agy が許可の外の操作を実際に拒むかなど、実機でしか分からないことは書かない。Codex gate が MCP ツール一般を検査しない説明は独立した文で残す | 決定-2、`FBK-20261228-agyの古い記述は別の道具の文書でも同じprで直す`、`agy_delegate/managed_commands.py`・`process.py`・`version.py`、`.claude/hooks/agent-command-gate.sh`・`.codex/hooks/agent-command-gate.sh` の `agy-delegate` 分岐 |

### 3.4 `.ai/troubleshooting/agy-delegate.md` に、理由ごとの回復を置く（CP-9 の troubleshooting）

冒頭の「事前検査の失敗は agy 未起動」は、依頼を渡す起動と版照会を区別する書き方に替える。「設定欠落・競合はオーナーが手で修正する」の文と、層別の理由や `settings_permission_merge_unverified`・`launch_environment_unverified` を列挙する文は、文ごと理由別の回復に替える。`inspect` の合格や合成試験の成功だけで実機の起動を許可しないという注意は残す。最後の2段落（#607 への引渡しと r4 の成績）は消す（経緯の移し方は 3.3 の `.ai/rationale/agy-delegate.md` の行）。D0・診断記録・rollback の記述は今も正しい。

回復が出所にある理由:

| 理由 | 出所 | 出所に無い原因と、その回復 |
|---|---|---|
| `agy_run_lock_busy` | 葉 CP の failure_behavior | なし |
| `workspace_lock_busy` | 葉 CP の failure_behavior | 同名の通常 file や symlink でも出る。主文脈が依頼元の `run` が無いことと、その項目の所有者・用途を確かめ、誤って置かれたものを保全して元の場所を空ける。symlink の先は触らない |
| `agy_process_still_running` | 葉 CP の failure_behavior | 手で動かしている同じ `agy.exe` でも、同じ名前の `agy` のプロセスで実行ファイルの path を読めない場合も出る。オーナーに Windows 側で確認を依頼し、終了を待つ。用途を確認できないプロセスは止めず、主文脈に報告する |
| `workspace_is_main_worktree`・`workspace_not_linked_worktree` | setup-1（出力の `guidance`） | なし |
| `workspace_missing` | setup-2、CP-2 | path の途中が通常 file で辿れない場合も、実在する linked worktree の root を渡す |
| `workspace_contains_other_worktree` | setup-2 | 内側の worktree の directory を消しても、Git の登録が残っていれば出る。登録も内側に無い linked worktree の root を渡す。残った登録を消すかは、主文脈がオーナーに確かめる |
| `permission_path_invalid` | managed-1、flow-6 | 相対 path、symlink や `..` を通る path、通常 file など directory でないものなら、実在する linked worktree の root を、symlink や `..` を含まない絶対 path で渡す |
| `workspace_path_unstable_on_windows` | managed-1 | なし |
| `worktree_metadata_unreadable` | managed-3 | 正常な submodule の root でも、`.git` が file で、指す先に `commondir` が無ければ出る。submodule の管理 file はそのままにし、依頼元にできる linked worktree の root を渡す |
| `agy_run_lock_unavailable` | lock、managed-3 | passwd が返す home が相対 path か `..` を含む場合は、利用者情報を直す。置き場の途中が通常の directory でない場合や、`run.lock` が symlink・directory などで開けない場合は、主文脈が利用者と実行中の処理を確認し、正規の置き場に戻す。既存の lock は自動で消さない。置き場を直しても排他を取得できなければ、利用中のファイルシステムで排他を使えるか管理者に確認する |
| `executable_unavailable` | flow-6、setup-3 | file が無い、通常 file でない、実行権限が無い場合は、実行できる正規の `agy.exe` を渡す。正規のインストールに問題があればオーナーが直す |
| `settings_executable_layout_unsupported`・`settings_executable_symlink_unsupported` | setup-3 | なし |
| `settings_executable_unreadable`・`settings_executable_not_regular` | setup-3、flow-6 | 事前検査の後に消えたり別の種別に入れ替わったりした場合は、更新や移動が終わってから、通常 file の正規の実行ファイルを渡す |
| `settings_executable_alias_unresolvable`・`settings_executable_alias_changed` | setup-3 | 配置検査まで symlink が残り、切れているか解決する間に変わった場合。更新の終了を待って実行ファイルの実体を渡す。通常の `~/.local/bin/agy` はその前の検査で解決する |
| `settings_executable_home_unavailable` | managed-3、setup-3 | なし |
| `settings_profile_layout_unsupported` | setup-3 | 利用者 directory が `Users` の直下にない場合は、path の指定だけでは直らない。オーナーに対応する Windows プロファイルで利用できるか確認を依頼する |
| `settings_global_unreadable_or_invalid` | setup-4 | `run`・`inspect` で、読める JSON object の `permissions` が無いか object でないだけなら、file は手で直さず、主文脈が `setup backup`・`setup apply` を行う。他の適用条件を満たせばこれで足りる |
| `settings_global_credits_not_disabled` | setup-5 | なし |
| `settings_backup_inside_git_worktree` | setup-6 | なし |
| `settings_backup_exists` | setup-7 | なし |
| `settings_backup_unreadable`・`settings_backup_sha256_mismatch` | setup-8 | なし |
| `settings_global_differs_from_backup` | setup-9 | なし |
| `settings_backup_unwritable`・`settings_baseline_unwritable` | setup-10、managed-3 | なし |
| `settings_baseline_missing` | setup-10、managed-3 | 初回の適用前なら保全から設定適用まで行う。baseline を他の処理が読み取り中に変えた場合は、その処理の終了を待ってから確かめ直す |
| `settings_project_permissions_present`・`settings_shared_permissions_present`・`settings_project_layer_unreadable_or_invalid`・`settings_shared_layer_unreadable_or_invalid` | setup-11 | なし |
| `settings_project_layer_changed`・`settings_shared_layer_changed` | setup-13、読めなくなった場合は setup-11 | なし |
| `settings_global_other_members_changed` | setup-13 | なし |
| `settings_global_write_unverified` | setup-13、読めなくなった場合は setup-4、依頼元の条件は CP-2・managed-1 | 書き直した設定が同じ依頼元の管理形に分類できない場合は、`inspect` の理由で設定と依頼元を確かめる。`setup apply` の最後の確認で理由がこれだけなら、設定の読み直しと分類が別の中身を見た可能性もあるので、並行の書き手を止めて確認する |
| `settings_global_write_failed` | `setup apply` は setup-12、`run` は flow-1。設定を読めない場合は setup-4 | `run` でも依頼元の Windows 表記を作れないか、設定を JSON に書き出せない場合がある。distro と path は managed-1、深すぎる入れ子などは setup-12 の設定を直す手順に従う。distro や依頼元を直したら `run` で依頼し直す |
| `settings_global_changed_during_run` | flow-2 | 設定を読み直せないか、同じ bytes でも依頼元の条件が変わって管理形と判定できなくなった場合は、併記された理由に従う |
| `executable_identity_mismatch` | flow-3、setup-3 | WSL 側と Windows 側の SHA-256 が更新の終了後も一致しなければ、両方が同じ正規のインストールを見ているか確かめる。版照会の後に読み取れなくなった場合は `executable_identity_unverified` の回復に従う |
| `executable_identity_unverified` | flow-4（原因）、setup-3（symlink）、managed-3（home） | 読めなければ、読み取り権限を直す。解決に失敗したら、file と途中の directory の在否も確かめる。256 MiB を超えたら、渡した file が正規の `agy.exe` かを確かめる。正規の file でも超えるなら、ラッパーの上限（`cohort_executable.py` と `windows_binding.ps1`）を変えるまで使えないので、オーナーに報告する。読む間に変わった場合は、更新や置換の終了を待って依頼し直す |
| `agy_version_unverified_or_mismatch` | flow-5（時間切れ）、CP-7（版の違い）、setup-3（実行ファイルの指定） | 版照会の起動失敗なら、正規の file の在否と実行権限、WSL から Windows の実行ファイルを起動できる環境かを確かめる。終了コードが 0 でないか標準エラーに空白以外が出る場合は、オーナーに Windows 側のインストールを確認し、異常があれば修復してもらう。直した後はラッパーで依頼し直す。この理由だけで原因を見分けられなければ、確認できたことを主文脈へ報告する |
| `windows_binding_unverified` | flow-5（時間切れ）、UT-TD-607-flow の 7. の WU-607-st（診断） | 下の表に従う |

`windows_binding_unverified` は、主文脈が、flow の項にあるコマンドで補助スクリプト（`windows_binding.ps1`）を直接起動し、その応答で原因を絞る。troubleshooting には、コマンドも書く。実際の依頼元と実行ファイルを渡し、子環境はラッパーとそろえる（既存の他の `WSLENV` 項目も保つ）。この診断は agy を起動せず、設定も lock も書かない。失敗応答の `phase` は処理の段階で、同じ段階にいくつかの原因がある。

| 応答の目印 | 原因と回復 |
|---|---|
| 応答が無い、JSON を読めない、終了コードが 0 以外、標準エラーに空白以外が出る、応答が 64 KiB を超える | 時間切れは flow-5。PowerShell を固定の置き場から起動できる WSL 環境か、補助スクリプトと依頼元を辿れるか、`WSL_DISTRO_NAME` と path から Windows 表記を作れるかを確かめる。失敗の JSON があれば段階を読む。正しい版のスクリプトから UTF-8 の決まった形の応答を得られなければ、主文脈に報告する |
| `load_helpers`、`read_request`、`parse_request`、`validate_request` | `load_helpers` は同じ版の `windows_snapshot.ps1` の配置と読み取りを確かめる。他の3段階は診断コマンドの1行の JSON（8192文字以内）と、`nonce`（小文字16進32桁）・`native_executable`・`native_workspace` の3欄を確かめる。後ろ2欄は文字列で、依頼元の表記は flow のコマンドに合わせる |
| `bind_windows_identity` | `CommandNotFoundException` なら、Windows の `PATH` に正規の `agy.exe` の directory を足す。見つかっても、`PATH` で最初に当たる `agy.exe` と、渡した実行ファイルの Windows 表記の両方が `%LOCALAPPDATA%\agy\bin\agy.exe` と同じでなければ失敗する（大文字小文字も比べる）。違う方をこの配置にそろえる。子への `AGY_CLI_DISABLE_AUTO_UPDATE=true` の引き継ぎも確かめる。実行ファイルや途中の junction・symlink、読み取り権限、256 MiB の上限は `executable_identity_unverified` の回復に従う。利用者や設定の置き場を決められない場合は、Windows の利用者情報と `USERPROFILE`・`LOCALAPPDATA` をオーナーに確認してもらう |
| `first_global`・`first_project`・`first_shared`、`second_global`・`second_project`・`second_shared` | 名前の層が普通の file か、途中に junction や symlink が無いか、1 MiB 以下で読めてアクセス権と所有者を調べられるかを確かめる。直し方は global は setup-4、ほかの層は setup-11。ほかのプログラムが書込で開いていて読めなければ、それを終える。`second_shared` は、2回の読み取りでどれかの層の有無・内容・アクセス権・所有者が変わった場合にも出るので、3層を変える処理の終了を待つ |
| `verify_windows_binding` | 実行ファイルの読み直しの失敗や変更は、読み取り権限を確かめ、更新や置換が終わってから再確認する。`%ProgramData%` や管理設定を辿れない、junction などがある、環境変数を列挙できない場合は、その環境の管理者に配置と権限を確認してもらう。管理設定を動かす前は次の行に従う |
| `ok=true` で `admin_gateway_candidate_absent=false` または `gateway_environment_present=true` | `%ProgramData%\Antigravity\admin_settings.json` があるか、`AGY_LLM_GATEWAY_` で始まる環境変数がある。ラッパーの検査を保ち、消す前に誰が何のために置いたかを確かめる。組織の管理設定はそのままにし、この環境では使えないとオーナーに報告する。個人設定でも、オーナーが不要と確認してから見直す |
| `ok=true` で `files.global.exists=false`、またはほかの欄が検査に合わない | Windows 側で global が見つからなければ、同じ利用者の設定の置き場を確認し、setup-4 に従う。その他は、正しい版のスクリプトに渡した `nonce` と返り値の形式が合うかを確認し、食い違いを主文脈へ報告する。値の検査は `windows_binding_values.py`・`cohort_schema.py` にある |
| `check_running_processes`、または上の確認で絞れない失敗 | Windows のプロセスを列挙できる環境かを確認する。この段階には、プロセスの path の解決や最後の応答を作る処理も含まれる。原因が分からなければ `phase` と `failure_type` が得られた範囲で主文脈に報告する。設定や環境変数の値は添えない |

どの引き継ぎにも回復が無い理由（今の code が返しうる理由を code から数えて足した。`agy_prompt_launches` が 0 なら、依頼を渡す agy は起動していない）:

| 理由 | 出るとき | 回復 |
|---|---|---|
| `settings_global_ask_present`・`settings_global_allow_too_broad`・`settings_global_command_not_read_only`・`settings_global_corpus_deny_missing`・`settings_global_execution_deny_missing`・`settings_global_instruction_deny_missing`・`settings_global_unrecognized` | global の許可が、どの依頼元の管理形でもない。agy の画面で変えた、設定を元に戻した、前の依頼元の跡に worktree でない directory が在る、E・G・許可コマンドの定数が違う版のラッパーが書いた、など。最後の理由は `WSL_DISTRO_NAME` が無いか変わったときも | 変わった理由を確かめ、主文脈が保全と適用をやり直す。環境変数なら、それを直して依頼し直す。定数を変えた PR の後は、版の違う worktree を交互に使うと互いに止まる |
| `caller_stopped`・`caller_state_unverified` | 呼出元が停止中か、状態を渡していない | 停止の理由が解けてから `ready` で依頼する。別の経路で迂回しない |
| `print_timeout_invalid`・`prompt_empty`・`brain_unavailable` | 秒数が 1〜3600 の整数でない、依頼が空、`--images` を付けて、在る directory を `--brain` に渡していない | 引数を直す（`brain_unavailable` の path の原因は flow-6） |
| `record_path_symlink` | 依頼元の `tmp` か `tmp/agy` が symlink | 普通の directory に戻す |
| `execution_io_error` | 固定の名前の無い失敗（依頼元の `tmp/agy` の権限か空き容量、起動に渡せない文字か長すぎる依頼、壊れた会話記録） | 原因を除く。起動していれば、`workspace_changes` で残った変更を見てから依頼し直す |
| `workspace_snapshot_incomplete` | 依頼元に、読めない file か深すぎる directory があるか、読む間に変わった | 権限を直すか、並行の書き手を止める。起動した後なら、変更の一覧は不完全 |
| `conversation_id_invalid`・`conversation_previous_failure`・`conversation_record_*`・`conversation_workspace_mismatch` | 渡した会話を継続できない（最初の理由は、agy の応答の ID が正しくないときも） | 新しい会話で依頼する。記録を手で直さない。`conversation_record_unconfirmed` だけは、前の run の確定の直前なら、少し後に通る |
| `conversation_return_mismatch`・`conversation_id_reused` | agy が別の会話の ID を返した | 成果を採らず、新しい会話で依頼する |
| `brain_invalid`・`image_path_escape`・`image_symlink_or_nonfile`・`image_source_replaced`・`image_baseline_unavailable`・`image_missing` | 画像の保存先が symlink か入れ替わった、過去の成果と区別できない、画像が無い | symlink でない `--brain` を渡し、新しい会話で依頼する。ほかの会話の画像で補わない |
| `print_timeout`・`process_timeout` | 時間切れ。後者は、ラッパーが外側から打ち切った | `--print-timeout` を延ばすか、依頼を分ける。残った agy で、次の run が `agy_process_still_running` になりうる |
| `d0_denied_actions` | 許可の外の操作を agy が拒んだ | 許可を広げず、同じ依頼を再試行しない。拒否を報告する |
| `json_invalid`・`field_invalid:<欄>`・`unknown_output_fields` | 出力の形が、受理版の契約と違う | 続くなら、再確認の手順で形を確かめる |
| `agy_error_present`・`status_not_success`・`nonzero_exit`・`no_output`・`stderr_error`・`stderr_unrecognized` | agy が失敗を返した（ログイン、クォータなど） | 実行記録の `error` と `stderr_length` を見て、原因を除く。自動で再試行しない |
| `result_unconfirmed`・`conversation_continuation_in_progress` | 記録の中だけに出る。run が確定の前に終わった | その run を成功として扱わず、新しい会話で依頼する |

### 3.5 2b が変えてはいけないもの

- `tests/unit/test_governance_sync.py` が、担当の共通本文に「agy に一律の書込禁止は課さない」「corpus への直接編集」「現在の利用制約（運用状態の正本）」があることを求める。この見出しは README と SKILL のリンク先でもある。
- UC の種別は `.ai/skills/issue-pipeline/SKILL.md` が名指しする。UC-7 は名前を残し、中身を1件ずつの実行に改める。工程ロールと Codex 経路の有効化条件は変えない（CP の oos）。
- `.ai/guidance/common.md`・`.claude/rules`・`.claude/hooks` は、3.3 の決定-1 の行に書いた所（写しを含む）だけを変え、ほかは変えない（CP の oos）。`karte/README.md` は、決定-2 の行に書いた所だけを変える。ルート CP の file と code の定数は変えず、文書を合わせる。

## 4. 選んだ読み

細部を作り手が決めてよいことは FBK-20261208-ロック待ちの細部は実装で決める による。

- R1: 一覧は目印で見つけ、目印には定数の完全名を入れる。見出しは読みやすさで変わる。完全名なら、別の一覧と取り違えず、後で読む人も正本へ行ける。
- R2: 目印の間に説明を許さない。許すと、囲み忘れた余分な名前や、取り消し線を付けた名前を見逃す。
- R3: E は README と担当、G は SKILL にも置き、許可コマンドは README だけに置く。CP-3 と CP-12 が名指しする文書で、同じ試験で足りる。
- R4: `implementation_missing` は、目印が1つも無いときだけ。書いた一覧の間違いを、未実装と区別する。
- 固定しないこと: 目印の外に、同じ一覧の写しがもう1つあること（2b は書かない。審査が読む）。

## 5. 2a の結果（Python 3.12.3）

- Red: 3試験（文書ごとの部分ケースは6つ）が、すべて `implementation_missing: 文書に一覧の目印が無い` だけで失敗する。既存の試験は変わらない（`discover -s tests/agy_delegate` は236件で失敗はこの3件だけ、`discover tests` は3639件が OK）。
- 見本の文書（`tmp/` に置き、commit しない）: 書き方を変えた7つ（箇条書き、1行、`*` と字下げと空行、表、逆順、CRLF、目印の空白）で、3試験がすべて通る。
- 壊した見本29個は、どれも狙った一覧の試験が失敗し、ERROR は無い。内訳は、目印の不備（無い、名前違い、片方だけ、逆、2つ、文章の中の例）、中身の違い（空、足りない、余分、重複、足りない分を重複で埋める、大文字小文字、末尾の `/`）、囲み方（囲まない名前、取り消し線、注釈の中、説明の文、閉じない囲み）、取り違え（E と G が逆、次の一覧まで含む、見出しの下だけ正しい）、1つの文書だけの違い。文書を変えずに定数へ1件足すか除いても失敗する。
- Python 3.10 での専用 discover は主文脈が行う（UT-TD-607-managed の 9.）。足した3試験は環境の前提を確かめないので、3.10 でも同じ結果になる見込み。
