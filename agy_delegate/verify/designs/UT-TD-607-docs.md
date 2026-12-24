# UT-TD-607-docs

Issue #607 の work unit **WU-607-docs** の単体テスト設計（工程2a）。利用者向け文書の3つの一覧（許可コマンド・実行面 E・指示文 G）が実装の定数と一致することを試験で固定し、2b（文書の書き換え）への引き継ぎを 3. に置く。

- 入力: ルート CP `change_plan/CP-607.toml`（digest は TestDesign の `input_digest`）の interfaces「文書（WU-607-docs）」。葉 CP `agy_delegate/change_plan/CP-607.toml` の一覧 E・G・許可コマンド・failure_behavior。
- 上位の検証との対応: VD `verification_design/VD-607.toml` の ST-TC-607-13（U5 (1)）のうち、許可コマンドの一覧の一致。5項目の記載と、文書と実装の食い違い（U5 (2)）は、2b の独立レビューが読んで判定する。
- TC: `tests/agy_delegate/test_document_lists.py`。TestDesign: `test_design/TD-607-docs.toml`。Red ログ: `agy_delegate/verify/logs/UT-RED-607-docs-test_document_lists.txt`。
- 著作: Claude（test-writer の代行。オーナー指示により、2026-12-27 9:11 JST までは Codex を使わない）。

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

出所の記号は、次の項を上から数えた番号である。書く内容は出所にあり、ここには写さない。

- `CP-n`: ルート CP の interfaces「文書（WU-607-docs）」の項。
- `managed-n`: UT-TD-607-managed の 9. の「CP の項目に加えて次の3つを書く」の下の項。`lock`: UT-TD-607-lock の 6. の WU-607-docs の項。
- `flow-n`・`setup-n`: UT-TD-607-flow の 7. と UT-TD-607-setup の 6. の、WU-607-docs の項の下の項（`setup-0` は、その前の文）。`flow-1.5`・`setup-1.1`・`setup-1.2` は、その文書の節。

### 3.1 `agy_delegate/README.md` だけに書く

| 書くこと | 消す・改める今の記述 | 出所 |
|---|---|---|
| CLI（`run`・`inspect`・`setup`）の引数・終了コード・出力の欄。報告は JSON として読む | 冒頭の `--settings`。「現在の停止境界」の `inspect` の説明（今は依頼元・global の分類・baseline を見る）と「適用はオーナーが手で行う」 | CP-1 の CLI、flow-1.5、葉 CP の interfaces「CLI」「Python API」 |
| 初回の設定適用の手順と欄。断ったときと途中で失敗したときに何が残るか | なし | CP-1 の初回の設定適用、setup-0、setup-1.1、setup-1.2 |
| 普段の使い方。global は run の後も最後の依頼元の管理形のまま残り、手で使う agy にも効く | 「設定層の根拠と限定cohort（§6）」の節（proof・期限・論理 template・`permission_root`・全コマンドの拒否・アカウント・一時保全・pool）。今も正しい記述（token 使用量、admin 候補の不存在と子の自動更新の無効を毎 run 確かめ、固定の project で起動すること、workspace が cwd・lock・差分・会話の単位であること）は残す | CP-1 の普段の使い方、ADR の consequences、葉 CP の「毎 run 残す照合」 |
| 許可コマンドの一覧（1.）と、それぞれの形。対象にできない path | 「許可テンプレート」の節（`permissions.expected_rules` は消えた） | CP-1 の一覧、managed-2、葉 CP の「読み取り専用コマンドの許可」 |
| 設定を元に戻す方法 | なし | CP-1 の元に戻す方法、CP-6 |
| 版が上がって止まったときの再確認。受理版の定数は `output_contract.py` の `CONTRACT_VERSION` | 「会話・並列・成果」の版確認の段落の、モデルと実測の記述と「現版5UC完了は別途実機検証する」 | CP-1 の再確認、CP-7 |
| 記録は、新しい一時 file（0600）からの置換で書く | 「会話・並列・成果」の、`os.open` で作り既存の mode を直すという記述と、「成果の採用判断は…」の段落の、撤去した adoption API と支持cohort | `atomic_record_write.py`・`runtime.py` |

### 3.2 2つ以上の文書に書く（README に全部、ほかには役割の判断に要る分だけ）

「担当」は `.ai/agents/agy-delegate.md`、「SKILL」は `.ai/skills/agy-delegate/SKILL.md`。

| 書く文書 | 書くこと | 消す・改める今の記述 | 出所 |
|---|---|---|---|
| README・担当 | 依頼元の制限と案内。依頼元と distro に使える文字 | 担当の「実在 workspace」であればよいとする記述 | CP-2、managed-1 |
| README・担当・SKILL | 書かせられない場所: 一覧 E（README・担当）と G（3つとも）、根拠、素案を書かせる場所、G で閉じない経路 | SKILL の、書込許可は workspace 全体で corpus だけを除くという記述。担当の「設定は…を必要とする」と UC-3 | CP-3、葉 CP の「実行面 E」「指示文 G」 |
| README・担当 | コマンドを実行したかは、agy の応答でしか分からない | なし | CP-4 |
| README・担当 | 標準ライブラリと同名の file などの残り経路 | なし | CP-5 |
| README・担当 | 複数の依頼は1件ずつ。lock は待たない。同時実行は #891。起動の前に止まった run の後は、同じ会話 ID で依頼し直せる | README の `--max-concurrency`・`run_parallel`・待機の上限・`workspace_lock_timeout` の段落。担当の「継続・並列・画像」の2つ目の段落と、UC 表の「有限並列」 | CP-8 の並列と lock、葉 CP の I10 |

### 3.3 README のほかの、1つの文書だけを直すこと

| 文書 | すること | 出所 |
|---|---|---|
| 担当 | 「現在の利用制約（運用状態の正本）」の本文の全部（1.3.3 の実測、全層の未確認、「子プロセス未起動で停止する」、解禁の条件）を、今の支持範囲に書き換える。見出しの言葉は残す | CP-8 の「現在の利用制約」 |
| 担当 | 許可は run が依頼元ごとの管理形に切り替えることと、`setup` は主文脈だけが使うことを書く。「実行前と権限境界」の、全層と合成規則の特定、「設定はオーナーが手で適用し」、deny・ask・allow の優先順位と、「起動契約」の `--settings`（2か所）を消す | CP-8 の権限境界・設定・「担当は setup を使わない」 |
| 担当 | 「返却」の「層合成…の未確認事項」と「#607 の撤去前には…引き渡す」を消す | VD の U5 (2)（撤去は 2026-11-29 に済み） |
| SKILL | 渡す入力から「適用設定の根拠」を外し、workspace を linked worktree の root にする。「設定検査は…設定を変更しない」を改める（run は global の permissions を書く）。「根拠と引渡し条件は rationale」を ADR への参照に、done の「設定合成未確認」を今の残余リスクに改める | CP-9 の SKILL |
| `.claude`・`.codex` の agents と、`.claude`・`.agents` の skills の入口4件 | 今の記述に食い違いは見つからなかった。共通本文を書き換えた後に読み直し、ずれた所だけ直す | CP-9 の入口 |
| `docs/methods/agy-runtime-cohort-628.md` | 短い本文にし、旧本文を `.ai/rationale/agy-runtime-cohort-628.md` へ移す | CP-10 の cohort-628 |
| `docs/methods/agy-runtime-evidence-628.md` | 冒頭に1行足す。7行目が末尾の表を「現在の支持範囲」と呼ぶので、それも #628 の時点のことだと分かる文にする | CP-10 の evidence-628 |
| `.ai/rationale/agy-delegate.md` | 3.1〜3.4 で消す記述のうち、経緯（決定の理由・却下案・過去の実測）を移す。移し方は `.ai/rationale/README.md` の3つの規律 | CP-11 |
| `agy_delegate/managed_surfaces.py` の docstring | G の一覧を写す文書に SKILL を足す（定数は変えない） | CP-3 |

### 3.4 `.ai/troubleshooting/agy-delegate.md` に、理由ごとの回復を置く（CP-9 の troubleshooting）

今の本文から消すのは、「設定欠落・競合はオーナーが手で修正する」、層別の理由と `settings_permission_merge_unverified`・`launch_environment_unverified`（今の code は返さない）、最後の2段落（#607 への引渡しと r4 の成績）。D0・診断記録・rollback の記述は今も正しい。

回復が出所にある理由:

| 理由 | 出所 |
|---|---|
| `agy_run_lock_busy`・`workspace_lock_busy`・`agy_process_still_running`（手で動かしている同じ `agy.exe` でも出る） | 葉 CP の failure_behavior |
| `workspace_is_main_worktree`・`workspace_not_linked_worktree` | setup-1（出力の `guidance`） |
| `workspace_missing`・`workspace_contains_other_worktree`・`settings_executable_*`・`settings_profile_layout_unsupported`・`settings_backup_*`・`settings_baseline_*`・`settings_project_*`・`settings_shared_*`・`settings_global_unreadable_or_invalid`・`settings_global_credits_not_disabled`・`settings_global_differs_from_backup`・`settings_global_write_unverified`・`settings_global_other_members_changed`。`setup` で出た `settings_global_write_failed` | setup-2〜setup-13（`run`・`inspect` で出たときも同じ） |
| `run` で出た `settings_global_write_failed`・`settings_global_changed_during_run`・`executable_identity_mismatch`・`executable_identity_unverified`・`windows_binding_unverified`・`agy_version_unverified_or_mismatch` | flow-1〜flow-5 |
| `permission_path_invalid`・`workspace_path_unstable_on_windows`・`worktree_metadata_unreadable`・`executable_unavailable`・`agy_run_lock_unavailable`。home を引けないとき | flow-6、managed-3、lock |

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
- `.ai/guidance/common.md`・`.claude/rules`・`.claude/hooks` は変えない（CP の oos）。code の定数は変えず、文書を合わせる。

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
