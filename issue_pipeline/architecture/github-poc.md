# GitHub 実機試験の結果（DM-T01〜03）

- 実施：2026-12-24 13:23〜13:26 UTC（登録・更新）。手元の `gh` 2.45.0 から GitHub API を直接呼んだ。
- 試験用リポジトリ（非公開、残してある）。名前と URL は載せない
- 対象：`architecture_v0.8.6.md` §5.1、§11.6.6。サービスの採用決定ではない。
- 書き込みはこのリポジトリの中だけ。review-system は型と項目の定義を読んだだけで、変更していない。

## 1. 結論

**GitHub の標準機能で、状態・requires・related_to・後送りと再開は実際に動いた。ただし 3 試験とも、このままでは無条件の合格にできない。**

| 試験 | 判定 | 理由 |
|---|---|---|
| DM-T01 型・状態の登録と読み戻し | **未完了** | 仕組みは既存の型を代役にして成立した。Change/Question/Decision の型そのものは、追加がアカウント全体に及ぶため作っていない |
| DM-T02 関係 | **一部不合格** | requires と related_to は成立。realizes に当たる標準の関係がなく、親子関係での代用には制約がある |
| DM-T03 後送り・元作業の完了・検索・再開 | **条件付きで成立** | 代役の型で、同じ ID のまま一巡できた。ただし「後送り＝Backlog」と対応付けると、普通の操作で後送りが壊れる |

オーナーの判断が要るのは §6 の 2 点（型の追加、realizes の表し方）。

## 2. 止めた点：型・項目・状態の定義はアカウント全体で共有される

| 確認したこと | 種別 |
|---|---|
| Task/Bug/Feature の型 ID が review-system と試験用リポジトリで同一 | 実測 |
| 型と項目を作る API の入力は、リポジトリではなく所有者を指定する（`ownerId`） | API 定義で確認 |
| 項目は所有者配下の全リポジトリに適用される。型は最大 25 個 | 公式文書 |
| 型の追加に必要な認証スコープは `user`。手元のトークンには無い（ほかの権限の一覧は載せない） | 公式文書＋実測。一覧取得も `read:user` 不足で 403 |
| 状態（planning status）は 8 個の既定値のみ。API の操作一覧に、状態を追加・改名する操作は見当たらない | 実測＋API 定義で確認 |
| Issue fields は、両リポジトリとも定義 0 件 | 実測 |

このため、型と項目の追加はせず、スコープも増やしていない。以後の試験は **Task＝Change、Bug＝Q、Feature＝D の代役**で行った。代役は仕組みの確認用であり、この読み替えを運用に使う提案ではない。

## 3. 試験の対応付けとデータ

| 論理状態 | 使った標準の状態 | GitHub 上の開閉 |
|---|---|---|
| Open | Todo | open |
| Deferred | Backlog（後から Draft も試験） | open |
| Resolved / Completed | Done | closed / completed |
| Cancelled | Not planned | closed / not planned |

| # | 記録（すべて架空） | 型（代役） | 最終の状態 | 関係 |
|---|---|---|---|---|
| 1 | C-10 | Task | Done | requires #2、related #3 |
| 2 | Q-11 | Bug | Done | |
| 3 | D-12 | Feature | Done | related #1 |
| 4 | C-20 | Task | Todo | realizes #3（親子関係で代用） |
| 5 | Q-13 | Bug | Not planned | |
| 6 | D-14 | Feature | Todo | #9 と関連（更新日時の確認用） |
| 7 | Q-15 | Bug | Draft | |
| 8 | N-16 状態を指定せず起票 | Bug | Backlog（自動） | |
| 9 | N-17 型なし。本文にだけ `Type: Question` と記載 | なし | Todo | |
| 10 | C-18 | Task | Not planned | requires #5、#6 |

## 4. 試験ごとの結果

### DM-T01：未完了

| 操作 | 観測結果 | 判定 |
|---|---|---|
| 型・状態・題名・本文を指定して起票 | 1 回の操作で全部設定された | 成立（代役の型） |
| 別の問い合わせで再取得 | GraphQL は全件、REST は #1 だけ確認。型、状態、日時が構造化された値で返り、登録内容と一致 | 成立 |
| 未定義の型 `Question` を設定 | 422 で拒否。#9 は型なしのまま | 成立（自由記述の型は入らない） |
| 型を指定せずに起票 | 登録できてしまう | **不足**。型は必須にならない |
| 状態を指定せずに起票 | 自動で Backlog になる | **注意**。§5-1 |
| Change/Question/Decision の名前の型で登録 | 実施せず | **未実施**（§2） |

### DM-T02：一部不合格

| 論理関係 | 使った標準機能 | 登録・読み戻し | 逆参照 | 検索 | 判定 |
|---|---|---|---|---|---|
| requires | 依存関係（blocked by） | 成立 | 自動で導出（blocking） | `is:blocked`、`blocked-by:`、`blocking:` が正しく当たる | 合格 |
| related_to | Relates to | 成立 | 両側から見える。向きは持たない | `relates-to:` が両方向で正しく当たる | 合格 |
| realizes | 専用の関係はない。親子関係（D-12 が親、C-20 が子）で代用 | 成立 | 成立 | `parent-issue:` が正しく当たる | **不合格**（代用のみ） |

親子関係で代用する場合の制約：

- 子は親を 1 つしか持てない。C-20 に 2 つ目の親を付けると `Sub issue may only have one parent` で拒否された。**1 つの Change が複数の Q/D を反映する場合を表せない。**
- 「反映」と「作業の分割」が同じ関係になり、区別できない。
- 一方、開閉は独立していた。D-12 を Done にしても C-20 は Todo のまま残った。

### DM-T03：条件付きで成立

例は §5.1.3 と同じ筋書き。

1. D-12 を後送り（Backlog）、Q-11 を解決（Done）、Q-13 を取消（Not planned）。3 つは別の状態として読み戻せた。
2. C-10 の requires 先が Q-11 だけで、Done になっていることを読み取って確認し、C-10 を Done にした。
3. C-10 の完了後、型×状態の 12 通りを検索し、**12 通りとも期待した集合と一致**した。型なしの #9 は、本文に `Type: Question` とあっても混ざらなかった。
4. 「C-10 に関連する、後送り中の D」を 1 回の検索で取り出せた（結果は #3 だけ）。
5. D-12 を Todo に戻し、Done にした。番号も内部 ID も変わらず、C-10 との関連も残った。

12 通りの検索時、Q の後送りには #8 も含まれる。Backlog という状態には合っているが、本人が後送りした記録ではない（§5-1）。

## 5. 見つかった不足・注意点

1. **Backlog を「後送り」に使うと壊れる（実測）。** 原因は 3 つ。
   - 状態を指定せずに起票すると Backlog になる（#8）。
   - 担当者を付けるだけで Backlog から Todo に変わる（#7）。
   - `gh issue reopen` で再開すると Backlog になる（#3）。
2. **Draft を「後送り」、Backlog と Todo を「未解決」とする案なら、上の 3 つは避けられる見込み。** Q-15 で、Draft は担当者を付けても変わらず、`status:Draft` で検索できた。Draft での後送りから再開までの一巡、PR を結び付けたときの自動変更は未実施。Draft は公式文書の状態一覧に載っておらず、名前も「後送り」を意味しない。
3. **後送り・再開の履歴が残らない（実測）。** 開いたままの状態変更は、タイムライン API に出ない。型の付与、担当、終了、再オープンは出る。§5.1.2 が求める後送りの権限と理由は、別に記録しないと追えない。公式文書には webhook の `status_changed` があるが、試していない。
4. **GitHub は、必須論点が未決でも Change を完了できる（実測）。** D-14 が未決のまま C-18 を Done にできた。工程側の判定が必須になる（DM-T04 に関係）。
5. **「阻害 0 件」は「解決済み」ではない（実測）。** 取消にした Q-13 も阻害の件数から外れた。工程側は件数でなく、requires 先それぞれの状態を見る必要がある。
6. **関係の追加では更新日時が変わらない（実測）。** D-14 に関連を足しても `updatedAt` は起票時のままだった（直後の 2 回の問い合わせで確認。時間を置いた再確認はしていない）。更新日時による差分取得では関係の変更を見落とす。
7. **検索条件の誤りに気付きにくい（実測）。** 存在しない型名や条件名はエラーにならず 0 件になる。存在しない状態名だけはエラーになる。
8. **状態の機能は公開プレビューで、変更される可能性がある**（API の説明と公式文書）。related_to は 2026-09-25 に正式提供（公式の変更履歴）。
9. `gh` 2.45.0 には型・状態・関係の引数がない。本試験は `gh api graphql` で行った。新しい `gh` には型や依存関係の引数があるとされるが、未確認。

## 6. オーナーの判断が必要な点

### 6.1 型の追加（DM-T01 を終えるために必要）

| 案 | 影響 | 評価 |
|---|---|---|
| **A. 個人アカウントに Change/Question/Decision を追加（推奨）** | 所有する全リポジトリで選べる型が増える。既存 Issue の型は変わらない見込み（文書からの推測、未実測）。後から無効化・削除できる | 本番も個人所有の review-system なので、本番と同じ条件で試せる。画面の Settings > Planning > Issue types から本人が追加すれば、トークンの権限を増やさずに済む |
| B. 試験用の組織を作り、その中だけに型を定義 | 個人アカウントには影響しない | 隔離は確実だが、管理対象が増え、本番と条件が違う。未確認 |
| C. 既存の型を読み替えて使い続ける | 影響なし | 非推奨。Bug を質問、Feature を判断と読む運用になり、本来の型とも衝突する |

### 6.2 realizes の表し方（DM-T02 の不足）

まず「1 つの Change が複数の Q/D を反映する」場面が実際にあるかを決める必要がある。

| 案 | 長所 | 短所 |
|---|---|---|
| **A. 親子関係で代用（その場面がなければ推奨）** | 標準機能だけで検索・逆参照できる | 親は 1 つだけ。作業分割と区別できない |
| B. requires に統合し、反映先は requires と型から導く | 関係が 1 つ減る | 「判断待ち」と「判断の反映」を区別できなくなる。論理モデルの変更になる |
| C. 専用の項目に ID を書く | 複数を書ける | 定義がアカウント全体に及ぶ。単なる文字列で参照先の存在が保証されず、逆参照も自作になる |

その場面があるなら、現状の GitHub 標準機能だけでは満たせない。GAP として残し、Jira / YouTrack の関係機能と比べるのがよい。

## 7. 実施していないこと

- 本来の名前の型による登録、Issue fields（優先度を含む）。
- DM-T04〜07。§5 の 4 と 5 は T04 に関係する観測だが、T04 の合否ではない。
- PR を結び付けたときの状態の自動変更、webhook、件数が多い場合の検索の遅れや上限、書き出し。
- 判断・回答の原本の記録と本人確認。D-12 の「解決」は状態の操作だけで、判断内容は記録していない。
- 操作はすべてオーナーのアカウントのトークンで行った。AI と本人は区別されていない。

## 8. フックによる停止

- PR merge gate が、問い合わせ文を外部ファイルから読む形、`--jq` に `|` を含む形などを「判定不能」として止めた。案内に従い、中身が見える単純な 1 行に書き直した。止められたまま実施しなかった操作は、REST の一覧取得での型の絞り込み（読み取り）だけ。
- `python3 -c` は拒否規則で止まったため、使っていない。

## 9. 再現用のコマンド

ID は試験用リポジトリのもの。型は Task `IT_kwDOBPTOrM4PdwHN`、Bug `IT_kwDOBPTOrM4PdwHO`、Feature `IT_kwDOBPTOrM4PdwHP`。状態は Draft `IS_kgAA`、Backlog `IS_kgAC`、Todo `IS_kgAD`、Done `IS_kgAF`、Not planned `IS_kgAG`。`<...>` は起票時に返る Issue の ID に置き換える。

```bash
# 定義の読み取り
gh api graphql -f query='query { repository(owner: "OWNER", name: "REPO") { id issueTypes(first: 30) { nodes { id name } } planningStatuses(first: 30) { nodes { id name category { key state stateReason } } } issueFields(first: 30) { totalCount } } }'

# T01 起票（型と状態を同時に設定）
gh api graphql -f query='mutation { createIssue(input: {repositoryId: "<試験用リポジトリの ID>", title: "架空の質問", body: "架空の試験データ", issueTypeId: "IT_kwDOBPTOrM4PdwHO", statusId: "IS_kgAD"}) { issue { id number issueType { name } status { name } } } }'

# T01 未定義の型の拒否（422 になる）
gh api -X PATCH repos/OWNER/REPO/issues/9 -f type=Question

# T02 requires / related_to / realizes（親子で代用）
gh api graphql -f query='mutation { addBlockedBy(input: {issueId: "<Change>", blockingIssueId: "<Q>"}) { issue { number } } }'
gh api graphql -f query='mutation { addRelatesTo(input: {issueId: "<D>", relatedIssueId: "<Change>"}) { clientMutationId } }'
gh api graphql -f query='mutation { addSubIssue(input: {issueId: "<D>", subIssueId: "<Change>"}) { issue { number } } }'

# 全件の読み戻し
gh api graphql -f query='query { repository(owner: "OWNER", name: "REPO") { issues(first: 50) { totalCount nodes { number id title state stateReason updatedAt issueType { name } status { name } relatesTo(first: 9) { nodes { number } } blockedBy(first: 9) { nodes { number } } blocking(first: 9) { nodes { number } } parent { number } subIssues(first: 9) { nodes { number } } } } } }'

# T03 状態の変更（後送り・再開・解決・取消は statusId を変えるだけ）
gh api graphql -f query='mutation { setIssueStatus(input: {issueId: "<D>", statusId: "IS_kgAC"}) { issue { number state stateReason status { name } } } }'

# T03 検索（C-10 に関連する、後送り中の D）
gh api graphql -f query='query { search(type: ISSUE_ADVANCED, first: 20, query: "repo:OWNER/REPO type:Feature status:Backlog relates-to:OWNER/REPO#1") { nodes { ... on Issue { number status { name } } } } }'

# T02 関係の検索条件（上の query の中身を差し替える）
#   is:blocked / blocked-by:OWNER/REPO#N / blocking:OWNER/REPO#N / relates-to:OWNER/REPO#N / parent-issue:OWNER/REPO#N

# 後送りが壊れる操作（Backlog の Issue が Todo になる／閉じた Issue が Backlog で再開される）
gh issue edit 7 -R OWNER/REPO --add-assignee @me
gh issue reopen 3 -R OWNER/REPO
```

最終状態では D-12（#3）は Done なので、上の検索は 0 件になる。再現するには先に #3 を Backlog にする。

## 10. 参照した公式情報（2026-12-24 確認、要約経由で読んだもの）

- [Issue types](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/managing-issue-types)、[型の REST API とスコープ](https://docs.github.com/en/rest/users/issue-types)、[Issue fields](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/managing-issue-fields)
- [Issue statuses](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)、[検索条件](https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests)
- [Relates to の正式提供](https://blog.github.com/changelog/2026-09-25-personal-saved-views-for-repository-issues-and-more/)、[個人アカウントへの型・項目の提供](https://blog.github.com/changelog/2026-11-11-issue-types-and-fields-are-available-for-personal-accounts/)
