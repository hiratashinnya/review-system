# agy-delegate — 回復手順

実行規範と固有判定は [agent 正本](../agents/agy-delegate.md)、一般診断は [silent-failure-diagnosis](../skills/silent-failure-diagnosis/SKILL.md) にある。CLI と設定の置き場は [README](../../agy_delegate/README.md) を参照する。過去の実測と引渡しの経緯は [移行記録](../rationale/agy-delegate.md) にある。

## 止まった場所と担当

「依頼元」は、`--workspace` に渡す linked worktree の root。JSON 報告の `reasons` に複数の理由があれば、すべて確認する。

- `agy_prompt_launches` が 0 なら、依頼を渡す agy は起動していない。版照会だけを試みた場合がある。`agy_launches` は版照会と依頼を渡す起動の試行回数の合計。
- 起動前に止まった場合は、原因を除いてそのまま依頼し直す。実行記録が作られる前に止まった場合も同じ。`--conversation` 付きなら、継続できる会話には同じ ID を使える。
- `agy_prompt_launches` が 1 なら、依頼を渡す agy の起動を試みた。起動自体が失敗した場合も 1 になる。再依頼の前に残った変更を確認する。実行記録が無く、起動の有無も確認できない場合は先に影響を調べる。
- `inspect` の合格や合成試験の成功だけで、実機の起動を許可しない。

担当は設定・lock・ファイルを直さず、理由と確認できた事実を呼出元へ返す。`setup backup`・`setup apply` と lock の後始末は主文脈が行う。Windows 側のプロセス、インストール、管理設定、agy の画面はオーナーが扱う。

以下の「保全からやり直す」は、主文脈が README の [初回の設定適用](../../agy_delegate/README.md#初回の設定適用) に沿って保全と適用を行うことを指す。適用した後に global の `permissions` 以外の値や project・shared の設定が変わったとき、または baseline を使えないときは、先に [変化が許可を広げないことを確かめる](#変化が許可を広げないことを確かめる)。

### 変化が許可を広げないことを確かめる

適用の検査は、動作モードなどの値が許可を広げるかを見ない。主文脈が先に確かめ、次の手が決まるまで `setup apply` を行わない。

1. 変わった値を調べる。
   - global: 最後に baseline を書いた適用に使った保全物と、今の中身を比べる。Issue #607 の `setup apply` の記録で `settings_sha256_before` に値がある最後の回（失敗した回も含む）を探し、ファイルの SHA-256 がその値と同じ保全物を使う。[設定を元に戻す](../../agy_delegate/README.md#設定を元に戻す) ときの保全物とは選び方が違う。記録がそろっていて、値がある回が無ければ、`--backup` に渡した保全物と比べる。`permissions` は適用が管理形に置き換えるので比べない。
   - project・shared: 前の中身は残っていない（baseline にあるのは有無と SHA-256 だけ）。今の中身にある値を、すべて新しく足された値とみなす。適用はファイルが無い状態も認めるので、消えた値は問わない。
2. 変わった値のうち、agy が読み書き・実行できる範囲か、確認を求めるかどうかに関わるものを見る（例: 動作モードの `agentMode`）。
3. 上から順に当てはめて、次の手を決める。
   - 許可を広げる値があれば、オーナーが agy の画面で元の値に戻す（project・shared では、その値を取り除く）。戻したら手順1からやり直す。
   - 記録か保全物が足りずに比べられないか、許可を広げるか分からない値があれば、オーナーの判断を仰ぐ。広げると判断された値はオーナーが直し、手順1からやり直す。広げないと判断されたら、保全からやり直す。
   - どちらでもなければ、保全からやり直す。

設定の中身には秘密や利用者名が入りうる。Issue と PR には、値の名前と判断だけを書く。

### 呼出元の状態と引数

| 理由 | 出るとき | 回復 |
|---|---|---|
| `caller_stopped`・`caller_state_unverified` | 呼出元が停止中、または起動してよい状態を確認できない。状態の指定漏れは Python API でこの理由になる。 | 停止条件を解消し、呼出元が起動してよいと確認してから `ready` で依頼する。別経路で迂回しない。 |
| `print_timeout_invalid`・`prompt_empty` | 秒数が 1〜3600 の整数でないか、依頼文が空。 | `--print-timeout` と `--prompt` を直す。CLI で整数に変換できない秒数は引数の誤りになる。 |

### 依頼元

| 理由 | 出るとき | 回復 |
|---|---|---|
| `workspace_is_main_worktree`・`workspace_not_linked_worktree` | 本体の作業ツリー、または linked worktree の root 以外を渡した。 | `guidance` に沿って主文脈が `git worktree add` で worktree を用意し、その root を[依頼元に指定して](../../agy_delegate/README.md#普段の使い方)依頼し直す。 |
| `workspace_missing` | 依頼元が無いか、途中に通常ファイルがあって辿れない。 | 実在する linked worktree の root を渡す。 |
| `workspace_contains_other_worktree` | 内側に別の worktree が登録されている。内側のディレクトリだけを消しても登録が残っていれば出る。 | 内側に登録が無い linked worktree の root を渡す。残った登録を消すかは主文脈がオーナーに確認する。 |
| `permission_path_invalid` | パスが相対、symlink や `..` を通る、ディレクトリでない、使えない文字を含む、または長さや権限のため辿れない。 | パスや権限を直し、条件を満たす linked worktree の root を、symlink や `..` を含まない絶対パスで渡す。 |
| `workspace_path_unstable_on_windows` | 依頼元のパスに、末尾が点か半角空白の要素がある。 | [依頼元の条件](../../agy_delegate/README.md#依頼元にできる場所) に合う場所に worktree を用意する。 |
| `worktree_metadata_unreadable` | `.git`、`commondir`、`worktrees`、登録の `gitdir` を読めず、依頼元の条件を確かめられない。通常の submodule でも `commondir` が無ければ出ることがある。 | 主文脈が読めない Git の管理情報や権限を確認し、異常があれば修復する。submodule の管理ファイルはそのままにし、条件を満たす linked worktree の root を渡す。 |

### 実行ファイルと版

正規の実行ファイルは `Users/<windows-user>/AppData/Local/agy/bin/agy.exe` にある。指定できる実体と別名は [CLI](../../agy_delegate/README.md#cli) を参照する。

| 理由 | 出るとき | 回復 |
|---|---|---|
| `executable_unavailable` | 実行ファイルが無い、通常ファイルでない、実行権限が無い、または途中のパスが長すぎるか権限が無く辿れない。 | パスと権限を確かめ、実行できる正規の `agy.exe` を渡す。インストールに問題があればオーナーが直す。 |
| `settings_executable_layout_unsupported`・`settings_executable_symlink_unsupported` | 実行ファイルの配置が条件外か、配置検査で許されない symlink を見つけた。 | 正規の配置にある実体を、symlink を通らないパスで渡す。途中のディレクトリが symlink ならオーナーが正規のディレクトリに戻す。 |
| `settings_executable_unreadable`・`settings_executable_not_regular` | 配置検査で実行ファイルの種別や配置を確認できないか、通常ファイルでない。先の検査の後に消えたり、別の種別に変わったりした場合も出る。 | 読み取り・実行の権限と途中のディレクトリを確認する。更新や移動が終わってから、正規の通常ファイルを指定する。 |
| `settings_executable_alias_unresolvable`・`settings_executable_alias_changed` | 配置検査まで別名が残り、symlink が切れているか、解決中に変わった。通常の `~/.local/bin/agy` は配置検査より前に解決する。 | 更新が終わってから、別名の代わりに正規の実行ファイルの実体を渡す。 |
| `settings_executable_home_unavailable` | 配置検査で別名を確認するときに、`HOME` や passwd からホームを引けない。 | 実体を指定する。別名を使う場合は利用者情報を直し、`getent passwd "$(id -u)"` で実行 UID の情報を確認する。 |
| `settings_profile_layout_unsupported` | 実行ファイルのある Windows の利用者ディレクトリが `Users` の直下にない。 | オーナーに、条件に合う Windows プロファイルと正規のインストールで利用できるか確認を依頼する。 |
| `executable_identity_unverified` | 許されない symlink、別名の確認に必要なホームの不明、実体の解決失敗、読み取り不能、読み取り中の変更、または 256 MiB 超過。 | 正規の実体と途中のディレクトリの在否・権限を確認し、更新や置換が済んでから再依頼する。別名の確認にはホームの情報も確かめる。正規の実体が 256 MiB を超えるならラッパーと Windows 補助スクリプトの上限により使えないため、オーナーに報告する。 |
| `executable_identity_mismatch` | WSL と Windows で実行ファイルの SHA-256 が異なるか、版照会後に内容が変わったり読み取れなくなったりした。 | 更新・置換の終了を待つ。差が残れば両側が同じ正規のインストールを見ているか確認する。読めない場合は `executable_identity_unverified` の回復に従う。 |
| `agy_version_unverified_or_mismatch` | 版が異なるか、版照会が起動できない、10 秒で終わらない、非 0 で終わる、または標準エラーに空白以外が出る。 | [agy の版が上がって止まったとき](../../agy_delegate/README.md#agy-の版が上がって止まったとき) の順に、main の受理版と版照会の出力を確かめる。新しい版の違いなら、その手順で受理版と検査を更新する。版照会の出力が表示されなければ、起動できないか 10 秒で終わっていないので、手動で 1 回だけ依頼し直す。続くなら、実体・実行権限・WSL から Windows の実行ファイルを起動できるかを確認する。終了や出力の異常が新しい版の仕様でなければ、オーナーが Windows 側のインストールを確認し、必要なら修復する。原因を絞れなければ、確認した事実をオーナーに報告する。 |
| `windows_binding_unverified` | Windows 側の照合が失敗したか、時間切れになった。 | [Windows 側の照合を調べる](#windows-側の照合を調べる) に従う。 |

### global の設定

許可の規則に入る定数（実行面・指示文・許可コマンド）が違う版のラッパーは、互いの書いた global を管理形と認めない。そのため、worktree ごとに交互に使うと互いに止まる。使う worktree を同じ版にそろえてから、保全からやり直す。そろえずにやり直すと、もう一方の版が止まる。

| 理由 | 出るとき | 回復 |
|---|---|---|
| `settings_global_unreadable_or_invalid` | global が無いか、アクセス権・symlink や junction・読み取り中の変更などにより、通常ファイルとして 1 MiB 以下の内容を読めない。JSON オブジェクトとして一意に読めないか、baseline の指紋を作れない場合も出る。`run`・`inspect` では `permissions` が無いかオブジェクトでない場合も出る。 | オーナーが設定の置き場とファイル種別・権限を直す。中身に問題があれば、agy の画面で保存し直すかファイルを修復する。並行する書き手の終了を待ち、保全からやり直す。読める JSON オブジェクトの `permissions` だけが原因なら手で補わず、主文脈が保全からやり直す。 |
| `settings_global_credits_not_disabled` | 初回適用時の `useG1Credits` が省略でも厳密な `false` でもない。 | オーナーが agy の `/config` で確認し、`useG1Credits` を `false` にしてから、保全からやり直す。 |
| `settings_global_ask_present` | `ask` に規則がある。 | 画面での変更や設定の復元など、管理形から外れた理由を確かめ、保全からやり直す。 |
| `settings_global_allow_too_broad` | 読み書きの対象が複数あるか、対象が本体の作業ツリーなど依頼元にできない場所を指す。元の worktree の場所に別のディレクトリがある場合や、対象の存在を確かめられない場合も出る。 | 設定が指す場所と変わった理由を確かめ、保全からやり直す。 |
| `settings_global_command_not_read_only` | コマンド規則が管理形の読み取り専用コマンド規則と一致しない。 | 設定が変わった経緯を確認する。版の違う worktree を交互に使っていれば、上のとおり版をそろえる。その後、保全からやり直す。 |
| `settings_global_corpus_deny_missing`・`settings_global_execution_deny_missing`・`settings_global_instruction_deny_missing` | corpus・実行面・エージェントへの指示文のうち、該当する書込拒否規則が足りない。 | 設定が変わった経緯を確認する。版の違う worktree を交互に使っていれば、上のとおり版をそろえる。その後、保全からやり直す。 |
| `settings_global_unrecognized` | 未知の規則・群、規則の型の不正、読み書きの対象の欠落、別の distro の表記などがある。`WSL_DISTRO_NAME` が無いか条件外でも出る。 | 環境変数が原因なら [distro の条件](../../agy_delegate/README.md#依頼元にできる場所) に合わせて再依頼する。それ以外は、設定が変わった経緯を確認する。版の違う worktree を交互に使っていれば、上のとおり版をそろえる。その後、保全からやり直す。 |
| `settings_global_write_failed` | 置換に失敗した。書く前に依頼元が移動・消失した、distro やパスから Windows 表記を作れない、global を読み直せない、または内容を JSON に書き出せない場合も出る。 | global は置換前のまま。空き容量・ディレクトリの権限・distro・依頼元の条件を直し、`run` は再依頼、`setup apply` は同じ保全物で再適用する。読取の異常は `settings_global_unreadable_or_invalid` に従う。深すぎる入れ子など内容の異常を直したら、保全からやり直す。 |
| `settings_global_write_unverified` | 書いた global を今回の依頼元の管理形として読み直せない。書込後に変わった場合や、1 MiB を超えた場合も出る。`setup apply` の最終確認でこの理由だけなら、2 回の読み取りの間に変更された可能性もある。 | 並行する書き手を止め、`inspect` の理由・分類・`write_root_sha256` から設定と依頼元を確認する。設定は自動で戻らない。[変更が許可を広げないことを確かめ](#変化が許可を広げないことを確かめる)、必要な修正をして保全からやり直す。 |
| `settings_global_changed_during_run` | 版照会後に global が変わったか、読めなくなった。同じ内容でも依頼元の条件が変わり、管理形として認められなくなれば出る。 | 並行する書き手を止め、併記された理由に従う。設定と依頼元を確認してから再依頼する。 |

### project と shared の設定

| 理由 | 出るとき | 回復 |
|---|---|---|
| `settings_project_permissions_present`・`settings_shared_permissions_present` | 初回適用の検査で、該当層の `permissions`・`allow`・`ask`・`deny` のいずれかに設定値が見つかった。 | オーナーが agy の画面で該当する層の許可を取り除いてから、保全からやり直す。 |
| `settings_project_layer_unreadable_or_invalid`・`settings_shared_layer_unreadable_or_invalid` | 該当層を JSON オブジェクトとして読めない。ファイルの種別、大きさ、権限、symlink や junction に問題がある場合も出る。 | `settings_global_unreadable_or_invalid` と同様に、オーナーが該当するファイルと途中のディレクトリを確認して直す。その後、保全からやり直す。 |
| `settings_project_layer_changed`・`settings_shared_layer_changed` | 該当層の有無や内容が baseline と異なるか、読み直せない。適用の最終確認でも出る。 | 並行する書き手を止める。読めないときは該当層の読み取りの回復に従う。[変化が許可を広げないことを確かめ](#変化が許可を広げないことを確かめる)、保全からやり直す。 |

### 保全と baseline

| 理由 | 出るとき | 回復 |
|---|---|---|
| `settings_backup_inside_git_worktree` | 固定の保全先か、その祖先に `.git` がある。ホームやその上も対象。 | 主文脈がオーナーと `.git` の用途を確認する。不要な残置物なら保全して除き、使用中の作業ツリーなら保全先を含まない場所へ移す。保全先は引数で変えられない。 |
| `settings_backup_exists` | 同じ名前の保全物が既にある。既存の保全物はそのまま。 | `setup backup` をもう一度行う。 |
| `settings_backup_unreadable`・`settings_backup_sha256_mismatch` | 保全物を読めないか、その SHA-256 が指定値と異なる。 | 保全報告を JSON として読み、`backup_path` と `sha256` の値をそのまま渡す。`\u` のエスケープ表示は JSON として読んだ値を使う。それでも出る場合はその保全物を使わず、保全からやり直す。 |
| `settings_global_differs_from_backup` | 保全してから global が変わった。適用済みの設定に同じ保全物を使っても出る。 | [変化が許可を広げないことを確かめ](#変化が許可を広げないことを確かめる)、保全からやり直す。 |
| `settings_backup_unwritable`・`settings_baseline_unwritable` | 保全物または baseline を書けない。書込に失敗した baseline は置換されない。 | 空き容量と置き場・祖先の種別、symlink、所有者、モードを確かめる。`getent passwd "$(id -u)"` で、実行 UID のエントリと `..` を含まない絶対パスのホームも確認する。原因を直して保全からやり直す。 |
| `settings_baseline_missing` | 初回適用前、または baseline が消えた、壊れた、読み取り中に変わった、もしくは安全に読めない。passwd からホームを得られない場合も出る。 | 読み取り中に変わったなら書き手が終わってから確認する。置き場と利用者情報は `settings_baseline_unwritable` と同じ観点で確認する。原因を直し、baseline が無いか使えなければ保全からやり直す。 |
| `settings_global_other_members_changed` | global の `permissions` 以外の値が baseline と異なる。適用の最終確認でも出る。 | 並行する書き手を止め、[変化が許可を広げないことを確かめ](#変化が許可を広げないことを確かめる)、保全からやり直す。 |

### lock と残ったプロセス

| 理由 | 出るとき | 回復 |
|---|---|---|
| `agy_run_lock_busy` | 別の `run` または `setup apply` が run lock を保持している。 | 別の処理が終わってから依頼し直すか、主文脈など別のロールで作業する。run lock は消さない。 |
| `workspace_lock_busy` | 同じ依頼元で別の `run` が動いているか、`tmp/agy/workspace.lock` が残っている。同名の通常ファイルや symlink でも出る。 | 別の `run` が終わってから依頼し直すか、別のロールで作業する。残った項目は、主文脈が動いている `run` が無いことと、その項目の所有者・用途を確認してから扱う。終了した処理の lock ディレクトリは取り除く。誤って置かれた項目は保全して場所を空ける。symlink の参照先は触らない。 |
| `agy_run_lock_unavailable` | passwd からホームを引けない、ホームが相対か `..` を含む、置き場の種別や権限に問題がある、空きが無い、または `run.lock` を開くか排他を取ることができない。 | `getent passwd "$(id -u)"` で実行 UID のエントリとホームを確認し、利用者情報を直す。主文脈が使用中の処理を確認し、空き容量、所有者、権限、置き場を直す。途中がディレクトリでないか、`run.lock` が symlink やディレクトリなら正規の配置に戻す。既存の lock は自動で消さない。排他の失敗が続けば、ファイルシステムが排他に対応するか管理者に確認する。 |
| `agy_process_still_running` | Windows 上で同じ `agy.exe` が動いている。手で起動した場合や、同名のプロセスの実行ファイルを確認できない場合も出る。 | オーナーがプロセスと用途を確認する。終了を待つか、用途が分かり停止してよい処理をオーナーが止めてから依頼し直す。用途不明のプロセスはそのままにし、主文脈に報告する。 |

### 会話と記録

| 理由 | 出るとき | 回復 |
|---|---|---|
| `record_path_symlink` | 依頼元の `tmp` または `tmp/agy` が symlink。 | 主文脈がその項目の用途を確認し、通常のディレクトリに戻す。 |
| `execution_io_error` | 固有の理由名が付かない入出力の失敗。記録領域の権限や空き容量、起動時に渡せない文字や長すぎる依頼文、継続直前に壊れた会話記録などが原因になる。 | 領域・引数・記録を確認し、原因を除く。起動を試みていた場合は `workspace_changes` と観測の限界を読み、残った変更を確認してから再依頼する。 |
| `workspace_snapshot_incomplete` | 読めない項目か深すぎるディレクトリがある、または読み取り中に依頼元が変わった。 | 権限や構成を直すか、並行する書き手を止める。起動後なら変更一覧は不完全なので、主文脈が残った変更を確認する。 |
| `conversation_id_invalid`・`conversation_previous_failure` | 会話 ID の形式が不正、または前回が失敗・拒否・打ち切りで継続できない。返却された ID の形式が不正な場合も含む。 | 成果と診断を確認し、再依頼できる場合は新しい会話を使う。 |
| `conversation_record_missing_or_invalid`・`conversation_record_identity_mismatch`・`conversation_record_symlink`・`conversation_workspace_mismatch` | 記録が無いか壊れている、ID が一致しない、symlink である、または記録の依頼元が異なる。 | 記録を手で直さず、新しい会話で依頼する。 |
| `conversation_record_unconfirmed` | 会話記録に未確定の印がある。 | 前の実行が結果を確定する直前なら終了を待って確認する。印が残る場合は記録を手で直さず、新しい会話で依頼する。 |
| `conversation_return_mismatch`・`conversation_id_reused` | 返却 ID が指定した継続 ID と異なるか、新しい会話なのに既存の ID が返った。 | 成果の採用を止め、再依頼できる場合は新しい会話で依頼する。 |
| `result_unconfirmed`・`conversation_continuation_in_progress` | 実行記録か会話記録に現れる途中状態。結果の確定前で止まると記録に残る。 | 成功として扱わず、残った変更を確認する。再依頼できる場合は新しい会話を使う。 |

### 画像

| 理由 | 出るとき | 回復 |
|---|---|---|
| `brain_unavailable` | `--images` を指定したが、`--brain` が無いか実在するディレクトリを指さない。途中の権限や長すぎるパスが原因の場合もある。 | パスと権限を直し、[brain の置き場](../../agy_delegate/README.md#run-の引数と報告) を `--brain` に渡す。 |
| `brain_invalid`・`image_path_escape`・`image_symlink_or_nonfile` | brain や会話ディレクトリを安全に開けないか、対象の画像が symlink、通常ファイル以外、または読み取り不能。 | 先に、渡した `--brain` が [brain の置き場](../../agy_delegate/README.md#run-の引数と報告) と同じか確かめる。symlink でない brain を渡し、画像の置き場とパス・権限を確認する。再依頼できる場合は新しい会話で依頼する。 |
| `image_source_replaced`・`image_baseline_unavailable`・`image_missing` | 取得元が変わった、過去と今回の画像を区別できない、または今回の画像が無い。 | 先に、渡した `--brain` が [brain の置き場](../../agy_delegate/README.md#run-の引数と報告) と同じか確かめ、違えば直す。取得元を変える処理を止め、再依頼できる場合は新しい会話で依頼する。他会話や最新画像から補わない。 |

### agy の応答と時間切れ

| 理由 | 出るとき | 回復 |
|---|---|---|
| `print_timeout`・`process_timeout` | 時間切れ。後者はラッパーが外側から打ち切った。 | 残った変更を確認する。再依頼できる場合は `--print-timeout` を延ばすか依頼を分ける。次の run が `agy_process_still_running` で止まれば、その回復に従う。 |
| `d0_denied_actions` | agy が応答の `denied_actions` に拒否を報告した。 | 許可を広げず、同じ依頼を再試行しない。当該実行の記録を確認して停止を報告する。 |
| `json_invalid`・`field_invalid:<欄>`・`unknown_output_fields` | JSON が読めないか、欄の欠落・型・未知の欄などで応答が受理版の契約に合わない。 | 部分応答を成果として扱わない。続く場合は、主文脈が確認用の worktree を作り、[agy の出力を見る](../../agy_delegate/README.md#agy-の出力を見る) の手順で契約との違いを調べる。agy は直接起動しない。 |
| `agy_error_present`・`status_not_success`・`nonzero_exit`・`no_output`・`stderr_error`・`stderr_unrecognized` | agy が失敗を報告した、非 0 で終わった、または標準エラーに失敗表示や未知の内容があった。 | 当該の実行記録の `error` と `stderr_length`、公開された終了コードと status を確認する。ログインやクォータなど、確認できた原因を除く。自動で再試行しない。原因が分からなければ、主文脈が確認用の worktree を作り、[agy の出力を見る](../../agy_delegate/README.md#agy-の出力を見る) の手順で標準エラーの中身を確かめる。agy は直接起動しない。 |

## Windows 側の照合を調べる

`windows_binding_unverified` は、時間切れなど一時的な失敗でも出る。まず手動で 1 回だけ依頼し直す。同じ理由が続けば、主文脈が補助スクリプトを直接起動する。この診断は agy を起動せず、設定と lock を書かない。

次のコマンドを、依頼元を cwd にして実行する。`<N>` は依頼元の Windows 表記 `//wsl.localhost/<distro><依頼元の絶対パス>`、`<windows-user>` は Windows の利用者名に置き換える。

```bash
AGY_CLI_DISABLE_AUTO_UPDATE=true WSLENV="${WSLENV:+$WSLENV:}AGY_CLI_DISABLE_AUTO_UPDATE/w" /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File '<N>/agy_delegate/windows_binding.ps1' <<< '{"nonce":"00000000000000000000000000000000","native_executable":"C:\\Users\\<windows-user>\\AppData\\Local\\agy\\bin\\agy.exe","native_workspace":"<N>"}'
```

- `WSLENV` のほかの項目は、そのまま引き継ぐ。`AGY_CLI_DISABLE_AUTO_UPDATE` の項目が既にあれば、先に除く。
- `-File` には、止まったラッパーと同じ版の補助スクリプトを渡す。ラッパーを別の worktree から起動していたなら、そちらのパスにする。同じ場所に、同じ版の `windows_snapshot.ps1` が要る。
- JSON の中の `\` は、例のとおり2つ重ねる。

失敗時の `phase` は照合の段階を示す。同じ段階に複数の原因があるので、`failure_type` も合わせて読む。`ok=false` の JSON があれば、終了コードが 0 以外でも段階を確認する。

| 応答の目印 | 原因と回復 |
|---|---|
| 応答なし、JSON を読めない、非 0 終了、標準エラーに空白以外がある、または応答が 64 KiB 超 | ラッパーの照合には 20 秒の上限がある。固定の場所から PowerShell を起動できる WSL 環境か、補助スクリプトと依頼元を辿れるか、distro とパスから Windows 表記を作れるか確認する。同じ版のスクリプトから所定の UTF-8 の JSON を得られなければ主文脈に報告する。 |
| `load_helpers`・`read_request`・`parse_request`・`validate_request` | `load_helpers` では同じ版の `windows_snapshot.ps1` の配置と権限を確かめる。ほかの段階では 8192 文字以内の 1 行の JSON を確認する。欄は小文字の 16 進 32 桁の `nonce` と、文字列の `native_executable`・`native_workspace` の3つだけ。依頼元は例の Windows 表記に合わせる。 |
| `bind_windows_identity` | `CommandNotFoundException` なら、オーナーが Windows の `PATH` に正規の `agy.exe` のディレクトリを加える。最初に見つかる `agy.exe` と渡した実体は、どちらも絶対パスに直したうえで `%LOCALAPPDATA%\agy\bin\agy.exe` と大文字小文字まで一致させる。子に `AGY_CLI_DISABLE_AUTO_UPDATE=true` が渡ることも確認する。実体や途中の junction・symlink、権限、256 MiB の上限は `executable_identity_unverified` の回復に従う。利用者や置き場を決められない場合は、オーナーが利用者情報と `USERPROFILE`・`LOCALAPPDATA` を確認する。 |
| `first_global`・`first_project`・`first_shared`・`second_global`・`second_project`・`second_shared` | 該当する層が通常ファイルか、途中に junction や symlink が無いか、1 MiB 以下で読めるか、アクセス権と所有者を確認できるかを調べる。各層の読み取りの回復に従い、書き込み中のプログラムがあれば終了を待つ。2 回の読み取りでいずれかの層の有無・内容・アクセス権・所有者が変わった場合も `second_shared` になる。 |
| `verify_windows_binding` | 実行ファイルを読めないか変わった場合は、権限を確かめて更新や置換の終了を待つ。`%ProgramData%` や管理設定を辿れない、途中に junction などがある、環境変数を列挙できない場合は、管理者が配置と権限を確認する。管理設定が見つかった場合は次の行に従う。 |
| `ok=true` で `admin_gateway_candidate_absent=false` または `gateway_environment_present=true` | `%ProgramData%\Antigravity\admin_settings.json` があるか、`AGY_LLM_GATEWAY_` で始まる環境変数がある。ラッパーの検査は維持する。設定の所有者と用途を調べ、組織の管理設定はそのままにして利用できないことをオーナーへ報告する。個人設定はオーナーが不要と確認してから見直す。 |
| `ok=true` で `files.global.exists=false`、またはほかの欄が検査に合わない | global が見つからなければ、同じ Windows 利用者の設定の置き場を確認し、`settings_global_unreadable_or_invalid` に従う。その他は同じ版のスクリプトを使ったか、渡した `nonce` と応答が一致するか、[応答](../../agy_delegate/windows_binding_values.py) と [各層](../../agy_delegate/cohort_schema.py) の形式に合うかを確認し、食い違いを主文脈に報告する。 |
| `ok=true`、`admin_gateway_candidate_absent=true`、`gateway_environment_present=false`、`files.global.exists=true` で、ほかの欄も検査に合う | `agy_process_running=true` なら `agy_process_still_running` の回復に従う。実行ファイルの SHA-256 が WSL 側と異なる場合は `executable_identity_mismatch` に従う。どちらにも当たらなければ、一時的な失敗か時間切れとして再依頼する。同じ理由が続く場合は、応答と一緒に主文脈へ報告する。 |
| `check_running_processes`、または上の確認で絞れない失敗 | Windows のプロセスを列挙できるか確認する。この段階にはプロセスのパスの解決と最後の応答の組み立ても含まれる。原因を絞れなければ `phase` と `failure_type` を得られた範囲で主文脈へ報告する。設定や環境変数の値は添えない。 |

## 停止の報告と残った変更

D0 に該当する拒否は、当該実行の記録の確認と停止報告に限る。原因が分からない ERROR も自動で再試行せず、副作用・クォータ・認可・有限の試行上限を確認できるまで止める。クラウドやヘッドレス環境の非対応、認証拒否、未対応の WSL・Windows パスや cwd の引継ぎを理由に、別経路へ自動で切り替えない。

診断記録は自分の実行 ID・会話 ID に対応するものだけ読む。画像が無ければ他会話や最新画像から補わない。応答・画像・変更が残っても失敗を完了と報告しない。[依頼元の差分と採用](../../agy_delegate/README.md#依頼元の差分と採用) に沿って影響を確認し、自動で rollback しない。

報告前に秘密値とパスに含まれる利用者名を伏せる。引数列・環境・設定・エラーからは報告に必要な箇所だけを選ぶ。
