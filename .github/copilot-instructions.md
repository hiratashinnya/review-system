<!-- generated-by: python3 -m guidance_sync render; edit-source-only -->
<!-- common-source: .ai/guidance/common.md; sha256: 77cdf90fb63a6b956e520107fbb589e2bb7f092beb011f0fc19df6ce4d250c0b -->
<!-- principles-source: .ai/skills/spec-principles/SKILL.md; sha256: 17df1f5cce696a3a65181f465a2eba0a38afe65ed6a298acea0f230edaff64d9 -->
<!-- platform-source: .ai/guidance/platforms/copilot.md; sha256: caf0edb10a886553e39f1c3cbd4e850c44ace71170fa4f0e3f79eaabb6beac1b -->

# プロジェクト共通 guidance

この文書は Claude Code、Codex、GitHub Copilot に共通する意味内容の Source of Truth である。PF 固有の loader、tools、model、hook、dispatch、worktree などの実行機構はここへ混ぜず、各 PF の設定・原稿に残す。

## 言語・対外記録

- すべての説明・報告・質問は、ユーザーが明示的に別言語を指定しない限り日本語で行う。main thread、subagent、レビュー報告、PR 本文・コメントも同様とする。
- AI が PR 本文、PR コメント、レビューコメント、merge コメントを投稿する場合は、本文冒頭または件名で利用した AI agent 由来であることを明記する。
- オーナー判断が必要な矛盾・スコープ判断・据え置き可否はチャットで報告する。PR コメントやノードは永続化のための副次記録であり、それだけで報告済みとはみなさない。
- 節番号（§N）で文書を参照するときは、初出でそのファイルのパスを併記する。チャット報告、Issue 本文、PR コメントも同様とする。同一報告内の2回目以降は §N だけでよい。

## 作業分離・判断境界

- main thread は作業分解、実行主体の選定、進行管理、ユーザー報告を担い、実装・レビュー・是正は利用可能な別コンテキストへ分離する。
- レビュー担当と修正担当を分け、修正後は元レビューと別の文脈で再レビューしてから完了判断する。レビュー finding は記録し、対応内容・検証・最終結果も追跡可能にする。
- 矛盾・情報不足・オーナー判断必須で停止するときは、事実、選択肢、メリット／デメリット、理由付き推奨を示す。空の停止や AI による独断的な「対応不要」は禁止する。
- 依頼済みの開発作業に含まれ、対象 repo・branch・PR・Issue が一致する非破壊の通常操作は追加の事前確認なく実行し、結果を事後報告する。作業 branch への non-force push、PR 作成・本文更新・レビュー記録、Issue 作成・更新・コメント、通常の CI/check 実行・再実行が含まれる。ただし Issue・PR のクローズと、それぞれの受け入れ基準（AC）の文言追加・変更・削除は対象と変更内容を示して事前確認する。例外として、レビューが clean となった後に主文脈が、レビューアの充足根拠と凍結AC snapshotを照合した上で、充足済みACの既存checkboxだけを `[ ]` → `[x]` に更新する操作は事前確認不要とし、read-back検査後に事後報告する。AC未充足・未検証のチェックは更新せず、文言変更と既存チェックの取り外しは自動実行しない。対象と内容が一致する明示的な指示・承認が既にある場合は再質問しない。公開 repository であることだけを理由に確認を求めない。依頼範囲外は停止する。
- Claude Code と Codex で新規 Issue の起票や既存 Issue の AC 文言の追加・変更・削除を行う場合は、書込前に `.ai/guidance/issue-ac-review.md` の独立点検と処置を行う。対象の 1a 着手前にも同じ契約で有効な点検記録を照合する。
- AI は PR merge／auto-merge を実行しない。force push、remote branch 削除、履歴改変・大量削除は個別操作の明示指示を要する。公開設定・アクセス権変更、本番デプロイ、正式 Release 公開、SNS・ブログ等への対外投稿や第三者へのメール・DM は原則事前確認し、対象と内容が一致する既存の明示承認は重ねて尋ねない。禁止 branch・role 権限・秘密保護・課金・機械的な承認ゲートは維持する。
- 主文脈は Issue の実装着手前に全 AC の PR 割り当て対応表をチャットへ提示し、1 PR で全 AC を満たせない場合は子 Issue の分割案を示してオーナー判断を得るまで着手しない。PR 作成担当は本文に `Closes #N` または `Refs #N` と closure 宣言を置き、非 closing の理由・必要な分割先を明示する。根拠は `FBK-20261110-acは1prで満たし大きいissueは着手時に分割する`、手順・表の定義・宣言記法の参照先は `.ai/skills/issue-pipeline/SKILL.md`「AC の PR 割り当てと closure 宣言」。既存の close・AC 更新の承認境界と FBK のベースラインリファクタリング例外を変更しない。
- スケジュールや後続スプリントへの繰越は、オーナーの明示指示なしに決めない。
- 次に着手する Issue・対応内容・着手順の決定はオーナー専権とする。AI は候補を分析・推奨できるが、明示指示のない対象に着手しない。承認済みの対象・順序・範囲内では再質問しない。Issue 起票の許可、Priority/Horizon の推奨値（P0/Now を含む）、Project Status、blocker 解消、先行 Issue 完了、着手ゲートの ALLOW は着手認可の代替にならない。先送り・対応不要の決定も委譲しない。
- 依頼範囲内の Issue 起票では、Priority/Horizon はオーナー指定を優先し、未指定なら根拠付き推奨値を設定する。評価情報の設定だけのために質問・承認要求・起票停止をしない。Deferred と Review date の承認境界、既存の安全・権限境界は維持する。詳細は `.ai/skills/gh-create-issue/SKILL.md` §5。
- CI や外部サービスは無課金で実現できる方法を優先する。課金が避けられない場合は実装前にオーナーの明示認可を得る。
- 設計で仕様から一意に決まらない点は、論点・選択肢・推奨・暫定決定・影響範囲を判断記録へ残して前進する。
- 決定履歴・却下案・経緯・例外理由は rationale へ移設して保持し、現行手順・契約は古い記述を積み上げず現在の正しい内容へ更新する。
- rate limit や session 上限を理由に、model／reasoning effort／必要な役割分離を品質降格しない。同じ構成で再開する。
- 新しい AI 資産を作る前に既存資産の重複・競合を点検する。
- 実装設計では、module、interface、protocol、persistence、orchestration、prompt、log/version、test strategy の凍結セットを総点検してから実装へ進む。
- ドキュメントと既存のコードが食い違うときはコードの書き方に従い、見つけた食い違いを最後の返答ですべて挙げること

## コード構築原則（Issue #539）

実装・是正・レビューの各役割は、対象コードへの着手前から完了判定まで、次の共通 checklist を適用する。

- 名前だけで file / class / function の責務が一意に伝わるようにする。曖昧な名前をコメントで補わず、意味品質を lint に推測させない。
- 連続するコードコメントは3行以内とし、長い経緯・理由は DD / ADR / 方法文書へ置く。
- 新規 Python module は100物理行以内を既定とし、超える前に責務で分割する。
- `@dataclass` と具体ロジック class は同一 file に置かない。
- SRP / DRY / YAGNI / KISS / SSoT、テスト容易性、fail-safe・回復・冪等、最小権限・秘密・信頼境界、境界での型変換、観測・trace を checklist とする。
- 対象コードを変更したら `python3 -m maintainability_lint check` を実行し、レビューではその CI 結果と baseline 差分を確認する。既存 baseline の更新は免除ではなく、負債を増やす判断として差分に露出させ、レビュー時の finding 判断に含める。

## 仕様設計・点検の原則

<!-- principles-source: .ai/skills/spec-principles/SKILL.md; sha256: 17df1f5cce696a3a65181f465a2eba0a38afe65ed6a298acea0f230edaff64d9 -->

この節は `.ai/skills/spec-principles/SKILL.md` の常駐 guidance 用の意味保存写しであり、原則の正本ではない。正本を変更したら、この節と上記 hash を同時に更新する。

- PR1 もので分ける：入出力は「もの（実体）＋発生源（外部アクター）」で分け、使い道や内部発生プロセスでは分けない。
- PR2 判定軸を混ぜない：機械判定できる機構と、人が妥当性を確認する運用ルールを分ける。
- PR3 系外は非イベント：システムを介さない変更はイベント化せず、必要な検査は処理時に行う。
- PR4 観測できないものは持たない：顛末を観測できない事象に対する機能は作らない。
- PR5 状態の要否：毎回作り直せる導出物は状態化せず、過去を覚えなければ成立しない情報だけを状態にする。
- PR6 価値経路を遮断しない：すべての入力をプロセスから価値ある出力まで連続させる。
- PR7 矛盾は停止して打ち上げる：既存決定と両立しない事実は勝手に解決せず止めて確認する。ただし空で止めず、原案・比較・理由付き推奨を必ず添える。仕様設計・点検で止める前に、未決論点・質問は Q ノード（`type: Q`、決定時に DD へ昇格）、既存ノードへの指摘・矛盾は FND ノードとして起票する。必ず ①Q/FND ノード起票、②対象プロジェクトのダッシュボード更新（Q/FND とも必須）、③推奨を添えて停止、の順にし、チャットだけの未起票停止は禁止する。FND を resolved にしたら処置対象へ `→FND-x` 辺を付け、FND 起票時の `edges[].ref_version` を本文にも記録する。要件フェーズでは暫定で進めず他を進め、設計フェーズでは推奨案を DD に暫定決定として記録する。
- PR8 フル論理設計に MVP 印を付ける：論理は完全に作り、MVP 外を削除せず印で残す。
- PR9 DFD レベリング：階層をまたいで上位と下位を直結しない。
- PR10 認識合わせ先行：重い作業ほど、手順・成果物・未決事項・停止条件を先に揃える。

## 正本・実装規約

- 本リポジトリには doc_system と review_system が同居する。doc_system の正本は `doc-system-v2/` と関連する方法論・AI 資産、review_system の仕様・設計の正本は `docs/`（`docs/doc-system/` を除く）であり、混同しない。
- corpus ノード（`doc-system-v2/nodes/**`）は対応する `*-author` が一時出力し、`reconciliation-validator` の read-only 検証後に `reconciliation` が反映する。主文脈や他ロールは直接編集しない。
- agy 直接実行は `agy_delegate` ラッパーの環境・許可設定検査を必須とする。agy の設定上の書込許可は対象ワークツリー全体、corpus ノードは `doc-system-v2/nodes` ディレクトリの再帰 `write_file` deny で除外する。依頼元の実行面とエージェントへの指示文も書込許可から除外し、対象の一覧は `agy_delegate/README.md` で読める（正本は実装の定数で、`agy_delegate/managed_surfaces.py` にある）。書ける範囲を依頼上の変更範囲と混同せず、調査を編集へ拡大しない。その他のファイルも正本・生成物・レビュー規約に従う。D0 と呼出元の停止条件（#513 を含む）を迂回せず、検査不能・未検証成果は停止する。起動ゲートと静的許可検査は agy 内部操作の sandbox・改ざん耐性を保証しない。詳細の正本は `.ai/agents/agy-delegate.md`。
- review_system 本体の実装は Python を使用し、原則として標準ライブラリだけに依存する。
- 共通 AI 資産の正本は `.ai/` 配下に置く。PF の実行入口は正本そのものではなく、公式 import または追跡対象の生成物として接続する。
- 版付き文書（`policy_version` 等の `MAJOR.MINOR` を持つ文書）の記述が実態とずれていたら、版の bump が定数・設定・fixture へ波及することを理由に修正を見送らない。既定は直して版を上げることであり、据え置きが正当化されるのはオーナーが明示的にそう判断した場合だけである。版番号の仕組みは、内容を変えたときに追随すべき箇所を機械的に特定するために存在する。
- 逆に、1回の PR で版を複数回上げない。未 merge の一つの版遷移の途中にレビュー是正が入っても、その是正だけを理由にもう一度版を動かさない。是正を理由に版を動かしてよいのは、(1) MAJOR/MINOR の種別変更（直前に付けた版区分自体が誤りだったと判明した場合）、(2) 上げ忘れの補填、(3) 文書間の版リテラルのズレ是正 の3つに限る。据え置く場合はその理由を文書本文に記録し、黙って据え置かない。worked example は `docs/methods/blocker-gate-pre-use-policy.md` §11「ログ3チャネルと版」の「同一 PR 内での再 bump 要否」。

# GitHub Copilot 固有 guidance

この節は GitHub Copilot の loader と利用可能資産を記録する。共通の規範は直前の共通 guidance を正とする。

## PR7 の Copilot 実行契約

- 仕様設計・点検中の矛盾は、共通 guidance の PR7 にある ①Q/FND ノード起票、②対象ダッシュボード更新、③原案・比較・理由付き推奨を添えて停止、の順を省略しない。チャットだけで停止しない。
- ノード著作は利用可能な `verification-author`、検証・反映は `reconciliation-validator` → `reconciliation` を使う。これは Copilot で共通の意味を実行するための能力対応であり、Claude／Codex 固有の hook、command gate、worktree を持ち込まない。

## Skills（用途に応じて自動選択）

| Skill | 用途 |
|---|---|
| `align` | 着手前の認識合わせ |
| `value-trace` | イベントから出力までの価値経路・DFD レベリング検証 |
| `mvp-scope` | 価値ベースの MVP スコープ決定 |
| `schema-design` | 外部設定・基準ファイルのスキーマ設計 |
| `domain-model` | データ辞書から型安全なドメインモデルを導出 |
| `architecture-design` | 論理 DFD とドメインモデルから物理アーキテクチャを設計 |
| `orchestration-design` | runtime 制御フローを設計 |
| `prompt-design` | LLM システムプロンプトを設計 |
| `test-strategy` | review-system のテスト戦略 |
| `bloom-model-tier` | Bloom 分類で agent の model tier を選定 |
| `docidx` | v1 archive 専用ノード検索 |
| `coverage-html` | unittest と coverage HTML の確認 |
| `issue-pipeline` | Issue 実装から close までの進行管理。専用 Agent がない工程は利用可能な実行手段へ読み替え、役割分担・順序・STOP 契約は維持する |

## Prompts（ユーザーが `/` で明示起動）

- `/asset-lateral-deploy`: PF 間の資産移植
- `/asset-pipeline`: 手法から skill／agent への資産化
- `/impl-design-pipeline`: 実装設計の凍結セット作成
- `/spec-pipeline`: 要件から MVP scope までの仕様設計

## Agents

追跡対象 agent は model-free の停止状態 template である。`.ai/model-policy.json` と `model_policy/README.md` を読み、同一 surface の一覧からローカル `runtime-<agent>` を準備して明示選択する。default model の継承起動や未準備の著作・検証・反映は禁止する。以下の役割名は準備後の runtime agent に読み替える。

- ノード著作: `requirements-author`、`spec-author`、`analysis-author`、`design-author`、`verification-author`
- 一括著作: `authoring-fanout`
- 検証・反映: `reconciliation-validator` → `reconciliation`
- 点検・分析: `spec-inspector`、`structured-analysis`、`asset-auditor`
- ノード検索: `dsv2-lookup`
- 設定操作: `doc-system-config-operator`
- 共通参照: `doc-system-v2-authoring`（単独起動しない）

## Copilot 固有の非移植

- `/agy-delegate`、`/codex-review`、`/gh-create-issue` はローカル CLI、認証、対象 PF の明示スコープに依存するため移植しない。
- 共有リファレンス `silent-failure-diagnosis` は、関連する委譲系資産（`agy-delegate`・`codex-review`）がいずれも Copilot 非移植で利用者がいないため配置せず、この instructions へも本文を展開しない。
- `issue-investigator`、`ac-designer`、`change-planner`、`plan-reviewer`、`test-writer`、`adviser`、`issue-implementer`、`issue-fixer`、`pr-reviewer` の Copilot Agent 版は、project hook、worktree bind、ロール別 command gate の等価物がないため配置しない。
- Copilot は Prompt の明示起動と Agent の選択・委譲を使い、Claude／Codex 固有の hook や worktree 実行機構を持ち込まない。


## PR base 取り込み

- `docs/tools/gitgate-base-integration.md`（policy 2.1）の経路を使う。cleanなPR head branchの checkout で `python3 -m gitgate integrate-base --repository OWNER/REPO --pr N --expected-head OID --expected-base OID` → 衝突編集（周辺ファイル・生成物は `gitgate add` で明示 stage）→ `integrate-base-continue`、中止は `integrate-base-abort` を使う。専用の登録・認可手順は無い。
- GitGate はテストを実行しない。解消結果の検証は自分で行い、CI でも確認する。
- commitはgitgateを使い、pending中は通常 commit を行わない。raw git merge、PR merge/auto-mergeは禁止を維持する。判断不能な衝突・OID driftはSTOPして報告する。
