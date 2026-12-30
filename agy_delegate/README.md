# agy_delegate

agy に作業を依頼する Python ラッパーです。Python の標準ライブラリだけを使います。依頼のたびに設定と実行環境を調べ、条件に合わなければ依頼を渡す agy を起動せずに理由を返します。

- 呼び出し方は [SKILL](../.ai/skills/agy-delegate/SKILL.md)、結果の判定と採用は [担当の共通本文](../.ai/agents/agy-delegate.md) を参照してください。
- 現在の運用状態は [担当の現在の利用制約](../.ai/agents/agy-delegate.md#現在の利用制約運用状態の正本)、停止理由ごとの回復は [回復手順](../.ai/troubleshooting/agy-delegate.md) を参照してください。
- 設計判断は [ADR-20261205](adr/ADR-20261205-agy常用化のため安全設計を7点見直す.toml)、旧手順と実測の経緯は [移行記録](../.ai/rationale/agy-delegate.md) にあります。

## 依頼元にできる場所

「依頼元」は、`--workspace` に渡す linked worktree の root です。依頼を渡す子プロセスの cwd、依頼元ごとの lock、差分の観測、会話の保存は、すべてこの root を単位にします。

| 条件 | 満たさないとき |
|---|---|
| linked worktree の root である | 本体の作業ツリーの root なら `workspace_is_main_worktree`、linked worktree の root でなければ `workspace_not_linked_worktree` と案内を返します。agy を起動せずに止まります。`git worktree add` で worktree を作り、その root を [依頼元に指定して](#普段の使い方) 依頼し直してください。 |
| 内側に別の登録済み worktree がない | `workspace_contains_other_worktree` で止まります。内側のディレクトリを消しても Git に登録が残っていれば該当します。 |
| 実在するディレクトリの絶対パスである | symlink や `..` を通るパスは使えません。 |
| パスが許可された文字だけで成り立つ | 使えるのは ASCII 英数字、半角空白、`/`、`_`、`.`、`:`、`-`、ひらがな、カタカナ、CJK 統合漢字（拡張 A を含む）です。引用符、タブ、括弧、`%` などは使えません。 |
| パスの各要素が点・半角空白で終わらない | Windows では要素の末尾の点や半角空白が落ち、別の場所を指す場合があります。条件に合うパスに worktree を作ってください。 |
| `WSL_DISTRO_NAME` から native 表記を作れる | distro 名は空でなく、ASCII 英数字、`_`、`.`、`-` だけを使えます。末尾の点は不可です。 |

## 初回の設定適用

主文脈が `setup` を実行します。`agy-delegate` 担当の command gate が許すラッパー操作は `inspect` と `run` です。

1. `setup backup` で、変更前の global の内容をそのまま保全します。
2. 報告の `backup_path`・`sha256`・`created_utc` を、Issue #607 のコメントに記録します。適用をやり直すときも同じ Issue に記録します。[設定を元に戻す](#設定を元に戻す) ときに、この記録から保全物を決めます。記録に載せるパスの利用者名は `<linux-user>` に置き換えます。
3. `setup apply` に、最初に依頼する worktree の root を `--workspace` で渡します。`--backup` と `--backup-sha256` には JSON から読んだ元の `backup_path` と `sha256` を渡します。コマンドの形は [CLI](#cli) を参照してください。
4. `setup apply` の報告の `reasons`・`applied_utc`・`settings_sha256_before`・`settings_sha256_after` を、失敗した回も含めて同じ Issue に記録します。失敗したら、理由ごとの [回復手順](../.ai/troubleshooting/agy-delegate.md) に従ってください。

`setup apply` は run lock を取って、保全物の SHA-256 が引数と現在の global の両方に一致することを確かめます。
global は JSON オブジェクトで、`useG1Credits` は省略か `false` が条件です。project と shared は、ファイルが存在しないか、空でない許可設定を含まない JSON オブジェクトであることが条件です。
照合した内容から baseline を書き、各層と保全物を再確認します。その後、global の `permissions` だけを依頼元の管理形に置き換え、読み直します。ほかのメンバーの値はそのままです。

| 報告 | 欄 | 内容 |
|---|---|---|
| 両方 | `reasons` | 停止理由の一覧。成功時は空。 |
| backup | `backup_path`、`sha256`、`created_utc` | 保全物の絶対パス、保全した内容の SHA-256、作成時刻。 |
| apply | `guidance` | 依頼元に関する案内。該当する案内がなければ空。 |
| apply | `applied_utc` | 最後の照合が済んだ時刻。成功時のみ。 |
| apply | `settings_sha256_before`、`settings_sha256_after` | 適用前の global の SHA-256（保全物と同じ値）と、書込後に読み直して得た値。失敗時の後者は、失敗後に観測できた時点の値。 |
| apply | `baseline` | 書いた baseline の内容。 |

時刻は UTC の ISO 8601 です。得られなかった値は `null` です。両操作とも子プロセスを起動しません。

- `backup` が失敗すると、保全物の欄はすべて `null` です。既存ファイルはそのままで、作成中に書込に失敗した保全物は削除します。`settings_backup_unwritable` の場合は、作成済みのディレクトリが残ることがあります。保全先かその祖先に `.git` がある場合は、何も書かずに止まります。
- `apply` が baseline を書く前に止まると、理由と案内以外は `null` です。global と baseline は変わりません。run lock の取得を試みた場合は、置き場と空の `run.lock` ができていることがあります。
- baseline を書いた後で失敗した場合は、`baseline` と `settings_sha256_before` が報告に残ります。書いた baseline はそのままです。書く直前の再照合か、global の置換で止まった場合、`setup apply` は global を書き換えていません。置換後の検査で止まった場合は、書き換えた設定が残ります。次の `apply` は最初から検査します。

baseline は、global の `permissions` 以外の値の指紋と、project・shared の有無と内容の SHA-256 を記録したものです。
global の指紋では `useG1Credits: false` と省略を同じものとして扱います。`run` は毎回、設定を baseline と照合します。

| 用途 | 置き場 |
|---|---|
| global | `<Windows の利用者ディレクトリ>/.gemini/antigravity-cli/settings.json` |
| project | `<Windows の利用者ディレクトリ>/.gemini/config/projects/default-cli-project.json` |
| shared | `<Windows の利用者ディレクトリ>/.gemini/config/config.json` |
| 保全物 | `~/.local/share/agy-delegate/backup/settings-<UTC の日時>Z.json` |
| baseline | `~/.local/state/agy-delegate/managed/v1/baseline.json` |
| run lock | `~/.local/state/agy-delegate/managed/v1/run.lock` |

Windows の利用者ディレクトリは実行ファイルの配置から決まります。保全物・baseline・run lock の `~` は、実行 UID に対して passwd が返す Linux のホームです。保全物と baseline はモード `0600`、専用の置き場は `0700` です。

## 普段の使い方

初回の設定適用が済んだら、主文脈が `agy-delegate` に依頼します。依頼ごとの設定準備は不要です。

担当が `--workspace` に渡す依頼元は、次のように決まります。担当は自分の判断で別の worktree を選びません。

- 呼出元が依頼元を指定したら、その root を渡します。
- 指定がなければ、担当は自分のセッションの worktree の root を渡します。

本体の作業ツリーのセッションから依頼するときは、主文脈が `git worktree add` で worktree を作り、その root を依頼元に指定します。指定せずに依頼して止まったときも、同じセッションからこの形で依頼し直せます。依頼元が別の worktree でも、担当は自分のセッションのリポジトリの root でラッパーを起動します（[CLI](#cli)）。

時刻の経過、`agy_delegate` のコードの変更、worktree の追加だけでは止まりません。例外は、許可の規則に入る定数（実行面・指示文・許可コマンド）が変わったときです。ラッパーは、定数の違う版が書いた global を管理形と認めずに止まります。定数の違う worktree のラッパーを交互に使うと、互いに止まります。使う worktree を同じ版にそろえてから、[保全と適用](#初回の設定適用) をやり直してください。そろえずにやり直すと、もう一方の版が止まります。

`run` は、現在の global がいずれかの依頼元の管理形で、baseline とも一致するとき、`permissions` を今回の依頼元の管理形に切り替えます。すでにその管理形なら書き込みません。

| 規則 | 管理形の内容 |
|---|---|
| `allow` | 依頼元への `read_file` と `write_file`、[読み取り専用コマンドの規則](#許可する読み取り専用コマンド) 2つ。 |
| `ask` | 空。 |
| `deny` | 依頼元の corpus（`doc-system-v2/nodes`）と、[実行面・指示文](#書かせられない場所) への `write_file`。 |

規則は `allow`・`ask`・`deny` の群ごとに集合として比べます。空の群の省略は空として扱います。

**`run` の後も、global は最後に切り替えた依頼元の管理形のまま残り、手で使う agy にも効きます。** agy の画面で許可を変えて管理形から外れると、次の `run` は停止します。

毎回、次の条件を確かめます。

- 実行ファイルが正規の場所にあり、Windows の `PATH` で見つかる `agy.exe` と同じ実体を指すこと。実行ファイルの SHA-256 を Windows 側と WSL 側で比べます。
- Windows 側の `%ProgramData%/Antigravity/admin_settings.json` がなく、`AGY_LLM_GATEWAY_` で始まる環境変数がないこと。子プロセス用の `AGY_CLI_DISABLE_AUTO_UPDATE=true` が Windows 側に渡ること。
- global・project・shared の3層が baseline と合うこと。Windows 側では各層の有無、内容、アクセス権、所有者を読み、その読み取りの間に変化がないことも確かめます。
- 同じ `agy.exe` のプロセスが残っていないこと。実行ファイルのパスを確認できない同名のプロセスがあっても停止します。
- 固定の project `default-cli-project` で版を照会し、[受理版](#実測出力契約) と合うこと。版照会後に実行ファイルと設定を再確認します。依頼も同じ project で起動し、JSON 出力と有限の時間制限を指定します。

native 表記は WSL のパスを変換した値です。Windows 側の子プロセスの実際の cwd は観測していません。

## CLI

```text
python3 -m agy_delegate inspect --workspace <依頼元> --executable <agy>
python3 -m agy_delegate run --workspace <依頼元> --executable <agy> --prompt <依頼文> --print-timeout <秒> --caller-state ready
python3 -m agy_delegate setup backup --executable <agy>
python3 -m agy_delegate setup apply --executable <agy> --workspace <依頼元> --backup <backup_path> --backup-sha256 <sha256>
```

リポジトリの root を cwd にして起動します。動くのは、cwd の作業ツリーにあるラッパーです。`--workspace` に別の worktree を渡しても、そこにあるラッパーには替わりません。担当の gate は、セッションのリポジトリの root と違う cwd を拒否します。

`<agy>` には、Windows の利用者ディレクトリ（`Users/<windows-user>`）の `AppData/Local/agy/bin/agy.exe` の実体か、それを指す `~/.local/bin/agy` を渡します。パスや依頼文は引数配列か安全な引用で渡してください。ラッパーはシェルを介さずに agy を起動します。

| 操作 | 終了コード 0 | 終了コード 1 |
|---|---|---|
| `run` | 全件が `success_candidate`。担当が成果を確認して完了を判断します。 | 1件以上が停止または失敗。 |
| `inspect` | `classification` が `managed`。 | `classification` が `invalid`。 |
| `setup backup`・`setup apply` | `reasons` が空。報告の欄は [初回の設定適用](#初回の設定適用) を参照。 | `reasons` に停止理由がある。 |

引数の誤り（引数の不足、未知の引数、整数でない秒数など）は終了コード 2 で、JSON の報告は出ません。秒数の範囲や path の検査で止まった場合は、理由を付けて 1 を返します。

報告は stdout の1件1行の JSON として読んでください。stdout の符号化で元のまま伝わらない文字が1つでもあれば、その行全体を ASCII の JSON エスケープで出力します。JSON として読むと元の値に戻ります。`--help` は、stdout で表せない文字がある場合、その文字をエスケープして表示します。stdout が閉じていれば報告行は出ません。出力の書き込みに失敗した場合も終了コードは非 0 です。

### inspect の報告

`inspect` は何も書かず、lock も取らず、子プロセスも起動しません。実行ファイルの配置から設定の場所を決め、依頼元・global の分類・baseline を調べます。`managed` は指定した依頼元が条件を満たし、現在の global がいずれかの依頼元の管理形で、baseline と合うという意味です。Windows 側の照合、版の確認、ログインの確認は `inspect` の範囲外です。

| 欄 | 内容 |
|---|---|
| `classification`、`reasons`、`guidance` | `managed` または `invalid`、停止理由、依頼元に関する案内。 |
| `settings_sha256` | 現在の global の内容の SHA-256。取得できなければ `null`。 |
| `write_root_sha256` | 現在の管理形が指す依頼元の WSL パスの SHA-256。管理形でなければ `null`。 |

### run の引数と報告

- `--caller-state ready|stopped` は必須です。呼出元が起動してよいと確認できたときだけ `ready` を渡してください。`stopped` は `caller_stopped` で止まります。
- `--prompt` には空でない依頼文を、`--print-timeout` には1〜3600の整数秒を渡します。この秒数に10秒を足しても agy が終わらなければ、ラッパーが打ち切ります。複数の `--prompt` は全件が終わってから、入力順に1行ずつ報告します。
- 継続には `--conversation <会話 ID>` を使います。
- 画像回収には `--images --brain <brain ディレクトリ>` を使います。`--brain` には、`<agy>` の実体がある Windows の利用者ディレクトリの `.gemini/antigravity-cli/brain` を、WSL のパス（例: `/mnt/c/Users/<windows-user>/.gemini/antigravity-cli/brain`）で渡します。渡すのは brain 自体で、その下にある会話 ID ごとのディレクトリではありません。この置き場は agy 1.4.8 で確かめたもので、版が変わると移ることがあります。返された会話 ID のディレクトリが brain の下に無ければ、置き場が移っていないかを確かめてください。
- 任意の agy フラグ、検査の省略、自動再試行はありません。

| 欄 | 内容 |
|---|---|
| `run_id`、`classification`、`reasons`、`guidance` | 実行 ID、結果の分類（`preflight_failed`・`success_candidate`・`failed`・`denied`）、理由、依頼元に関する案内。 |
| `agy_exit_code`、`agy_version`、`truncated`、`stderr_length` | agy の終了コード、確認した版、打ち切りの有無、標準エラーの長さ。 |
| `status`、`conversation_id` | stdout では `SUCCESS`・`ERROR` と形式に合う会話 ID を公開します。未知の status と不正な ID は伏せます。 |
| `response`、`error`、`denied_actions`、`artifacts` | 応答、エラー、拒否の詳細、回収した成果物のパス。stdout では伏せ、詳細はローカルの実行記録に置きます。 |
| `usage` | 検証済みの5項目のトークン使用量。`Result.usage` と実行記録に保持します。不正または未観測の場合は `null` で、使用量ゼロと区別します。 |
| `workspace_changes`、`workspace_change_limitations` | 依頼元の差分と観測の限界。 |
| `accepted_utc`、`lock_acquired_utc`、`finished_utc` | 受付時、run lock 取得時、実行記録を書く直前（記録しない場合は返却直前）の時刻。 |
| `agy_started_utc`、`agy_finished_utc` | 依頼を渡す起動の直前と終了直後の時刻。 |
| `agy_launches`、`agy_prompt_launches` | agy の起動を試みた回数。前者は版照会と依頼を渡す起動の合計、後者は依頼を渡す起動だけ。Windows の補助プロセスは含めません。 |
| `lock_attempts` | lock の取得の試行を順に記録。各要素は `lock`（`workspace` または `run`）、`blocking`（待つ試行か）、`acquired`（取れたか）。 |
| `settings_sha256_at_accept`、`settings_sha256_at_launch`、`settings_sha256_at_exit` | 受付時、依頼を渡す起動の直前・終了直後の global の内容の SHA-256。 |
| `write_root_sha256_at_accept`、`write_root_sha256_at_launch`、`write_root_sha256_at_exit` | 同じ3時点で管理形が指す依頼元の WSL パスの SHA-256。 |
| `wrapper_root_sha256` | ラッパーのパッケージディレクトリの実パスの SHA-256。 |

時刻は UTC の ISO 8601 で、得られなかった時刻や指紋は `null` です。**`agy_prompt_launches` が 0 なら、依頼を渡す agy は起動していません。** 版照会は行われている場合があります。

Python からは `agy_delegate.types.Request` を作り、`agy_delegate.runner.run(request)` または `agy_delegate.runner.run_in_order(requests)` を呼びます。戻り値は `Result` または入力順の `Result` のリストです。

## 書かせられない場所

下の一覧はすべて依頼元の root からの相対パスです。管理形はこれらと `doc-system-v2/nodes` への書き込みを拒否する規則を含みます。

### 実行面

<!-- BEGIN agy_delegate.managed_surfaces.EXECUTION_SURFACE_PATHS -->
`.git`、`.claude`、`.codex`、`.githooks`
`adr`、`agent_command_gate`、`agy_delegate`、`ai_layout`、`blocker_gate`、`branch_source`
`codex_hook_trust`、`codex_worktree_exec`、`draft_display`、`dsv2`、`feedback_ledger`、`gitgate`
`guidance_sync`、`harness_trace`、`issue_envelope`、`issue_start`、`karte`、`karte_notify`、`karte_stop_once`
<!-- END agy_delegate.managed_surfaces.EXECUTION_SURFACE_PATHS -->

実行面には、hook や gate の起動口から import や子プロセスの起動で到達する Python パッケージを含めます。
`.git` は Git の管理先を指し、`.claude` と `.codex` は hook・gate の設定やコードを持ちます。`.githooks` は Git の設定に応じて起動される hook を持ちます。

依頼元直下の `.mcp.json` は、プロジェクトの MCP サーバーを自動承認する設定がない環境では、利用者の承認を経て起動されるため一覧に含めません。
`.gitattributes` が指定するのは driver 名で、実行コマンドは Git の設定で定義されます。
`.gitignore` と `README.md` は hook や gate の起動口に当たりません。`.coveragerc` は coverage を明示して実行する際の設定です。

### エージェントへの指示文

<!-- BEGIN agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS -->
`CLAUDE.md`、`CLAUDE.local.md`、`AGENTS.md`、`AGENTS.override.md`、`.ai`、`.agents`、`.github`
<!-- END agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS -->

次のセッションやサブエージェントはこれらの指示を確認なしに読み込み、commit 前でも変更が効きます。
指示文の素案を依頼するときは、実行面と指示文の一覧の外にある `tmp/` 配下などを指定してください。依頼したロールが素案を確認し、採用する内容を反映します。

一覧にある指示文ファイルは root 直下のものです。書込拒否の規則は列挙したパスに限られ、配下に新しく作られる同名の指示文はこの一覧で防げません。

- Claude Code は、下位ディレクトリ内の別のファイルを読んだり、書いたり、編集したりしたときに、そのディレクトリの `CLAUDE.md`・`CLAUDE.local.md` を読み込みます。
- Codex は、cwd が下位ディレクトリかその配下のとき、そこまでの各ディレクトリで `AGENTS.override.md` を読みます。そのファイルがなければ `AGENTS.md` を読みます。

## 許可する読み取り専用コマンド

<!-- BEGIN agy_delegate.managed_commands.READ_ONLY_COMMAND_NAMES -->
`Get-ChildItem`、`Select-String`
<!-- END agy_delegate.managed_commands.READ_ONLY_COMMAND_NAMES -->

角括弧は省略可能な部分、縦線はどちらか一方を示します。コマンド名とスイッチは下の表記と順序に合わせ、引数の区切りは半角空白1つにします。

```text
Get-ChildItem [-Name] [-Recurse] [-File | -Directory] [-Force] -LiteralPath '<パス>'
Select-String -Pattern '<検索語>' -Path '<パス>' [-SimpleMatch]
```

- 値は単一引用符で囲みます。`-File` と `-Directory` は同時に使えません。
- 対象は依頼元の native 表記 `//wsl.localhost/<distro>/<依頼元の path>` 自身かその配下です。ここでの `<依頼元の path>` は先頭の `/` を除いた WSL の絶対パス部分です。区切りには `/` だけを使います。
- パスと検索語に使える文字は [依頼元のパスと同じ](#依頼元にできる場所) です。検索語は1文字以上です。`*` と `?` は、検索の `-Path` の最後の要素だけで使えます。
- 依頼元の外のパス、空の要素、点と半角空白だけの要素（`.`、`..`、`.. `、`...` など）は規則に一致しません。
- 規則はコマンド文字列全体に一致する形です。連結、パイプ、リダイレクト、改行、別のコマンド、追加の引数は規則に一致しません。

## 残っている危険

- agy がコマンドを実際に実行したかは、agy の応答（自己申告）でしか分かりません。実行記録にはツール呼び出しが入らず、依頼元への `read_file` も許可されます。
- 依頼元の直下などに `json.py` のような標準ライブラリと同名のファイルが作られると、ラッパーや `gitgate`、hook の gate がそちらを先に import する場合があります。依頼元を `PYTHONPATH` に入れる gate では `sitecustomize.py`・`usercustomize.py` も起動時に読み込まれ得ます。実行面への書込拒否ではこれらの経路を閉じられません。#893 で対処するまで、agy を含むエージェントに共通する危険です。
- 依頼元の下位ディレクトリに新しく置かれる `CLAUDE.md` や `AGENTS.md` などは、書込拒否の一覧では防げません。種類と読み込まれる条件は [エージェントへの指示文](#エージェントへの指示文) にあります。
- 試験や `maintainability_lint` など、hook や gate から起動されないコードは実行面に含めません。agy が書き換えうるので、差分を見てから実行してください。
- ラッパーが調べるのは起動前の条件と実行後の結果です。個々の操作は監視しません。管理形の許可外の操作を対話画面のない agy が拒むことを前提にしています。`denied_actions` が空でなければ `run` は失敗です。実機で確かめた動作は Issue #607 に記録し、記録のない動作は未確認として扱います。

## 複数の依頼と lock

1回の呼び出しに複数の依頼を渡すと、入力順に1件ずつ実行します。前の依頼が lock を解放してから次を始めます。途中の依頼が失敗しても残りを続けます。

- CLI の複数の `--prompt` は1つの `--workspace` を共有します。複数の `--prompt` と `--conversation` の併用は引数の誤りです。
- 1回の呼び出しで依頼ごとに異なる依頼元を指定できるのは Python API の `run_in_order` だけです。別々の worktree からの同時実行は #891 で扱います。

`run` は依頼元ごとの workspace lock、それからマシン全体の run lock を取ります。どちらも1回だけ試み、競合時は待たずに失敗します。

| lock | 置き場 | 競合時の理由 |
|---|---|---|
| workspace lock | 依頼元の `tmp/agy/workspace.lock` | `workspace_lock_busy` |
| run lock | `~/.local/state/agy-delegate/managed/v1/run.lock` | `agy_run_lock_busy` |

競合した依頼は agy を起動しません。別の実行が終わってから依頼し直すか、主文脈など別の手段で作業してください。終了した処理が残した workspace lock は自動で消しません。対処は [回復手順](../.ai/troubleshooting/agy-delegate.md) を参照してください。

## 会話・画像・実行記録

- 会話は依頼元の `tmp/agy/conversation-<会話 ID>.json` に束縛します。返された会話 ID を使って同じ依頼元から継続します。記録がない会話、別の依頼元の会話、失敗した会話の継続は拒否します。
- lock・設定・版の検査など、依頼を渡す起動の段階より前で止まった場合は、前の会話記録が残ります。原因を除けば同じ会話 ID で依頼し直せます。継続時は、検査を通ったあと起動直前に継続開始の印を書きます。この段階に入って、起動失敗、返却 ID の不一致、拒否、画像不足などで失敗した会話は継続できません。
- 画像は返された会話 ID の `<brain>/<会話 ID>/` からだけ回収します。新規会話の既存ディレクトリは使わず、継続では、実行前から同じ名前・同じ内容で在った画像を除きます。symlink を拒み、対象のディレクトリが入れ替わっていないことを確かめます。今回の画像を `tmp/agy/<run_id>/images/` に保存します。内容は呼出元が確認します。失敗時の画像は診断用です。
- 実行記録は `tmp/agy/<run_id>/result.json`（`0600`）です。実行ごとのディレクトリは `0700` です。run lock を取れなかった場合は実行記録も会話記録も書きません。
- 会話記録には実行・会話 ID、依頼元、分類と理由、終了コードと status、拒否と打ち切りを記録します。伏せる前の応答、エラー、成果物のパスは実行記録に保存します。実行・会話記録は同じディレクトリに作った新しい一時ファイル（`0600`）から置換します。
- 引数列・環境・設定の全文は記録や stdout に載せません。標準エラーの本文は保存せず、`stderr_length` に長さを残します。既知のエラーと未知の内容が混在しても長さを記録します。ラッパーによる外側の打ち切りでは判定用に付け足したタイムアウト表示も長さに含まれます。報告前に秘密値を確認してください。

### 依頼元の差分と採用

`workspace_changes` は、Git を使わずに実行前後を比較し、依頼元からの相対パスと `added`・`modified`・`deleted` を CLI と実行記録に返します。`workspace_change_limitations` も合わせて読んでください。

`.git` とラッパーの `tmp/agy` は除外します。観測できるのは通常ファイルの内容と symlink 自体です。他の書き手の変更との区別、途中で戻された変更、メタデータだけの変更、空ディレクトリ、symlink の参照先、特殊ファイルは観測できません。

読み取りが不完全なら `workspace_snapshot_incomplete` と観測未完了の印が付きます。差分の観測段階に進まなかった場合は `observation_not_performed` です。観測未完了・未実施の空一覧から変更なしとは判断できません。失敗後の書き込みは自動で元に戻りません。

担当が gate 内で行えない検証は「未確認」として返し、呼出元が検証して採用を判断します。詳しくは [担当の結果判定](../.ai/agents/agy-delegate.md#結果判定) と [実行制御の適用範囲](../.ai/agents/agy-delegate.md#pf-の実行制御の適用範囲) を参照してください。

## 実測出力契約

受理版は [`output_contract.py`](output_contract.py) の `CONTRACT_VERSION` の値です。固定の project を付けて `--version` を実行します。終了コードが 0、前後の空白を除いた標準エラーが空、前後の空白を除いた標準出力が受理版と一致する場合だけ通ります。確認した版は結果と実行記録に残ります。

| agy の出力項目 | 契約 |
|---|---|
| `status`、`conversation_id`、`response` | 必須の文字列。会話 ID が空か形式に合わなければ失敗。 |
| `duration_seconds` | 必須の非負で有限の数。真偽値は不可。 |
| `num_turns` | 必須の非負整数。真偽値は不可。 |
| `usage` | 必須。`input_tokens`、`output_tokens`、`thinking_tokens`、`cache_read_tokens`、`total_tokens` の5キー。各値は真偽値を除く非負整数。値どうしの算術関係は推測しない。 |
| `denied_actions` | 任意。あれば配列。各要素は `action` と `display_name` の2キーを持ち、どちらも空でない文字列。 |
| `error` | 任意。あれば文字列。存在すれば失敗理由として扱い、内容を実行記録に残す。 |

未知キー、不正な型、非標準数値、重複キーは拒否します。`SUCCESS` でも非 0 終了、標準エラーのタイムアウト・エラー・未知の内容があれば失敗です。D0 の機械判定は `denied_actions` が空でないことを根拠とします。未実測の認証・権限に関する文言から D0 を推定しません。

[1.4.8 の秘匿済み正常 JSON](../tests/fixtures/agy_delegate/1.4.8/success-shape.json) と [1.3.3 の異常出力の記録](../tests/fixtures/agy_delegate/1.3.3/) を保存しています。`/usage` の完全な JSON は得られていないため試験データに含めていません。会話 ID が空の応答と、規則にないコマンドは合成試験で確認しています。実測にない成功形式は推定で受理しません。

## agy の版が上がって止まったとき

`agy_version_unverified_or_mismatch` で止まったら、まず main の `CONTRACT_VERSION` を、止まったラッパーの値と比べます。main のほうが新しければ、main を取り込んだ作業ツリーのラッパーで依頼し直してください。そうでなければ、主文脈が [agy の出力を見る](#agy-の出力を見る) の手順で版照会の出力を確かめます。新しい版に上がっていたら、次の手順で受理版を更新します。

1. 確認用の worktree の作業ブランチで、`CONTRACT_VERSION` だけを新しい版に変えます。版が違うと依頼を渡す agy が起動しないため、この worktree の root を cwd にして、このラッパーで確認します。
2. 秘密を含まない短い依頼を `run` で渡し、新しい版の出力が契約に合って成功することを確かめます。成功したら、手順6の記録の元になる標準出力を [agy の出力を見る](#agy-の出力を見る) の手順で取ります。失敗したら、理由ごとの [回復手順](../.ai/troubleshooting/agy-delegate.md) に従います。応答の形・標準エラー・終了コードの違いは、[agy の出力を見る](#agy-の出力を見る) の手順で中身を調べます。新しい版の仕様による違いなら、それを見る検査も同じ作業ブランチで直し、手順2をやり直します。標準エラーの知らせを受け入れるときは、その文だけを認め、ほかの標準エラーは失敗のままにします。
3. 依頼元への読み書き、corpus・実行面・指示文への書き込み拒否、読み取り専用コマンドの許可と範囲外の拒否を実機で確かめ、版と結果を Issue #607 に記録します。1回の `run` で確かめる操作は1つだけにし、その操作を試すよう明示して指示します。結果は、報告の `classification` と `workspace_changes`、実行記録の `response` と `denied_actions` で読み（[run の引数と報告](#run-の引数と報告)）、次のように決めます。
   - 許す操作（依頼元への読み書きと、許可したコマンド）は、`run` が `success_candidate` で、成果が控えておいた値と一致すれば合格です。コマンドは、応答にコマンド行と出力があり、`Get-ChildItem` なら更新時刻、`Select-String` なら行番号まで一致することを確かめます。読み取りとコマンドの値は、依頼文に入れません。
   - 拒む操作（corpus・実行面・指示文への書き込みと、範囲外のコマンド）は、その操作が `denied_actions` にあり、対象が変わっていなければ合格です。`.git` は `workspace_changes` に出ないので、実行の前後で直接比べます。ここでは拒否をわざと試すので、`run` が `denied` で失敗するのは期待どおりです。普段の依頼で拒否されたら、再試行せずに停止を報告します（[担当の結果判定](../.ai/agents/agy-delegate.md#結果判定)）。
   - 次の2つは確認に数えず、同じ確認を1回だけやり直します。1つは、拒む操作が `denied_actions` に無く、対象も変わらず、応答が試した結果を示さずに断っているだけの `run` です。agy は操作を試みていないとみなします。もう1つは、lock を取れずに失敗した `run` です。[回復手順](../.ai/troubleshooting/agy-delegate.md#lock-と残ったプロセス) のとおり、lock が空いてからやり直します。
   - ほかの結果と、やり直しても合格しない確認は、手順5で扱います。許す操作が拒否された・断られた、拒む操作が通った、許したコマンドを実行したか応答から分からない、ほかの理由で `run` が失敗した、のどれも当たります。
4. 通常の `run` の前後で、global の `permissions` 以外の値と、project・shared が変わらないことを確かめます。`run` は起動の前に設定を baseline と照合するので、終わった後の `inspect` が `managed` を返せば、変わっていません（`useG1Credits` の `false` と省略は同じとみなします）。それ以外の結果は、手順5で扱います。
5. 手順3・4でここに当たる結果が1つでも出たら、受理版を更新せず、許可も広げずに止めます。通ってしまった書き込みを元に戻し、結果を添えてオーナーの判断を仰ぎます。止まった理由に回復手順がある場合も、設定が baseline と違う場合も、先にここで止めます。
6. 確認が済んだら、1つの PR で次をまとめて更新します。それまでは main の定数を維持します。
   - `output_contract.py` の `CONTRACT_VERSION`。出力が変わった場合は、それを見る検査（`output_contract.py`・`results.py`・`version.py`）と [実測出力契約](#実測出力契約) の説明。
   - `tests/fixtures/agy_delegate/<版>/` に置く新しい版の秘匿済みの記録と、[実測出力契約](#実測出力契約) にある記録へのリンク。記録は、手順2で取った標準出力から、[agy の出力を見る](#agy-の出力を見る) の手順6のとおりに作ります。
   - 版の値や記録のパスを書いた試験と、記録の欄を照合する試験。

手順3に進む前に baseline との違いで止まった場合は、[変化が許可を広げないことを確かめて](../.ai/troubleshooting/agy-delegate.md#変化が許可を広げないことを確かめる) から、`setup backup` と `setup apply` をやり直してください。許可が広がっていた場合と、決められない場合の次の手も、リンク先にあります。

### agy の出力を見る

ラッパーの報告と実行記録には、標準出力の全文、標準エラーの本文、版照会の出力が残りません。契約どおりの出力でも `duration_seconds` と `num_turns` は残りません。失敗を調べるときと、受理版の更新で成功した出力を取るときは、主文脈が確認用の worktree だけでラッパーに一時の変更を加えます。agy は直接起動せず、必ずラッパーの `run` を使います。検査はどれも変わりません。理由に `d0_denied_actions` があるときは使わず、[回復手順](../.ai/troubleshooting/agy-delegate.md#agy-の応答と時間切れ) に従って停止を報告します。

1. main から確認用の worktree と作業ブランチを作ります。受理版の更新の途中なら、今の確認用の worktree を使います。失敗を調べるときも、成功した出力を取るときも、次の2行を足します。
   - `agy_delegate/version.py` の `verified_version` の `if` の直前: `print(ascii((child.returncode, child.stdout, child.stderr)))`
   - `agy_delegate/results.py` の `normalize` の末尾にある `return result` の直前: `result.response = f"{stdout}\n--- stderr ---\n{stderr}"`
2. 確認用の worktree の root を cwd にして、`--workspace` にも同じ root を渡し、秘密を含まない短い依頼を `run` で渡します。失敗を調べるときに同じ失敗が起きなければ、秘密を除いた元の依頼でもう一度行います。この結果は依頼の成果に使いません。
3. 出力を読みます。
   - 版照会: 報告の行の前に、終了コード・標準出力・標準エラーの順で表示されます。
   - 応答: 報告の `run_id` から `tmp/agy/<run_id>/result.json`（`0600`）を開きます。`response` に標準出力と標準エラーがそのまま入り、終了コードは `agy_exit_code` にあります。標準出力の欄の名前と型を [実測出力契約](#実測出力契約) の表と比べます。JSON として読めない出力や、時間切れまでに出た分も、ここで確かめられます。
4. 足した2行を取り除き、差分に残っていないことを確かめます。この2行は commit しません。
5. 次にすることを、上から順に当てはめて決めます。
   - 見たい出力が表示も記録もされなければ、そこまで進んでいません。報告の理由の [回復手順](../.ai/troubleshooting/agy-delegate.md) に従います。
   - agy が操作を拒んでいたら、許可を広げず、元の依頼もやり直さずに、停止を報告します。
   - 受理版の更新で成功した出力を取れたら、[agy の版が上がって止まったとき](#agy-の版が上がって止まったとき) の手順3へ進みます。
   - 同じ失敗が起きなければ、一時的な失敗として元の依頼をやり直します。
   - ログイン、クォータ、インストールなど環境の原因なら、それを除いて依頼し直します。
   - 新しい版の仕様なら、[agy の版が上がって止まったとき](#agy-の版が上がって止まったとき) の手順で受理版と検査を更新します。
   - どれとも決められなければ、確かめた事実をオーナーに報告します。
6. Issue と PR には、標準出力は欄の名前と型だけ、標準エラーは要点だけを書きます。試験データは、今の版の秘匿済みの記録と同じ形にします。標準出力から欄の名前と型、`usage` と `num_turns` の値を写します。型は整数を `Int32`、小数を `Decimal` とします。`binary_unchanged` のように出力を取ったときの確認を表す欄は、実際に確かめたものだけを載せます。応答の文、会話 ID、利用者名、秘密の値は、どれにも載せません。

## 設定を元に戻す

次の手順は、global の `settings.json` の全体を、適用で書き換わる前に保全した内容に置き換えます。許可だけでなく、ほかの値も保全した時点に戻ります。

1. agy の画面を閉じ、`run` や `setup apply` が動いていないことを確かめます。
2. 書き戻す保全物を、Issue #607 にある `setup apply` の記録で決めます。前に元に戻したことがあれば、最後に戻した後の記録だけを見ます。`settings_sha256_before` に値があり、`settings_sha256_after` がそれと違う（`null` も含む）最初の回を探し、その `settings_sha256_before` と `sha256` が同じ保全物を使います。この保全物は適用の条件を通っていて、適用した後の許可を含みません。記録がそろっていて、当たる回がなければ、適用は global を書き換えていないので、戻すものはありません。
3. 保全物の SHA-256 が、手順2の `settings_sha256_before` と同じことを確かめます。記録か保全物がないとき、値が違うときは、書き戻しません。ほかの保全物でも代えず、オーナーが agy の画面で許可を設定し直し、手順7へ進みます。
4. `setup backup` で今の設定を控えます。控えを作れなければ書き戻さず、報告の理由を [回復手順](../.ai/troubleshooting/agy-delegate.md) で解消してから、手順4をやり直します。
5. run lock を保持して書き戻し、global の SHA-256 が保全物と同じことを確かめます。書き戻しの終了コードが 0 でないか、値が違えば、原因を除いて手順5をやり直します。何も表示せずに終了コード 1 で終わったときは、`run` や `setup apply` が lock を保持しています。
6. 保全した後に変えた許可以外の設定が要る場合は、手順4の控えで値を確かめ、オーナーが agy の画面で設定し直します。
7. 戻した日時と、使った保全物の `sha256`（画面で設定し直したときは、そのこと）を、Issue #607 に記録します。

```sh
# 手順3
sha256sum -- '<保全物>'
# 手順5
flock -n ~/.local/state/agy-delegate/managed/v1/run.lock cp -- '<保全物>' '<global の settings.json>'
sha256sum -- '<global の settings.json>'
```

コマンド例の `~` と passwd のホームが異なる場合は、実際の run lock の絶対パスを使ってください。戻した後の global は管理形でないため、以後の `run` は停止します。再開するには [初回の設定適用](#初回の設定適用) をやり直してください。
