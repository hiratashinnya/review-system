# STEP 1 違反分析 B（tests/ 配下）— Issue #880

- 作成日: 2026-11-30（JST）／実施: Claude Code (AI) のサブエージェント（general-purpose）。主文脈が本ファイルへ転記。
- 走査対象: PR #881 HEAD `ee7bd2419a55c4fe85bdeee4e7012338653d22aa`（ポリシー blob `1942e221…`）。実行コマンドは analysis-A.md と同じ。
- 限界: 位置（docstring/コメント/文字列）と形式からの機械的近似。(b)/(e) の境界は近似。

## 件数
tests/ 配下 2,436 件・311 ファイル。規則別: finding_reference 1,223 / issue_reference 1,106 / issue_url 79 / pr_url 15 / history 13。

| 領域 | 件数 | 区分 |
|---|---|---|
| tests/unit | 1,635（159 ファイル） | (b)(e)(d) |
| tests/fixtures/karte | 320（4 ファイル） | (e) |
| tests/fixtures/blocker_gate | 77（14 ファイル） | (e) |
| tests/reports | 215（49 ファイル） | (a) |
| tests/logs | 150（62 ファイル） | (a) |
| tests/designs | 27（11 ファイル） | (a)か(b)か要判断 |
| tests/issue_start・codex_worktree_exec・conflict_repair | 12 | (b) |

区分合計: (a) 392（reports+logs+designs）／(b) 733（unit のコメント・docstring 721＋issue_start 等 12）／(d) 33（`Issue #N` の文言そのものを assert する文字列）／(e) 1,278（unit の ID・URL 入力リテラル 881＋fixtures 397）。(c) 等価変更で済むものは、ほぼ成立しない。

## (b) unit のコメント・docstring 721 件（117 ファイル）
- 先頭ラベル型 `Issue #N:` 115／括弧付き出典型 236／区切りバナー型 21／本文中の経緯 304
- 例: `test_karte_issue614.py:1`、`test_agent_command_gate.py:107`（`# --- Issue #215: … ---`）、`test_gitgate_worktree.py:1220`（`# F-354-03: …`）、`test_cli_p2.py:113`（行末コメント `# #12 T5：…`。行末コメントは 24 件）
- コメント・docstring のみの変更なら検出力は変わらない。移設先は 1 件ごとに必要で機械置換不可。
- 集中: `test_karte_cli.py` 321、`test_agent_command_gate.py` 96、`test_codex_agent_command_gate.py` 64。

## (e) unit の入力リテラル 881 件（85 ファイル）
- `F-n-nn` 558／`#n` 231／`/issues/n`・`/pull/n` 87／その他 5
- 例: `test_karte_cli_verbs_compat.py:250` `"--finding", "F-7-01"`、`test_karte_cli.py:2836` `deferred_to, "#493"`、`test_defect_metrics.py:403`、`test_agent_command_gate.py:1365`
- これらは経緯の参照ではなく、テスト対象ツールの入力形式そのもの（karte の finding ID は仕様上 `F-<issue>-<seq>`、`deferred_to` は `#N` 形式、blocker_gate のノード識別子は `owner/repo#N`）。
- 検査器の正規表現は番号をどう変えても一致する（`F-307-01`→`F-1-01` でも違反は消えない。実測 `F-1-01` 18 件、`F-7-01` 51 件）。回避できるのは `f"F-{n}-{s:02d}"` のように実行時に組み立てる場合のみ。`F-0-01` や `F-1-1` を不正として検証するテストではリテラルで書くこと自体が検査の本質。

## (d) 文言そのものを assert する 33 件（19 ファイル）
本番コード・規範文書側に残る文言と連動: `test_agent_command_gate.py:950`・`test_codex_agent_command_gate.py:863`（`assertIn("Issue #530", reason)`）、`test_asset_parity_exceptions.py:33`、`test_project_status_sync.py:1003,1010`、`test_maintainability_lint.py:334`（`## コード構築原則（Issue #539）`）、`test_ai_asset_layout.py:184`（`従来は JSON 全体を…`、history 規則とも二重一致）、`test_plan_review_real_evidence_856.py:87`。本番側が経緯表現を除去するとこれらの assert が壊れるため、同一 PR または順序調整が必要。

## (e) fixtures 397 件
- karte 320: ゴールデン JSON 4 ファイル（`model_parse_golden.json` 192、`cli_render_status_golden.json` 85、`cli_verbs_golden.json` 41、`model_compat_extra_golden.json` 2）。`model_parse_golden.json:87` は本番のエラー文言（`期待 F-<issue>-<seq>・例 F-312-03`）を固定。変更には生成側テストデータと本番出力文言の同時変更が必要で、検出力を弱めるリスクが高い。読込元: `test_karte_cli_verbs_compat.py`、`test_karte_model_compat.py`、`test_karte_cli_split_compat.py`、`test_karte_model_compat_extra.py`。
- blocker_gate 77: スナップショット JSON の `"roots":["example/repo#10"]` 等。`graph_273_anonymized.json`（13 件）のみ実測グラフ由来。番号置換時もブロック・親子の参照関係を保つ必要。

## (a) 記録資産
- tests/reports 215: TR 146／REVIEW 37／TD に実行結果を付加した結果書 25／OBS（JSON）7。ファイル名にコミット SHA、frontmatter `log_ref` で tests/logs を指す。Finding ID/Issue 番号は「何に対する検証か」を示す必須情報。`TD-agy-runtime-628.md:12` に「以前の TR/log を遡及変更しない」、`REVIEW-gitgate-copilot-629-*.md` は「履歴として当時のまま保持する」と宣言。
- tests/logs 150: 実行ログ（TD 系 105、TR 系 41）。書き換えは実測値の改ざんに近い。
- tests/designs 27: 実行前に書く試験設計書（TD）で成績書でもログでもない。`tests/reports/` の結果書（例 `TD-asset-parity-637-313e6f3.md`）は、実行時点の TD 本文に result・log_ref・実測を付加したもので、二重管理ではない（オーナー訂正 2026-11-30: TD はテスト設計の正本、結果書は何を実行してどうなったかの正本で別の正本。TD を直しても結果書が壊れないよう本文を持たせている）。当初の「二重管理」という根拠は撤回。tests/designs の許可可否は別途判断。

## その他 12 件
`tests/issue_start/` の docstring 1 行目 10 件・`tests/codex_worktree_exec/` 1 件は (b)。`tests/conflict_repair/test_baseline_merge.py:9` の `'source': 'Issue #539 measured repository state'` はテストデータ文字列で、assert 対象かは未確認。

## U3 / U7 への所見（未承認の提案）
- U3: tests/reports と tests/logs はコミット固定の実測証跡で許可根拠が強い。ディレクトリ全体許可は単純だが証跡でない文書が紛れ込む抜け穴になる。種別で絞ると厳密だがファイル名規約依存が増える。tests/designs は推奨文言に文字どおり従うと禁止側 → オーナー判断。
- U7: 「fixture は等価変更」は番号を替えても `#[0-9]+` に一致し続けるため実現できない。選択肢: (1) 検査器側でドメイン識別子形式の入力データを区別、(2) 該当テスト・fixture を個別列挙して許可、(3) テストコードは実行時組み立てに書き換え、ゴールデン JSON のみ許可。許可の理由は件数の多さではなく、検査器が識別子形式と経緯参照を区別できないという意味的なもの。

## 想定外・矛盾
1. 計画 U7（fixture は等価変更）は実測と食い違う。
2. 検査器の是正指示「意味・動作を保持した等価な記述へ変更」は ID 形式そのものを検証するテストでは実行不能。
3. テストが本番側の経緯文言を assert しているため、A 側の是正と順序・同時 PR 化の調整が要る。
4. （撤回）TD と結果書は別の正本であり二重管理ではない（オーナー訂正 2026-11-30）。
5. (b) と (e) の境界は近似（コメント中の例示 ID にはデータ連動で直すべきものも含む）。
