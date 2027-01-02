## スキル/エージェント
マージ権限を各 AI ロールから外した経緯と理由は [rationale](../../.ai/rationale/pr-merge-permission-settings.md) を参照。
- スキル（仕様）：`/align` `/value-trace` `/mvp-scope` `/schema-design` `/domain-model` `/spec-pipeline` `/asset-pipeline`
- スキル（実装設計）：`/architecture-design` `/orchestration-design` `/prompt-design` `/impl-design-pipeline`（凍結セット）・`/test-strategy`
- スキル（横展）：`/asset-lateral-deploy`（資産の別プラットフォーム展開）
- スキル（外部委譲）：`/agy-delegate`（agy 直接実行の入口。共通本文は `.ai/skills/agy-delegate/SKILL.md`、担当手順は `.ai/agents/agy-delegate.md`。環境・許可設定の必須検査付き `agy_delegate` ラッパーのみを使う。運用状態は .ai/agents/agy-delegate.md を参照）
- スキル（外部委譲・第二意見レビュー）：`/codex-review`（Codex 公式 CLI `codex exec` への第二意見レビュー委譲の入口＝別モデルファミリ OpenAI。`agy-delegate`＝agy 直接実行/Gemini とは委譲先の機構が別・in-repo Claude のレビューは `pr-reviewer`、merge は fresh blocker report を確認したオーナーが手動で行う。cybersecurity フィルタで最終応答が `ERROR:flagged` に消える件は、観点プロンプトを最初から防御形式で書いて予防し、flag 後は再提出せず（言い換え・新規セッションでの流し直しは迂回）、所見回収を自分の `thread_id` に対応する rollout 1ファイルに限る（`silent-failure-diagnosis` D0 の例外・オーナー承認 2026-07-28・手順の正本は `.ai/troubleshooting/codex-review.md`）。Linux/WSL 専用・全外部ツリー非移植＝`asset_parity/exceptions.py` に登録済み。opus session 上限時の**追加の第二意見経路**として使える（`pr-reviewer` の同一構成での再投入を置き換えるものではなく、再投入した**上で**別ファミリの意見も取る用途））
- スキル（共有リファレンス・外部プロセス診断）：`silent-failure-diagnosis`（`user-invocable: false`＝単独起動しない。外部プロセス（委譲先 CLI・エージェント、フック、CI）が終了コード 0 などの成功シグナルを返しながら誤答・無作動・途中打ち切り・隠れた権限拒否になっている疑いを切り分ける一般則 D0〜D8。共通本文＝`.ai/skills/silent-failure-diagnosis/SKILL.md`。委譲系 agent が `skills:` でプリロードして使う共有リファレンス区分（`spec-principles` と同じ）で、`agy-delegate` は Claude の skills と Codex の共通本文必読で接続済み（運用状態は .ai/agents/agy-delegate.md を参照）。ツール固有の兆候・回復手順は `agy-delegate`・`codex-review` 側が正本で、本 skill は一般則だけを持つ。Copilot 非移植）
- スキル（Issue 運用）：`/issue-pipeline`（複数オープン Issue を implement→PR→review→owner report→オーナーによる手動 merge→close で1件ずつ完結させる repo 運用オーケストレータ。主文脈は処置順の原案作成とオーナー判断の取り次ぎ・記録、進捗管理を担い（決めるのはオーナーであって主文脈ではない）、実装は `issue-implementer`・**是正は `issue-fixer`**・レビューは `pr-reviewer` へ委譲する。model は bloom-model-tier＋リスク信号でルーブリック選定・再レビューは常に Sonnet・重い調査は agy-delegate。dev-tooling メタパイプラインで doc-system-v2 の ORC ノード化・prompt_coverage_targets 対象外＝agy-delegate と同区分）
- スキル（repo 運用）：`/branch-hygiene`（マージ済み・用済みのローカルブランチ ref を実データを失わず整理。`git fetch --prune`→`--merged`/`--no-merged` の二分→not-merged 群を PR 状態で分類（OPEN 維持／MERGED-squash 削除可／CLOSED・PR無しはオーナー判断）→判断群は `origin/main` との `git log`/`git diff --stat` で superseded 判定→分類表をチャット全文提示して停止→承認後に `-d`／検証済み `-D`。**origin ref は触らない**。**agent worktree の削除はしない**＝`gitgate`（`collect-worktree`/`worktree-release`/`worktree-forget`）と `.ai/troubleshooting/issue-pipeline.md` へ委譲（`git worktree remove`/`prune` の直接実行禁止・Issue #354）。Issue の end-to-end 運用は `/issue-pipeline`。prompt_coverage_targets 対象外＝`issue-pipeline`/`agy-delegate` と同区分）
- スキル（メタ・資産運用）：`/bloom-model-tier`（Bloom 認知分類でカスタムエージェントの `model:` ティアを選定。Lv1→haiku／Lv2-3→sonnet／Lv4+→opus）
- スキル（ノード検索・コンテキスト効率）：`/docidx`（**v1-archive 専用**。現行コーパスは doc-system-v2 のため対象外。実体＝`archive/docidx-v1/`＝`python3 -m archive.docidx-v1`・対象は `doc-system-v1-archive/`。read-only・drift は情報提示のみで判定はしない。issue #172 で `docidx/` から `archive/docidx-v1/` へ退避、共有 YAML リーダ `nodeyaml.py` は `dsv2/nodeyaml.py` へ分離）。v2 コーパスの検索・読込は `dsv2-lookup`（下記）が担う
- サブエージェント（点検・分析）：`spec-inspector`（仕様点検）・`structured-analysis`（DFD 分解）・`asset-auditor`（資産の重複/矛盾/競合監査・read-only）
- サブエージェント（ノード検索）：`dsv2-lookup`（**dsv2-native**＝`python3 -m dsv2 index` の meta.json を grep/python でフィルタ→ `Read` で本文取得、辺は `dsv2 deps`/`dependents` で関連ノードのみ取得・ダイジェスト返却＝context 圧縮。ノード内容に対し read-only・`Bash` は `dsv2` CLI 実行のみ。旧名 `docidx-lookup`・v1 専用 `docidx` との混同を避けるため issue #173 で改名）
- サブエージェント（著作・調停）：`requirements-author`・`spec-author`・`analysis-author`・`design-author`・`verification-author`・`reconciliation-validator`（read-only 構造検証）・`reconciliation`（検証合格後の書込専任）
- サブエージェント（外部委譲）：`agy-delegate`（agy 直接実行ラッパーで調査・素案・画像等を委譲。Claude は `skills:` で silent-failure-diagnosis を読み、Codex は共通本文を必読とする。環境・許可設定検査に合格しなければ起動しない。設定上はワークツリー全体の書込を認め、corpus はディレクトリの再帰 write_file deny で除外する。依頼元の実行面とエージェントへの指示文も書込許可から除外し、対象の一覧は `agy_delegate/README.md` で読める（正本は実装の定数で、`agy_delegate/managed_surfaces.py` にある）。個々の依頼の変更範囲と正本規約に従い、corpus の確定著作は author→validator→reconciliation に戻す。起動ゲートは agy 内部の各操作を検査せず、Write/Edit 非保有は書込禁止の保証ではない）
- サブエージェント（Issue 運用・`/issue-pipeline` のファンアウト先）：
  - `issue-investigator` は必要時の事実・原因・影響調査、`ac-designer` は全Issue必須の1a VD著作、`change-planner` は1a合格後の1b CP/ADR著作を担う。
  - `plan-reviewer` は1a単独と1b整合を無条件に別dispatchで審査し、`test-writer` は2a UT-TD/UT-TCのRed著作、`pr-reviewer` は2a単独と2b PRを別dispatchで審査する。
  - 2aでは構造化findingを、2bでは元IssueのAC全件判定を伴うReview Summary（finding 0件を含む）と構造化findingを取り込む。書式と照合の正本は `karte/README.md`「Review Summary」。
  - `adviser` はread-only相談役で、編集・push・台帳変更・承認・STOP解除を行わない。新rolesのctx tool付与は行わず、許可されたBash入口だけを使う。
  - `issue-implementer` は承認済み単一work unitをGreen化しcommit/push/draft PRまでを担い、新規テスト著作・mergeを行わない。
  - `issue-fixer` はレビュー指摘を受けた是正ラウンド専任で、push はできるが merge はしない。**Step 1 の診断（`karte render`→`karte append`）を経ずに Edit/Write しない**契約で（例外は PR base 取り込みの衝突解消だけ＝`.ai/agents/issue-fixer.md`「取り込みとカルテ手順の順序」）、`python3 -m karte` の診断・記録用 verb を許可される。ただし `ingest-review` は是正当事者に許さず、主文脈が実行する。fixerは `gitgate adopt-branch` で既存PRブランチへ束縛し、implementerは承認済みphase入口から成果物branchを引き継ぐ。fixerにはカルテのパスを渡さず、`--issue`/`--round` でCLI経由に触れさせる。
  - `pr-reviewer` は PR をレビューし、`### F-<issue>-<seq>` と `harm`/`harm_detail`/`severity`/`scope`/`locus`/`summary`/`evidence`/`expected`/`recheck`/`status` を持つ構造化 finding を返す（Claude Code では `tmp/_handoff/pr-reviewer--<key>.md` へ書いて自分で `karte ingest-reviewer` により取り込み、全文はチャットに返さない。Codex 経路では外側の `codex_worktree_exec` が出力を取り込み、`取り込み済み: <handoff path> (issue-N round R)` の1行と警告行を呼び出し側へ返す。Issue #375）。push と merge はしない。指摘は自分で直さず `issue-fixer` へ差し戻す。スコープ外の指摘も同じ finding 列に記録し、`scope: out` は実害判定・カルテ記録・`karte status` の verdict の免除にならない。
  - `ac-designer`・`change-planner`・`test-writer`・`issue-implementer` と `issue-fixer` はpush可能だがmergeは不可。`pr-reviewer` は push と merge の両方が不可。Claude の `.claude/settings.json` と Codex の `.codex/rules/default.rules` は直接形の merge を拒否し、両 PF の `.claude/hooks/agent-command-gate.sh` / `.codex/hooks/agent-command-gate.sh` は全ロールの shell merge 操作を判定する。hook は sandbox ではないため、プロンプト規律・レビュー分離・GitHub 側の保護と併用する。
  - 全Issue工程ロールは非対話（AskUserQuestion なし）。曖昧さは STOP で報告し、対話判断は `/issue-pipeline` 主文脈が担う（DD-22）。
- サブエージェント（Issue 起票・Claude Code 専用・Issue #632）：`gh-create-issue`（`/gh-create-issue` スキルは委譲の入口だけで、重複調査・本文整形・label/Project 判断・作成・read-back はこのエージェントが共通本文 `.ai/skills/gh-create-issue/SKILL.md` に従って実行する。主文脈のコンテキスト圧迫を避けるためで、主文脈は共通本文を実行しない）。非対話で、オーナー判断は最終応答の `QUESTIONS` で返し、主文脈が `AskUserQuestion` で尋ねて新しい key で再 dispatch する。draft 本文・preview・完了報告は `tmp/_handoff/gh-create-issue--<key>.md` に書き、SubagentStopフックは出力上限内ならチャットへ直送する。Task完了後、主文脈は `<handoff>.receipt.json` を必ずReadし、`displayed` 以外はhandoff全文をそのまま提示する（additionalContextの到達には依存しない）。hook JSON出力が9,000文字を超える場合は部分表示せずfallbackにする。Bash は専用 command gate の限定 allowlist に従う。**subcommand・全フラグ・`--repo/-R` の位置・REST/GraphQL・git の許可／拒否の正本**は `.claude/agents/gh-create-issue.md`「専用 Bash command gate の許可契約」を参照する。`project item-edit` の live 照合と `Status=Done` 拒否も同節の条件に従い、それ以外の shell command は拒否する。tools は `Read, Write, Grep, Glob, Bash` で `Task`/`Edit` を持たず、merge・close・`Status=Done` はしない。Codex／Copilot へは作らない（`asset_parity/exceptions.py` に登録）。
- **新しいスキル/エージェント/コードを作る前に `asset-auditor` で重複/競合を点検**し、新規 vs 既存変更を判断（A14）。
- 初回は `.claude/` のワークスペース信頼を受諾する必要がある。

## ノード著作の委譲ルール
ノードを著作するときは必ず対応するサブエージェントに委譲する（主文脈で直接書かない）：
- **VAL / SR / FR / NFR** → `requirements-author`
- **SPEC** → `spec-author`（1アサーション1ノード・-N枝番・無名依存辺で親 SPEC を参照）
- **ACTOR / I / O / D / P / E / TERM（用語ノードの新規作成＝分析ファセット）** → `analysis-author`
- **ORC / DS / MOD / DM / PORT / PRS / SCM / CFG / PROMPT** → `design-author`（**TERM は新規作成しない**。DM 確定時に既存 TERM へ設計ファセット＝型名/定義モジュールを追記更新する・1用語1ノード共有・#87）
- **TD / TC / TR / VERIFY / FND / DD / Q / PEND** → `verification-author`
- **著作後の構造検証（read-only・VALIDATION_OK/ROLLBACK）** → `reconciliation-validator`
- **検証合格後の self_fix 適用・本ファイル確定書き込み** → `reconciliation`

各著作エージェントは `tmp/<sprint>/<parent-id>.md` に出力する。**2段で確定する**：`reconciliation-validator`（read-only 検証→`VALIDATION_OK`/`ROLLBACK`）→ 合格なら `reconciliation`（self_fix 適用＋本ファイル書込＋tmp 掃除）。ROLLBACK 時は writer を呼ばず著作エージェントを再起動する。検証と書込を分離した理由＝validator は Write/Edit を持たず**構造的に本ファイルへ書けない fail-close**を保証（DD-22）。

- **委譲時のインプットは最小化**：**作業を特定するのに必要な情報**（関連ノードの ID、新規著作か既存更新かの別、対象範囲など）は委譲時に渡してよい。一方で**分析・推奨はサブエージェントに任せ**、主文脈で先回りして分析結果・推奨・本文を作り込んで渡さない。※これは委譲（author/分析）への入力規律。判断を仰ぐ FND/Q の**本文**は別物で、そちらは「ID だけで投げず本文で説明してから判断を仰ぐ」（オーナー向け説明）を維持する。
- **共通指示は一時ファイル経由でコンテキスト節約**：サブエージェント呼び出しを複数回行うとき、共通となる指示部分は `tmp/<sprint>/` 等の一時ファイルに書き出して各呼び出しから参照させ、呼び出しごとに同じ指示を展開しない。

### 戻り値のハンドオフ規約（write 権限の有無で分ける・2026-07-28）
context-mode プラグイン（グローバル導入）が全 subagent 呼び出しに `<artifact_policy>`（成果物はファイルに書き、
パスと1行要約だけ返す）を注入する。**これを潰さず、受け渡し方を合わせる**方針で統一する。

- **write 権限があるエージェント（`*-author` / `structured-analysis` / `reconciliation` / `doc-system-config-operator` / `issue-implementer` / `issue-fixer`）**
  → 呼び出し元へ返す項目を **`tmp/_handoff/<agent>--<key>.yaml`** に Write で書き、チャットには
  **`HANDOFF: <path>` ＋1行要約だけ**を返す。項目は従来の戻り値と同一（スキーマは各 agent.md の「ハンドオフ」節）。
  **呼び出し元は必ずこのファイルを Read して判断する**（1行要約だけで判断しない）。
  **例外＝`gh-create-issue`（Issue #632）**：成果物がオーナー向けの本文（`.md`）で、SubagentStop フックが
  チャットへ直送するため、呼び出し元は Read せず再掲もしない。判断に要る最小情報は最終応答の
  `QUESTIONS`／`STATUS` だけで受け取る（詳細は上記のエージェント記載と `.claude/hooks/README.md`）。
  **例外＝`pr-reviewer`（Claude Code・Issue #375）**：書込みは `tmp/_handoff/pr-reviewer--<key>.md` だけが
  PreToolUse フック（`issue_start.phase_tool_gate`）で通る。Claude Code 経路はレポート全文を本人が
  `karte ingest-reviewer` で台帳へ取り込み、呼び出し元は Read せず handoff path・判定・1行要約で進める。
  Codex 経路は外側 wrapper が取り込み、`取り込み済み: <handoff path> (issue-N round R)` の1行と警告行を返す。
  `tmp/` は gitignore 済み。`tmp/_handoff/` は `reconciliation` の tmp 掃除（`tmp/<sprint>/<parent-id>/`）の対象外
  （掃除は `python3 -m dsv2 clean-tmp <path> --apply` が保護名 `_handoff`・`_karte`・`_worktree`・
  `_feedback` を構成要素に含むパスを機械的に拒否する＝`dsv2/cleantmp.py` の `PROTECTED_DIRNAMES`。
  `_karte`＝是正ループの診断カルテ置き場（Issue #307）、`_worktree`＝worktree 所有台帳の置き場
  （Issue #309）、`_feedback`＝オーナー判断フィードバック台帳の下書き置き場（Issue #522・確定前の
  オーナー逐語は後から再構成できない）も同様に掃除対象外）。
  - **`<key>` は呼び出しごとに一意にする**：`authoring-fanout` は各 author へ `target_key`
    （**呼び出しごとの nonce**＋親＋型＋連番）を、`reconciliation` へ `batch_id`（sprint＋layer＋同じ nonce＋先頭親）を
    採番して渡す。親 ID だけをキーにすると、同一親の複数 target や `parent_id` 空の新規ルートが並列で走ったときに
    **同じファイルを上書きし、片方の結果が失われる**。nonce が無い決定論的採番だと、`(親, 型, 連番)` が偶然一致する
    **別バッチ**との衝突も同じ形で結果を失う（issue #278）。nonce は**バッチ内で共有する**（target ごとに振ると
    同一 target の二重ディスパッチ検査が効かなくなる）。
    **再試行の冪等性は nonce ではなく `retry_of` の明示で担保する**：失敗した target をやり直すときだけ、
    呼び出し元が `retry_of: <前回の target_key>` を渡して同じキーを再利用させる（新規著作では渡さない）。
  - **worktree をまたぐ場合も、呼び出し元が渡すのは「作業ツリールート相対」のパス**（`issue-implementer` /
    `issue-fixer` の `handoff_path`・Issue #323）。isolated なエージェント（`isolation: "worktree"`）は
    ハーネスに作業ツリー外への Write を機械的に拒否されるため、呼び出し元のワークツリーの絶対パスへは
    そもそも書けない。相対パスなら定義上つねに自分の作業ツリー配下へ解決されるので、別ワークツリーを
    指す誤誘導が検査ではなく構造で消え、isolated / 非 isolated のどちらの構成でも同じ契約が成立する。
    **回収は「エージェントが書けた絶対パスをチャットで返す」ことで行う**（呼び出し元は isolated ではない
    のでその絶対パスを Read できる）。ファイル名の採番権は呼び出し元に残す（`<key>` 一意化＝上記）。
  - **入力として渡すのは「呼び出し先が新規に書き、呼び出し元が回収する成果物」のパスだけ**
    （`handoff_path`）。**呼び出し元が既に所有している共有台帳**（カルテ `tmp/_karte/issue-<N>.md` 等）は
    **パスを渡さず識別子（`{issue, round}`）だけを渡し**、所在解決は台帳 CLI 側の
    `main_worktree_root()`（linked worktree からメインへ収束する導出）に一本化する。
    理由＝パスを渡すと「別 worktree・別 Issue の台帳を掴む」脅威が生まれ、受け手側に完全一致検査を
    背負わせることになる。渡さなければその脅威は検査ではなく構造で消える（#323 が `handoff_path` で
    採った考え方の対称形）。#323 の「パスの決定権は呼び出し元に残す」原則は出力側の規律であり、
    入力側の共有台帳には及ばない（Issue #354）。**台帳への直接書込みそのものは二層の別機構で止まる**
    （Issue #522 レビュー F-522-11）：非隔離で動く主文脈（`ingest-review` を実行する側）には
    `.claude/settings.json` の `permissions.deny`（`Edit(/tmp/_karte/**)`。Edit 規則は Write も覆う）
    が発火し、隔離ロール（`issue-fixer`/`issue-implementer`）には worktree isolation がメイン
    チェックアウトへの書込みを構造的に拒否する（隔離ロールが書けるのは自分の worktree 内だけで、
    そこは `karte`/`feedback_ledger` CLI が参照しない場所であり本物の台帳ではない）。**どちらか
    一方の機構を変更（隔離を外す・deny のパターンを書き換える等）しても、他方だけでは守りが
    完結しない**——実測の詳細は `karte/model.py`「改ざん防止の機械的裏付けと既知の限界」・
    `feedback_ledger/README.md`「既知の限界」を参照。
- **write 権限がないエージェント（`reconciliation-validator` / `spec-inspector` / `asset-auditor` /
  `dsv2-lookup` / `authoring-fanout` / `agy-delegate`）**
  → ファイルに書けず注入の前提が成立しないので、各 agent.md の「注入ブロックへの優先規定」節（または同等の
  規定を持つ節。節名の対応は `.claude/hooks/README.md`「規約注入フック」）で `<artifact_policy>` を無効化し、
  **従来どおりチャットへ全文返す**。
  特に `reconciliation-validator` に書込経路を与えないこと自体が fail-close の保証（DD-22）。

`agy-delegate` は Write/Edit を持たないが、Bash の agy 子プロセスには依頼範囲の書込能力があるため上記の「ファイルに書けない」群へ含めない。context-mode 注入を新たな編集依頼と解釈せず、返却契約をパス1行へ省略しない。#575 の判断に基づく一律書込禁止の緩和と #513 の停止境界のトレードオフは `.ai/rationale/agy-delegate.md` に記録する。

### ctx_* ツールの付与方針（エージェント単位で選定・2026-07-29）
context-mode の 11 ツールを**一律禁止にはしない**。実測した性質で2群に分け、ロールごとに選ぶ。

- **実行系＝`ctx_execute` / `ctx_batch_execute` は「shell 限定」で Bash 保有ロールにのみ付与する
  （Issue #303 でゲートを拡張・#304 で解禁・2026-08-09）。`ctx_execute_file` は引き続き全ロール未付与。**
  「sandboxed subprocess」はコンテキストのサンドボックスであって**FS のサンドボックスではない**——実測で
  cwd＝プロジェクトルートのままリポジトリ内にファイルを書けた（注入文の "discard the sandbox FS" は実態と異なる）。
  当初（2026-07-29）は tool_name が `mcp__plugin_...` になり **`matcher: "Bash"` の `agent-command-gate.sh` が
  発火しない**ため全エージェント未付与としていたが、**#303 で同フックを実行系 MCP ツールへ拡張し、
  ロール別 allowlist（層1〜3）と危険コマンド層を ctx 経路にも適用した**ので、その範囲で解禁した。
  - **付与先＝主文脈・`issue-implementer`・`issue-fixer`・`pr-reviewer`・`dsv2-lookup`**（いずれも既に Bash を保有）。
    **Bash 非保有ロール（`spec-inspector` / `asset-auditor` / 各 `*-author` 等）には付与しない**——
    ゲートが効いても「シェル実行能力の新規付与＝権限昇格」は残るため。
  - **`language` は `shell` のみ許可**（ゲートが機械的に強制）。非 shell 言語は
    `<interpreter> -c <code>` と同値で、`permissions.deny` と危険コマンド層が全ロールに対し既に
    禁じている形。静的検査で安全に扱えない（複数のサブプロセス起動 API・文字列結合・eval で
    トークン一致を自明に回避できる）ため、コードではなく**言語そのものを allowlist で絞る**。
  - **gated ロール（`issue-implementer` / `issue-fixer` / `pr-reviewer`）は層1〜3 が ctx 経路にもそのまま掛かる**——
    push/merge の非対称は維持され、**シェル記号（パイプ等）も deny される**。出力の絞り込みは
    シェル記号ではなく **`ctx_batch_execute` の `queries` / `ctx_execute` の `intent`** で行う。
    また gated ロールは **`cwd` の明示指定が deny**（省略時は context-mode がプロジェクトルートを補う）。
  - **未知の MCP ツール名・入力形が読めない呼び出しは全 agent_type で fail-close（deny）**。
    Bash 経路の非ゲートロール fail-open（既存ワークフロー救済の例外）とは意図的に非対称。
  - **rtk フック（`matcher: "Bash"`）は ctx 経路では依然発火しない**——統制ではなくトークン節約
    プロキシなので解禁可否には影響しないが、ctx 経由ではその節約が効かないことを認識して使う。
- **検索系＝`ctx_search` / `ctx_index` は「リポジトリを変更しない」ので、多数ファイルを読むロールに付与する。**
  実測でリポジトリ（作業ツリー）へは一切書かず、KB は `~/.claude/context-mode/` に隔離される。付与先は
  `dsv2-lookup`（ノード横断検索が中核業務）・`spec-inspector`・`asset-auditor`・`reconciliation-validator`・`pr-reviewer`・
  `issue-fixer`・`issue-implementer`（経緯は [`.ai/rationale/issue-fixer.md`](../../.ai/rationale/issue-fixer.md) を参照）。
  **付与の根拠は「リポジトリに書かない」ことであって「read-only だから」ではない**——`ctx_search` は読取専用だが、
  **`ctx_index` は read-only ではない**（`readOnlyHint: false` / `idempotentHint: false`。同じ内容でも呼ぶたびに
  永続 FTS5 ストアへ追記される＝非冪等）。`reconciliation-validator` の DD-22 fail-close が保たれるのも
  **リポジトリ（`doc-system-v2/**`・tmp）へ書けないから**であり、KB への書込はその保証と無関係。
  運用上は**同じ対象を無駄に再 index しない**（既に index 済みの source があればそれを `ctx_search` で引き、
  対象が変わった/初回のときだけ `ctx_index` する）。
- **`ctx_fetch_and_index`（ネットワーク送信）・`ctx_purge`（KB 破壊）・`ctx_insight`（外部ダッシュボード起動）・
  `ctx_upgrade` / `ctx_stats` / `ctx_doctor`（運用系）は subagent に付与しない**——主文脈が扱う。

この方針を変えるとき（例：付与先ロールを増やす・`ctx_execute_file` を解禁する・非 shell 言語を通す）は、
**先に `.claude/hooks/agent-command-gate.sh` 側の統制を手当てし、付与は別 PR にする**——
付与が先行すると、ゲート未対応の面が素通しになる状態が生まれる（#303→#304 はこの順序で実施した）。
**ただし `ctx_search`/`ctx_index` のような `agent-command-gate.sh` のゲート対象外の検索系ツールへの
付与先追加は、本規定の対象外とする**（経緯は [`.ai/rationale/issue-fixer.md`](../../.ai/rationale/issue-fixer.md)
「検索系ツールへの付与先追加がゲート側の手当てを要さない理由」を参照）。静的検査の限界は Issue #129 と同じ制約を受ける。**ゲートは sandbox ではない**——
`agent_type` の詐称・ハーネス外の実行経路・許可されたテストランナー経由の任意コード実行は閉じきれないので、
プロンプト規律・レビュー分離・GitHub 側のブランチ保護との併用が引き続き前提。
