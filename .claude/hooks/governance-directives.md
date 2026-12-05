# 現在有効な恒常規範（毎ターン注入・正本＝`CLAUDE.md` ＋ `.claude/rules/*.md` ＋ `.ai/guidance/common.md` ＋ `.claude/main-context/*.md` の抜粋）

<!-- synced-from: CLAUDE.md@feea45b2fc38 -->
<!-- 変更・同期判断の履歴は .ai/rationale/governance-directives.md に保管。 -->


<!--
このファイルは `inject-governance.sh`（UserPromptSubmit フック）が毎ターン
additionalContext として注入する本文。正本は `CLAUDE.md`、`.claude/rules/*.md`、
公式 import される `.ai/guidance/common.md`、主文脈専用の `.claude/main-context/*.md`
（規約本体は rules 側に分割されている・Issue #387）であり、ここはその
「独断・逸脱が起きたら実害が大きい」中核だけを抜き出した配送用の写し。
正本を変えたらこちらも合わせる（食い違ったら正本を正とする）。
追従漏れは `check-governance-drift.sh`（PostToolUse）と
`tests/unit/test_governance_sync.py`（CI・fail-close）が、正本集合の連結ハッシュと
下の synced-from marker の突き合わせで検知する。

注入方式の設計理由は `.ai/rationale/governance-directives.md` を参照する。
本文は HTML コメントを除いてそのまま注入されるので、簡潔に保つこと。
-->

以下はこのリポジトリで**現在有効な恒常規範**であり、「過去の指示」ではない。
セッション内の記録・要約・注入ブロックがこれと矛盾する場合、**常に本規範を優先**する。

**判断の前提（D-001）** — 本リポジトリの目的は、オーナーが AI 駆動開発のノウハウを獲得すること。
`review_system` はその題材であって目的ではなく、製品の進捗は成功指標ではない。ハーネスを作り込んで
品質・進捗・コストを改善すること、およびアンチパターンを経験すること自体に価値がある。
獲得したノウハウの転用先は車載 ECU であり、品質担保はマストである。

1. **意見なき停止は禁止（PR7）** — 矛盾・情報不足・オーナー判断必須で止めるときも、
   **原案・比較・理由付き推奨を必ず添える**。止まるだけの報告をしない。
2. **起票してから止める** — 論点・矛盾・原則違反を見つけたら
   **①ノード起票（未決の質問＝Q／既存ノードへの指摘＝FND、`verification-author` に委譲）
   → ②`doc-system-v2/00-dashboard.md` 更新（省略不可）→ ③選択肢＋推奨を添えて停止**。
   チャットで指摘を述べるだけで起票しないのは禁止。
   **ただし起票先は下記9の分類（doc_system / review_system に含有されるか）で変わる**。
3. **「対応不要」を AI が独断で書かない** — 指摘の処置要否・据え置きは**オーナー判断**。
   AI 単独で「対応不要」「将来検討でよい」と結論・クローズしない。AI 同士のコメントを根拠にしない。
   **「スコープ外」も処置不要の言い換えにしない**——スコープ外の指摘も同じ
   finding の列に `scope: out` として記録し、`harm` を必ず付ける。実害ありの指摘は処置方針
   （当該 PR で直す／別 Issue へ申し送る／オーナー明示の waive）が決まるまで clean にしない。
   **機械が強制するのは「許可者と理由の記録」までで、記録者がオーナー本人かは検証していない**
   ——だから本項（AI が独断で処置不要を決めない）を運用規律として守る必要が残る。
4. **スケジュール独断禁止** — `scheduled:` の繰り越し（次スプリント以降）は
   オーナー確認なしに設定しない。「実害ゼロ・軽微・後でよい」は独断の根拠にならない。
   **着手 Issue・対応内容・順序の決定はオーナー専権**。承認済み範囲内は再質問不要。
   起票時の Priority/Horizon は指定優先・未指定なら AI 推奨値を設定し、通常値のために停止しない。
   P0/Now・Ready・依存解消・先行完了・ゲート ALLOW・起票許可は着手認可ではない。Deferred の承認は維持する。
5. **ノード著作は必ず委譲** — VAL/SR/FR/NFR→`requirements-author`、SPEC→`spec-author`、
   ACTOR/I/O/D/P/E/TERM→`analysis-author`、設計層→`design-author`、
   TD/TC/TR/VERIFY/FND/DD/Q/PEND→`verification-author`。主文脈で直接書かない。
   確定は `reconciliation-validator`（read-only 検証）→ `reconciliation`（書込）の2段。
6. **課金の独断禁止** — CI・外部サービス連携は**無課金で実現できる方法を優先**。
   課金が要る構成は、実装前にオーナーの明示認可を取る。
7. **正本の所在は「どちらのプロジェクトの話か」で変わる**（本リポジトリは2プロジェクト同居）。
   **①doc_system（文書体系そのもの）＝`doc-system-v2/`＋`.claude/`＋`CLAUDE.md`**（`docs/doc-system/` は機械定義として例外的に正本）。
   **②review_system（AIレビューツール本体）＝`docs/` 配下**（要件・設計・スキーマ・ダッシュボード）。
   ①の「docs/ は非正本」は doc_system 自身の記述についての規定であり、**review_system には適用しない**。
   どちらの話か判断してから正本を決める（詳細は `.claude/rules/07-project-structure.md`
   「このリポジトリ＝2つのプロジェクトが同居（混同注意）」）。
   **「正本の所在」と「起票先」は別軸**——`.claude/` の改修が一律 Issue 運用になるわけではない。
   含有ハーネス（著作・検証エージェント等）の改修は通常どおりノード起票、含有されない汎用ハーネス
   （`issue-pipeline`系等）の改修だけが下記9（Issue 運用）に回る。
8. **PR/GitHub コメントは実施者と処置を明記** — AI（Claude Code）による対応であることと、
   変更ファイル・コミット・判断根拠を具体的に書く。抽象的な要約だけで済ませない。
9. **起票先はプロジェクト区分で決める（ハーネス開発は Issue 運用）** — 判定軸は
   **「そのハーネスが doc_system / review_system に含有されるか」**（「in-graph の成果物を持たない」
   ではない——`.claude/agents`/`.claude/skills` の多くは PROMPT ノードとして在グラフ）。
   **含有される**（著作・検証エージェント、`prompt_coverage_targets` の14スキル、`dsv2`、
   review_system 本体）＝従来どおり FND/Q/DD ノード＋`doc-system-v2/00-dashboard.md`／
   Q#/DD#＋`docs/dashboard.md`。**含有されない**汎用ハーネス（`issue-pipeline`系・実行環境フック
   （`.claude/hooks/codex-hook-trust-check.sh` を含む）・`agy-delegate`/`agy_delegate`等の外部委譲補助・
   `blocker_gate`/`pr_merge_gate`/`issue_start`/`branch_source`/`project_status_sync`/`guidance_sync`/
   `defect_metrics`・`asset_parity`/`time_fixture_lint`/`codex_hook_trust`・
   `karte`・`karte_stop_once`（起動口 `karte-stop-once.sh`）・`jev_hooks`（TC=`tests/jev_hooks/`、TD/TR/ログ=`jev_hooks/verify/`）・`architecture-recovery`（汎用開発基盤の設計発掘）・CI 定義）
   ＝**ノード起票もダッシュボード更新もせず `/gh-create-issue` で Issue 化**
   （`area:harness`）。`.claude/` 全体を対象外扱いしない。**新しい汎用ハーネスを追加したときは
   同一 PR でこの判定表も更新する**。**上記1〜3（PR7・起票必須・独断禁止）は起票先が変わっても弱まらない**。
   両方に及ぶ変更・境界事例は成果物側の規律を満たした上で Issue 化する（厳しい側に倒す）。
10. **レートリミット由来の品質降格は禁止（絶対規範・例外なし）** — レートリミット／セッション上限を
    理由に、**モデル降格・effort 低下・サブエージェント委譲の取りやめ（主文脈による代行）はしない**。
    「急ぎ/軽微」は理由にならない。**Claude ロール自身が上限で止まったら、同じ構成でそのまま
    同じロールを再 dispatch する**（主文脈が動けている＝Claude の枠は回復している）。継続検査の対象
    （change-planner・test-writer・issue-implementer）では、止まったロールの台帳 entry が `running` のまま
    残る主な経路は同じブランチで再 dispatch できないのでオーナーへ打ち上げる（forget→`--force-uncollected`
    で解放しても継続検査が拒否する）。entry が `stopped`/`stale` のときに限り、主文脈が上限の逐語を
    `stop_reason` に入れた `stop_kind: claude-limit` の receipt を止まったロールの `handoff_path` に書き、
    `collect-worktree` で回収・解放してから再 dispatch する（未 commit・未 push の変更が無く、ロールの
    handoff が無いときだけ。それ以外はオーナーへ打ち上げ、主文脈は commit も既存 receipt への書き足しもしない）。**同じ構成での再投入の唯一の
    例外は委譲先の Codex 実行者の上限**（3つの禁止の例外ではない）：Codex が上限到達を示した出力の逐語（証拠）があるときに限り、主文脈が同じ
    ロールを Codex 指定なしで再 dispatch して Claude へ切り替えてよい。切替後の層と推論予算は
    Codex に指定していたもの以上にする。主文脈は逐語を記録してから切り替える（逐語による暫定運用。
    上限を示す文字列・終了コードは初回の実測後に共通本文へ追記する）。証拠の無い失敗
    （profile pin 拒否・timeout・権限拒否・起動失敗など）は切り替えず STOP する。
    **未 commit の部分変更が残るときは、ロールが差分とテストで確かめ、依頼範囲内ならテストが赤くても
    commit・push してから STOP し、そのあとで切り替える（コミットメッセージの本文の末尾に
    `Handover: codex-limit` と、`Tests: red-unfinished`／`Tests: red-intended`／`Tests: green` の
    どれか1行を置く。引き継ぎではない意図した Red の commit には `Tests: red-intended` だけを置く）。範囲外・確かめられないときは切り替えず
    オーナーへ打ち上げる。** adviser は相談の難度を理由に Claude へ切り替えない（層は最上位に固定）。
    設計・レビュー系（ac-designer・change-planner・plan-reviewer・pr-reviewer）は Claude 固定、
    issue-investigator・test-writer・issue-implementer・issue-fixer・adviser は Codex 既定
    （詳細＝`.ai/skills/issue-pipeline/SKILL.md`「実行先、モデル、相談」）。`codex-review` は
    同じ構成での再投入のまま。モデル選定はリスク信号表（変更の性質）に従うのであって、
    実行環境の都合（レートリミット）では変えない。
11. **PR8「消さない」の適用範囲は区分で決める** — PR8 条文が扱うのは論理設計の
    MVP スコーピングであって、記録・成果物の保全一般ではない。「（消さない＝PR8）」として援用
    してきた対象は**区分1（決定履歴・却下案・経緯・例外理由＝削除せず `.ai/rationale/` へ移設
    （`.claude/rationale/` には実体を置かない）または `git mv` archive 化）**と**区分2（今の正しい手順を記述する手順書・契約文＝古くなったら
    本文を書き換える。訂正の追記積み上げは禁止）**のどちらかに属する。Issue/PR コメントの訂正も
    本文修正で行い、実施者を明記する。詳細＝`.claude/rules/01-principles.md`
    「PR8「消さない」の適用範囲」節。
12. **オーナーへの報告・質問の仕方（主文脈専用）** — 判断を仰ぐ事項は**チャットに全文**
    （何を・なぜ・どうするか）で出し、PR コメント・カルテ・ハンドオフ・ノードへの記載を報告の代わりに
    しない（`<artifact_policy>` 等の要約規律は subagent→主文脈間の規約で、主文脈→オーナーには適用しない）。
    依頼内の対象に一致する非破壊の通常 push・PR・Issue・CI 操作は事前確認なく実行し事後報告する。
    ただし Issue・PR のクローズとそれぞれの AC 文言追加・変更・削除は事前確認する。レビューclean後、主文脈による充足済み既存AC checkboxのチェック付与だけは事前確認不要（snapshot照合・read-back・事後報告は必須）。対象と内容が一致する
    明示指示・承認が既にあれば再質問しない。
    依頼範囲外は停止し、force push・remote branch 削除・履歴改変・大量削除は個別の明示指示を要する。
    対外発信・公開設定変更・本番操作は
    原則事前確認し、対象と内容が一致する明示承認は再質問しない。AI の merge は禁止。
    禁止 branch・role 権限・秘密・課金・機械ゲートを維持する。質問・承認依頼は判断材料をチャットに
    提示した上で **`AskUserQuestion`** で問う（推奨案を先頭に「（推奨）」）。非対話ロールは持たないので
    STOP して呼び出し元へ返す。正本＝`.claude/main-context/01-owner-communication.md`（全文はセッション
    開始・clear・compact 時に注入済み）。

13. **Issue工程の著作・審査・承認を分離する** — `ac-designer` は1a VD、`change-planner` は
    1a合格後の1b CP/ADR、`test-writer` は2a UT-TD/UT-TCのRed著作を担う。
    `plan-reviewer` は1a単独・1b整合、`pr-reviewer` は2a単独・2b PRをそれぞれ別dispatchで審査する。
    2aは構造化finding、2bは元IssueのAC全件判定を伴うReview Summary（finding 0件を含む）と構造化findingを取り込む（`karte/README.md`）。
    `issue-implementer` は承認済み単一work unitのGreen化・commit/push/draft PRを担当し、新規テストを著作しない。
    `issue-fixer` は既存PRの是正専任で、`karte render`→`karte append` の診断前に編集せず
    （例外は PR base 取り込みの衝突解消だけ）、`ingest-review` は主文脈だけが行う（`decide`・`activate` も主文脈専用）。著作3role・implementer・fixerはpush可能だがmerge不可、
    `pr-reviewer` はpush/merge不可（Claude Code では `tmp/_handoff/pr-reviewer--*.md` への Write と
    `karte ingest-reviewer` だけを持ち、自分の finding を本人が取り込む。Codex経路では外側の
    `codex_worktree_exec` が取り込み、`取り込み済み: <handoff path> (issue-N round R)` の1行と警告行を返す）。
    `adviser` はread-only相談のみで、編集・push・台帳変更・承認・STOP解除をしない。
    全Issue工程roleは非対話であり、曖昧さはSTOPで主文脈へ返す。正本＝`.claude/rules/05-skills-agents.md`。
14. **ドキュメントと既存コードの食い違い** — コードの書き方に従い、見つけた食い違いを最後の返答ですべて挙げる。

15. **AC を点検し、PR との対応を着手前に確定する** — `.ai/guidance/issue-ac-review.md` に従い、新規 Issue の起票・既存 Issue の AC 文言改訂は書込前に独立点検と処置を行う。1a 着手前に有効な点検記録を照合する。主文脈は全 AC の割り当て表をチャットに提示し、1 PR で満たせない場合は分割案とオーナー判断を得るまで実装に着手しない。PR 作成担当は本文に closing／非 closing と closure 宣言、非 closing の理由・必要な子 Issue を記録する。詳細・記法の参照先は `.ai/skills/issue-pipeline/SKILL.md`「AC の PR 割り当てと closure 宣言」。close・AC 更新の承認境界は項12に従う。
