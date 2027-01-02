# karte

是正ループの診断カルテ（`tmp/_karte/issue-<N>.md`）を操作する CLI。`python3 -m karte <verb>`。

verb の一覧・追記規律・改ざん防止の仕組みは `karte/cli.py` と `karte/model.py` のモジュール
docstring を正本とする。本 README は `close-attempt` の**既定値の解決規則**（Issue #378 AC
「既定値の解決規則が `--help` および README から読み取れるようにする」）と、
**`scope` / `disposition` と verdict のゲート**（Issue #495）、**`check` の判定規則と
`deferred`/`waived` の除外の集約**（Issue #503）、**`change_kind` の語彙**（同 観測2）、
**`harm_detail` の内容 lint と allowlist**（Issue #511）を掃引的に説明する。

## Review Summary（Issue #801）

2b（`implementation`）の Review Summary は finding 0 件・1 件以上で共通のレビュー原本形式。既存 finding の
9項目や status/disposition の権限境界は変更しない。検証は
`karte/review_summary.py` が担当し、取り込み成功 round の SHA-256 レシートを
カルテの `## Review Rounds` に保存する。失敗入力は台帳／進行ポインタを更新しない。

```text
## Findings

### new
harm: real
harm_detail: 未実測のため受入条件の充足を証明できない
severity: major
scope: in
locus: tests/integration
summary: AC1 が未検証
evidence: merge 後の実環境検証が未実施
expected: 実環境での検証結果を確認する
recheck: 実環境検証後に再判定する
status: open

## Review Summary

### Summary
finding_count: 1
ac_count: 1
ac_snapshot_digest: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa

### AC 1
result: unverified
evidence: merge 後の実環境検証待ち
finding_refs: [new@1]
<!-- review-complete -->
```

- `finding_count` はそのroundのfindingブロック**総数**で、新規指摘数とは別。
  findingがない場合は `## Findings` のブロックを省略して `finding_count: 0` とする。
- `ac_count` は対象となる元IssueのAC数（箇条書きだけでなく通常段落も1段落ごとの非checkbox ACとして含める）。ACがない場合は `ac_count: 0`
  とし、`### AC N` ブロックは書かない（not_applicable）。
- `result` は `satisfied` / `not_met` / `unverified`。全ACに判断根拠を記録する。
  未充足・未検証のACは必ず `harm: real` かつ `status: open` のfindingに紐付ける（`status` 省略は既定 `open`）。
  `status: resolved` への参照は不整合としてfail-closeし、round/台帳に取り込まない。
  満足済みACの `finding_refs` は空リスト `[]`。未検証ACのcheckboxを付けない。
- `### new` / `### NEW` / `### new-finding` による新規findingは、原本に
  現れる順に `new@1` / `new@2` と参照できる。既存IDは `F-N-SS` とする。
- AC抽出はIssue本文全体のMarkdownコードフェンスを追跡し、コード例の偽見出し・偽チェックボックスを除外する。フェンス開始は通常3スペース以内のみ認識し、リスト内の継続行は相対字下げを許す。終了フェンスは同じ文字・十分な長さ・空白のみの後続を要求する。
- `ac_snapshot_digest` は dispatch で固定したAC一覧のSHA-256。記述だけでは
  信頼済みsnapshotとの照合を保証しない。チェック付与前に主文脈がIssueを再取得し、
  AC文言・対応・チェック状態の一致を確認し、更新後にread-backする（決定④）。
- 最終行 `<!-- review-complete -->` が必須。これが欠ける、件数不一致、参照先なし、
  AC判定不足などは fail-close。
- `deferred` / `waived` はレビューアが決定しない。ownerによる転記・確認を経て
  初めてcleanの可否へ反映する。cleanでも未検証ACは未充足のまま扱う。
- 新しい Summary 付きroundでは原本を `tmp/_karte/issue-<N>-review-round-<R>.md` に保管し、
  台帳の `source` と `digest`（SHA-256）を記録する。保存先はカルテと同じ `tmp/_karte` で、
  **tmp の消去・別環境への転送後までの永続性は保証しない**。原本を保管する前に台帳を更新しない。
- 主文脈は2bのレビューdispatch時にGitHub元Issueの本文を凍結し、`karte activate ... --phase implementation --ac-snapshot-file <保存したUTF-8本文>` を実行する。
  `ingest-reviewer` はこのtrusted snapshotの `ac_count` / `ac_snapshot_digest` とSummaryを照合し、食い違いを拒否する。AC解析ではHTMLコメント内の見出し・checkboxを無視する（フェンス内の文字列は維持）。
  保存先は `tmp/_karte/issue-N-ac-round-R-<Issue本文SHA256>.md`（旧保存名も読み取り可）、
  Codexには同じ凍結済み本文とAC digestをtrusted callerがpromptへ含める。
  GitHub checkout `origin` のホストとrepositoryの組を `.md.repository.json` に凍結し、レビューdispatch/取り込みとAC自動更新時に照合する。AC更新APIは `gh api --hostname <凍結host>` を毎回明示し、`GH_HOST` の設定に依存しない。未束縛の旧snapshotや更新先repository不一致はAPI呼出し前に拒否する。認識可能なoriginがない場合はレビューはできるがAC自動更新不可。
  待機取消後の再activateでは、未取り込みの旧snapshotを消さず、更新後のIssue本文を別名の
  不変snapshotとして保存する。再開後は新しいenvelopeのみ受理し、旧handoffを拒否する。
  main以外のロールはIssueチェック編集禁止。owner報告時の更新案生成には `karte.ac_check_update.plan`、更新後には `verify_written` を用いる。
- **移行状態・既知の制約**：旧来の指摘ありレポートはSummaryなしでも受理する。
  2bのreview envelopeにはAC snapshotが必須。2a（`test_design`）は従来のreview envelopeと構造化findingを用いる。
  2aで `--ac-snapshot-file` を指定すると拒否する。従前のAC snapshot付き2aが待機中なら、主文脈は
  `karte activate --issue <N>` でいったん待機を解除し、新しい `--run-id` で2aを始める。
  受理済みの原本・レシートは保持し、ACチェック更新の根拠には受理原本のphaseが `implementation` のroundだけを使う。
  2bの旧finding-only経路は `activate --legacy-finding-only` の明示指定を要する。AC snapshotを使わない経路ではSummaryや0件完了を受理しない。
  owner reportのACチェック更新は `python3 -m karte.ac_owner_update --issue N --round R --repository owner/repo --snapshot-source <activateで保存したsource>` の専用入口のみを使用し、一般の `gh issue edit` によるAC自動チェック更新は禁止する。`--dry-run` は書込なし。
  Review Roundの受理時にAC原本sourceとorigin(host/repository)をレシートへ保存する。owner AC更新は指定sourceと受理済みroundのsource/originを照合し、取消済みの旧原本をAPI呼出し前に拒否する。originが無い環境でもレビュー取り込みは可能だがAC自動更新は拒否する。
  この入口は受理済みreview原本のdigest・最新round・clean判定・AC原本を照合し、live本文を再取得して必要なcheckboxだけを更新し、再取得で完全一致を確認する。GitHub APIの競合（2回目の読取とPATCHの間）と、別の任意GitHub書込入口の存在は完全には排除しない。経緯・方式選択の理由は
  [rationale](../.ai/rationale/issue-801-review-round-ac.md) を参照する。

## `scope` / `disposition` と `status` の verdict（Issue #495）

導入経緯は [rationale](../.ai/rationale/karte-review-history.md) に記録。以下は現在の動作契約。

### `scope`（必須・免除力なし）

- 値は `in`（当該 PR のスコープ内）／`out`（スコープ外）。
- **`ingest-review` では必須**。欠落は取り込みごと拒否する（`harm` 欄欠落と同じ扱い）。
  任意キーにすると書かれないため。
- **レビューアの申告であって確定ではない**。ただし**覆せるのはオーナーだけ**であり、`disposition` と
  同じくオーナー専権である。主文脈は覆しの判断主体ではなく、オーナーが決めた値を記録する
  担い手にすぎない（正本＝`.ai/skills/issue-pipeline/SKILL.md` ②-c。機械側がこれを
  検証していないことは下記「既知の限界」）。
- **`scope: out` は実害判定・記録・verdict のいずれの免除にもならない。** スコープの内外は
  「誰がいつ直すか」の話であって「実害があるか」の話ではない（判定軸を混ぜない）。
- **移行措置**：`scope` を持たない**既存カルテ**は `in` として読む（`tmp/` は版管理外だが、
  進行中の Issue の台帳が読めなくなると是正ループが止まるため）。緩和は**台帳の読み取りだけ**で、
  新規の `ingest-review` は必須のまま。値が不正（`scope: outside` 等）なら台帳側でも拒否する
  ——「無い」（既定へ倒してよい）と「値が不正」（倒すと意味が変わる）は別物。

### `disposition`（`harm: real` に対するオーナー判断の記録）

下表の「verdict への影響」は **`harm: real` の finding についての話**である（次項参照）。

| 値 | 意味 | 必須の付随キー | verdict への影響（`harm: real`） |
|---|---|---|---|
| （未記載） | 未決定 | — | **`clean` を妨げる** |
| `fix-here` | 当該 PR で直す | — | 直って `status: resolved` になるまで `clean` を妨げる |
| `deferred` | 別 Issue へ申し送る | `deferred_to` | 妨げない（`status` は `open` のまま） |
| `waived` | オーナーが明示的に処置不要を許可 | `waived_by` / `waived_reason` / 実在する `override_ref` | `override_ref` 確認後は妨げない（`status` は `open` のまま） |

- `deferred_to` は `#123` / `123` / Issue の URL のいずれかで書く。散文（「別 Issue で対応」）は
  行き先を解決できないため拒否する。
- `waived` は `waived_by` と `waived_reason` を必須とする。これは判断の記録を強制するだけで、本人による承認を機械的に認証しない。
- `decide` と非保護モードの `ingest-review` は、宣言した `disposition` に属さない付随キー（例：`deferred` なのに `waived_by`）を拒否する。保護モードの取り込みは専権キーを無視して警告する。
- 非保護モードでは値は毎ラウンドのレポートで上書きされる。**書き忘れると未決定へ倒れて `clean` を妨げる**
  （fail-close 側）。主文脈がオーナーの決定をレポートへ転記する。保護モードでは台帳の値を保持し、
  主文脈が `decide` で決定を記録する（下記「`ingest-reviewer` / `decide` / `activate`」）。

### `clean` の解除力と検証済み申し送り

`clean` の解除力は `harm: real` の `deferred` / `waived` に与える。`harm: none` の
verdict は動かず、未解消が実害なしだけなら `no-harm-only` としてオーナーへ打ち上げる。
無進捗の計数だけは、`harm: none`・`deferred` の finding に検証済み handoff がある場合に外す。
`harm: none` の `waived` や未検証・無効の `deferred` は従来どおり数える。


除外条件は自己申告ではなく、申し送り先が open で、転記が実在し、内容が現在の finding と
一致することを機械検証する。保証は記録が申し送り先に実在し続けることまでであり、
申し送りの適否はオーナーが判断する。確認トークンはプレビューと投稿内容の同一性を担保するが、
オーナーの承認は担保しない。

主文脈は `handoff-preview` で本文・宛先・警告を提示して明示承認を得てから `handoff-post` を
実行し、合流前に `handoff-recheck` で再検証する。台帳には `handoff_issue`、
`handoff_comment_url`、`handoff_content_hash`、`handoff_verified_at`、`handoff_state` を記録する。

| 状況 | 計数への復帰・復旧 |
|---|---|
| finding の内容、`deferred_to`、`disposition` が変わる | 記録との不一致をローカルで検出し計数に戻す |
| 宛先が closed、削除、移転または改名 | 再検証で `invalid` にする |
| コメントの削除・編集または投稿者の不一致 | 再検証で `invalid` にする |
| `gh`・ネットワーク不可 | 再検証で `invalid` にする |
| 宛先やコメントが復旧 | 再検証で条件を満たせば `verified` に戻す |

### 既知の限界（多層防御の一枚であって sandbox ではない）

**`override_ref` は判断の記録と参照先の実在を機械検証するが、オーナー本人の承認を認証するものではない。** 未確認の判断は主文脈でエスカレーションする。

#### `disposition` 系（`waived` / `deferred`）——記録は強制、オーナー判断は非強制

- `waived_by` / `waived_reason` は自由記述のスカラであり、**書いた主体がオーナー本人かを
  機械側は区別しない**。`ingest-review` を実行するのは主文脈（AI）であり、
  `.claude/hooks/agent-command-gate.sh` と `.codex/hooks/agent-command-gate.sh` の
  ロール別許可表が `ingest-review` を当事者ロールから締め出す。
- `deferred_to` 自体は形式を検査する。`harm: none` の `deferred` では `handoff-post` が
  宛先 Issue の実在・状態と転記の内容を検査する。
- 無関係な open Issue に投稿して検証を通す余地は残る。宛先は `deferred_to` に結び付く。
- 旧版が `handoff_*` を無視して台帳を書き直すと記録を失う前方非互換がある。キーの綴り違いも
  無視され、いずれも除外が効かず計数に戻る。
- **これらが保証するのは記録と検証であって、オーナー判断ではない。**

#### `scope` の覆しと `override_ref`（Issue #523）

- `waived` またはオーナー確定 `scope` が検証済み reviewer 原本と異なる finding は、実在する `feedback_ledger` の `FBK-...` への `override_ref` が無い間 `karte status` の `verdict` が `clean` にならない。`karte decide --override-ref <FBK-ID>` は既存 finding へ後から記録することもでき、存在しない参照先は拒否する（Issue #523）。
- `scope_origin.first_writers` と `scope_origin.reviewer_declarations` を使い、主文脈の legacy `ingest-review` 由来と検証済み reviewer 申告を区別する。オーナー確定 scope があるのに reviewer 原本が必要で未検証なら `clean` を止める。正常な implementer/fixer の `out_of_scope_findings` は原本が無いだけでは止めない。
- **制限：人間が本当に承認したかは証明しない。** 認証済み FBK の存在と scope 原本との差分だけを機械で保証する。処置順・STOP 応答・merge の覆しは共有 SKILL の主文脈による捕捉契約（fail-open）に留める。

`ingest-reviewer` が検証済み申告原本を記録し、`scope_origin` が最初の書き手を保持する。レビューア原本の取り込みの前に待機を取り消した後の旧 `ingest-review` は main 由来と記録される。その値を検証済み reviewer 申告と同一視しない。`pr-reviewer` は Claude 固定で、工程の 2a/2b レビューに Codex 実行者を使わない（`.ai/skills/issue-pipeline/SKILL.md`「既定実行者」）。機構として残る Codex 経路（現行手順ではない）では、Codex の reviewer は読み取り専用のままで、信頼済み wrapper が代わって `ingest-reviewer` を呼ぶ。

### `ingest-reviewer` / `decide` / `activate`

- **`ingest-reviewer --from <path> [--round <R>]`**：reviewer の finding を取り込む専用 verb。
  1a/1b は `plan-reviewer` が `tmp/_handoff/plan-reviewer--<key>.md` を新規作成し、主文脈が取り込む。
  1a/1b の finding が 0 件なら handoff の最終行に `<!-- plan-review-complete: no-findings -->` を置く。これは plan-reviewer の期待値に限り受理され、finding または Review Summary との併用は拒否される。前 round の未解消の是正対象 finding が再掲されない場合、引き継いで取り込み済みとし、終了コード 5（未完了）を返す。
  各 PlanReview の原本と digest を round ごとに記録し、`karte render` は digest を検証した上で原本パスと round 別 evidence を表示する。AC snapshot の検証を意味しない。
  2a/2b の Claude Code `pr-reviewer` は `tmp/_handoff/pr-reviewer--<key>.md` を作成し本人が取り込む。
  Codex 実行時は外側ラッパーが Codex の出力ファイルを変更せず handoff へ保存して実行する。ID 重複・未知 ID・harm/scope 必須・distinct_from を検証し、
  保護モードの共通規則と次の制約を適用する。
  - `--issue` は受けない。Issue は進行ポインタで決まる。round は省略時に「ポインタの round ＋ 1」だが、
    通常は `--round` を省略し、ポインタの次 round を使う。明示値は台帳の最新 round と同じ場合に限り
    受け付ける。後退・飛び越しは拒否し、別 Issue の台帳へ書く経路は作らない。台帳に当該 round が既に
    入った後の再実行の可否は `--round` の指定と handoff の内容による（条件と回復は下記
    「進行ポインタの書込みが台帳より後に失敗した窓」）。
  - `--from` は `<repo-root>/tmp/_handoff/<producer>--<英数._->.md` の通常ファイルだけ。producer は `plan-reviewer` または `pr-reviewer` で、期待値の producer とファイル名を照合する。
    `..`・symlink 構成要素・別ディレクトリ・別名を拒否する。Write フックはロール自身の producer に対応する新規パスだけを許す。
  - 処置方針はオーナー専権であり、レポート中の `disposition` / `deferred_to` / `waived_by` /
    `waived_reason` / `override_ref` は finding ブロック内なら空値も含め無視して警告する。前書きの専権キー行は無視せず拒否する。
    台帳の値は保持する。
  - 保護モードの取り込みごとに、申告レポートで再掲されたかにかかわらず、オーナー印を台帳の全 finding へ
    再適用する。印がない finding の scope は新しい申告で更新する。
    申告の原本は台帳より先に追記する。
  - **台帳の書込みが失敗した窓（F-375-22）**：原本の保存後に台帳の書込みが失敗する（ENOSPC・読取専用・競合）と、台帳にroundがないまま原本だけが残る。取り込みは拒否（fail-close）で終わり、進行ポインタは進まず期待値も消費されない。
    この状態では、原本が追記専用で消えないため、待機取消（期待値なしの `activate`）でも従来動作には戻らず、
    主文脈の `ingest-review` は保護モード（新規 finding の追記専用）になる。回復は同じ handoff で
    `ingest-reviewer` を再実行する（期待値が残り、台帳の最新 round は進んでいないので同じ round として
    受理され、原本の同一記録は重複しない）。この回復が効くのは、台帳に当該 round がまだ無いからである
    （`### new` の finding も、再実行で同じ ID を採番し直せる）。`decide` は `disposition` と `scope` しか更新できず、
    round 1 でこの窓に入った場合は台帳自体が無いので失敗する。回復の代わりには使えない。
  - **進行ポインタの書込みが台帳より後に失敗した窓**：`ingest_locked` は台帳を書いた後でポインタを進める。
    ポインタの書込みだけが失敗すると、台帳には当該 round の finding が入ったまま、ポインタは前の round に残り、
    期待値も消費されない（取り込みはエラーで終わる）。再実行の可否は `--round` の指定と handoff の内容で変わる。
    - `--round` を省略すると、ポインタの次 round が台帳の最新と同じになり、handoff の内容によらず
      「round は単調増加」で拒否される。
    - 台帳の最新 round を `--round` で明示すると、`### new`（または次に採番できる明示 ID）で
      台帳に入った未解消 finding と同一の指摘（summary の正規化文字列が完全一致すれば locus を問わず、
      それ以外は locus が交差し summary の類似度が閾値以上）を再発番する handoff は、
      「ID 再発番を検出」で拒否される（`ingest_accept.collect_accepted`）。**既存 ID の再掲だけの handoff は
      同一 round 許可（`allow_same_round`）を通って成功しうる**が、同じ round の再取り込みは台帳の状態遷移を
      壊しうるので回復手段として選ばない。
    - **回復はいずれの場合も再実行を使わない。** 主文脈が `python3 -m karte render --issue <N>` で
      当該 round が台帳に入っていることを確かめ、`activate --issue <N>`（次のレビューなら下記のフェーズ別引数。2bでは凍結AC原本も指定）で
      ポインタを台帳の最新 round へ向け直す。この回復はポインタと期待値だけを直し、台帳の finding は変えない。
- **`activate --issue <N> [--run-id R --target-key K --snapshot-oid OID --input-digest D --phase <phase>]`**
  （主文脈専用）：進行ポインタを対象 Issue へ向ける（round は取り込み済みの最新、台帳が無ければ 0）。
  初回の `ingest-reviewer` の前に実行する。5 つの envelope 引数は**全部同時に**与え、review handoff の期待値として
  ポインタへ記録する（下記「review handoff の共通 envelope」）。1a は `verification_design`、1b は `solution_planning`、2a は `test_design` を指定し、2bの末尾は `--phase implementation --ac-snapshot-file <保存したUTF-8本文>` とする。
  envelope 引数を省略するとレビューア待ちを解除する。
  `--repair-declared-scope` は envelope 引数のいずれとも同時指定できず、一部だけの指定も拒否する。
  **`activate` はどちらの形でも申告 scope の原本を作らない**。原本を作るのは検証を通ったレビューア原本の
  取り込み（`ingest-reviewer`）だけ。plan-reviewer の原本は主文脈が取り込む。trusted AC snapshot と完了マーカー付きの **Review Summary は finding 0 件でも受理**し、
  Review Round と SHA-256 原本レシートを保存する。申告 finding が 0 件でも空行のみの scope 原本を作成して、
  以降その Issue を保護モードとする。一方、Summary のない finding 0 件レポートは、plan-reviewer の期待値と上記の完了マーカーが揃う場合を除き
  `model.parse_review` が拒否し、原本は新規作成されない。
  ただし上記の台帳書込み失敗の窓（F-375-22）では、取り込みが成功していなくても原本が残りうる。
  待ちの間は、進行ポインタに残る期待値を守るため、主文脈の旧 `ingest-review` はどの Issue 宛でも拒否する
  （他 Issue 宛・round 1 を含む・F-375-03/49）。原本が無くても保護は途切れない。待機中の Issue の
  `ingest-reviewer` を待つか、`karte activate --issue <待機中の Issue>`（期待値なし）で待ちを取り消す。
  レビューア取り込み前に取り消した場合は原本が無く、
  主文脈の `ingest-review` は従来動作に戻る（退避経路を追記専用にしない・F-375-10）。レビューアが既に取り込んで
  原本がある Issue（F-375-22 の窓で原本だけが残った Issue を含む）では、待ちを取り消しても原本は消えず
  保護モードが残る（オーナー確定の scope を守るため）。
  主文脈の先書きは許されるが reviewer の申告ではない。書き手と原本の照合方法は下記「scope の出所」。
  `run_id` / `target_key` は handoff ヘッダへそのまま往復できる値（英数字で始まる 128 文字以内の
  英数字と `. _ : / @ + # -`）に限り、空白・`-->` を含む値は `activate` が拒否する（F-375-12）。
- **review handoff の共通 envelope（Issue #375・#371 契約）**：handoff 先頭の 1 行
  `<!-- handoff issue=N round=R schema=review-handoff/v1 schema_version=1 producer=pr-reviewer phase=P
  artifact_type=ReviewReport run_id=X target_key=Y input_digest=<sha256> snapshot_oid=<40hex> status=ready -->`
  が #371 の共通項目（schema version・producer・phase・issue・run_id・target_key・input digest・snapshot OID・
  artifact type・status・next expected artifact＝review では常に空）を持つ。1a/1b の `phase=verification_design|solution_planning` では `producer=plan-reviewer artifact_type=PlanReview`、2a/2b の `phase=test_design|implementation` では上記の `pr-reviewer` / `ReviewReport` を使う。異なる組合せは拒否する。review 固有の 9 項目 finding は
  本文（payload）のまま。`ingest-reviewer` は申告を、**主文脈が `activate` でポインタへ記録した期待値**
  （Codex 経路では承認済み binding の `expected` と検証済み `artifact_digest` から作ったヘッダ）へ完全に束縛し、
  別 run・別 target・古い snapshot・別 digest・別 phase・未知／重複／欠落キー・`status` が `ready` 以外は
  取り込まない（共通語彙の実装は標準ライブラリだけの `karte/review_envelope.py`。`issue_envelope.review_envelope` は再公開で、
  束縛キーが `issue_envelope.handoff.BINDINGS` と一致することは単体テストが検査する）。期待値は**取り込み成功で消える 1 回限り**
  なので、取り込み済み handoff の再利用も拒否される。期待値の無い取り込みも拒否（fail-close）。
  期待値は進行ポインタの 1 枠だけに保持するため、残っている間は他 Issue 宛も含め主文脈の `ingest-review` を
  拒否する（round 1 でも期待値とレビューアの申告原本を守る）。申告原本のない scope（主文脈取り込み由来）を
  レビューア申告が置換したときは取り込み結果に
  `申告原本のない scope をレビューア申告で置換: <ID>（旧→新）` と出す（検出）。
- **再掲漏れの終了コード（F-375-05）**：保護モードは再掲漏れを警告つきで引き継ぐ。このうち**レビューアが過去に
  申告した（原本がある）是正対象の未解消 finding**（`needs_remediation`）が今回の `ingest-reviewer` 出力に
  再掲されていないときは、台帳は書き込み済み・未解消のまま引き継ぐが、**終了コード 5（`EXIT_INCOMPLETE`）**で
  返し、標準エラーに `未完了: 再掲漏れ <ID>`、標準出力の最後に `未完了（取り込み済み）: …` を出す。出力の欠落
  （切り詰め等）を終了コード 0 の完了にしないため。Codex wrapper は 5 を取り込み失敗
  （`CODEX_REVIEW_INGEST_FAILED`・終了コード 2）と区別し、`CODEX_REVIEW_INGEST_INCOMPLETE`（終了コード 5）として
  「取り込み済み・未完了（round は記録済み・期待値は消費済み）」を返す。同じ handoff を再取り込みせず、主文脈が
  `activate` で期待値を記録し直して再レビューする（F-375-11）。主文脈が足した finding・申し送り／処置不要と決まった finding の不在、
  主文脈専用の追記専用モードは対象外（警告のみ・終了コード 0）。再掲漏れは解消ではなく、取り込み済みの round を
  やり直さず、次のレビューで `status: open|resolved` を明示して再掲させる。
  5 の定義は `karte/exit_codes.py`、`cli.py` のモジュール docstring の終了コード一覧にも載せている。
  Codex wrapper の終了コード一覧（5 は `pr-reviewer` 専用の予約値）は `codex_worktree_exec/README.md`「終了コード」。
- **`decide --finding <ID> [--disposition … --deferred-to … --waived-by … --waived-reason …] [--scope in|out]`**
  （主文脈専用）：オーナー決定を台帳へ直接記録する。`disposition` の付随キー規則は `ingest-review` と同じ。
- **保護モード**：`ingest-reviewer` は常に、申告原本がある Issue（最初のレビューア原本の取り込みが作る）の
  主文脈専用 `ingest-review` も保護モードで動く。両経路で台帳の `disposition` 系とオーナー確定済み `scope` を保持し、専権キーを
  無視して警告する。前ラウンドの未解消 finding の再掲が漏れた場合は変更せず未解消のまま引き継ぎ、
  ID を警告する。解消は `status: resolved` の明示宣言だけである。警告は標準エラーに `警告: …`、
  取り込み結果の標準出力にも対象キー・行と引き継いだ ID を出す。
  保護モードの主文脈 `ingest-review` は新規 finding の追記専用である。既存 ID を再掲すると全件拒否し、
  台帳・原本・進行ポインタを書かない。既存の未解消 finding を省略した場合は引き継いで警告する。
  レビューア原本の `ingest-reviewer` は既存 ID を再掲できる。
  主文脈の `ingest-review` は従来どおり `--issue` / `--round` / `--from` を受け、handoff パス・
  ヘッダ・進行ポインタによる入力制約を課さない。新規 finding はレポートの scope で追加し、
  disposition は未決とする。主文脈による追加はレビューアの申告ではないので申告原本に記録しない。
  原本が壊れている場合は拒否する（終了コード 4）。原本がまだ無い場合の `ingest-review` は
  非保護モードであり、従来どおり専権キーを上書きし、再掲漏れを K-06 で拒否する。
  Codex の agent-command gate は `pr-reviewer` に karte verb を許可しない。Codex 経路では
  `codex_worktree_exec` の外側が同じ検証・取り込みを実行する。
- **handoff ヘッダ**：レポートの先頭（最初の `### ` より前）に `<!-- handoff issue=<N> round=<R> -->` の
  1 行が必須。進行ポインタから決まる取り込み先の Issue と取り込み先の round（`--round` 省略時はポインタの次の round、
  明示時はその値。`check_header` は解決後の round と照合する）に一致しないもの（ヘッダ無し・別 Issue・
  古い／再利用した handoff）は取り込まない（`### new` だけのレポートで別 Issue へ書く取り違えを防ぐ）。
- **Codex 起動の機構（現行手順ではない）**：`pr-reviewer` は Claude 固定で、工程の 2a/2b レビューに Codex 実行者を使わない
  （`.ai/skills/issue-pipeline/SKILL.md`「既定実行者」・Issue #829）。以下は wrapper に残っている機構の動作である。
  この機構では、trusted caller が primary checkout から
  `python3 -m issue_start.readonly_workspace --source <primary> --approval-file tmp/<approval>.json --role pr-reviewer -C <登録済みlinked worktree> --prompt-file tmp/<prompt>.md --output-file tmp/<未作成output>.md --binding-file tmp/<承認済みbinding>.json --model <model> --reasoning-effort <effort>` を実行する。
  readonly入口が承認・binding・入力を検査して linked worktree から executor を起動する。D5 により executor の `-C` と cwd の Git toplevel は一致しなければならず、primary checkout から `codex_worktree_exec` を直接起動する形は拒否される。
  prompt/output/binding は呼び出し側が既存契約に従って用意し、output は未作成の一意なパスを使う。一般 PR レビューで
  承認済み artifact binding を用意する方法は確認できていないため、信頼検査を緩めず起動を停止する。Codex 非ゼロ終了、空出力、進行ポインタ不在・
  Issue/最新 round 不一致、ヘッダ不一致、取り込み失敗では run を完了扱いにしない。正常終了後、wrapper は
  ポインタの Issue と次 round からヘッダを決め、Codex 本文は加工せず、目印行が無ければ先頭に付けて primary checkout の handoff へ保存し、
  `ingest-reviewer` を実行する。呼び出し側へは `取り込み済み: <path> (issue-N round R)` の1行と、取り込み出力の警告行だけを返す（判定の要約は含めない）。
- **オーナー確定の印**：`decide --scope` は申告 scope の原本に `by: owner` の印を足してから
  台帳の scope を更新する。印の保存後に台帳書込みが失敗した場合は、印を保存済みと再適用手順をエラーに表示する。
  次の `decide` または保護モードの取り込みで台帳へ反映する。保護モードの取り込みは毎回、再掲の有無にかかわらず
  オーナー印を台帳の全 finding へ適用する。印の保存自体が失敗した場合は台帳を更新しない。
  印のある finding の scope は保護モードが上書きしない（レビューアの申告は
  原本として記録するだけ。保持した finding ID は取り込み出力に列挙される）。印の無い finding では、
  台帳の値が `ingest-review` 由来でもレビューアの申告が正当な訂正として反映される。
- 申告 scope の原本（`tmp/_karte/issue-<N>.declared-scope.jsonl`）への追記は、既存の全行を検証したうえで
  全体を一時ファイル経由で置換する（途中までの行を作らない）。一時ファイルと置換後の親ディレクトリを
  fsync して置換を永続化し、電源断による長さ0・切り詰めを防ぐ（バックアップ公開時も同様に同期する）。壊れていれば `ingest-reviewer` は
  復旧手順を示して拒否し、主文脈が `python3 -m karte activate --issue <N> --repair-declared-scope` で
  原本だけを修復する。このオプションは envelope 引数と同時指定できない。進行ポインタを動かさず、壊れた行だけを除く（元は `.bak`、
  `.bak.1`、`.bak.2` … と世代を分けて残し、上書きしない）。
  自動修復できるのは原本全体を UTF-8 として読める場合に限る。不正な UTF-8 は拒否し、
  原本を変更せず、バックアップも生成しない。
  バックアップの保存後に原本の書込みが失敗した場合（symlink の検出など）は拒否されるが、
  本処理は保存済みのバックアップを削除しない。
  申告 scope の読取り・追記・修復は `tmp/_karte` をディレクトリ記述子で固定して行い、
  置き場の差替えを検査で検出した場合は拒否する。この保護は scope 原本とそのバックアップに
  限り、writer lock・カルテ本体・進行ポインタまで同じディレクトリを使うことは保証しない。
  修復の最終置換直前に置き場が差し替わると、置換後の検査で拒否しても、固定済みの元ディレクトリ
  内の原本は更新済みの場合がある。一時ファイルやバックアップが別途差し替えられていなければ、
  読取り時の元データを保存したバックアップは残る。
  同じディレクトリへ非協調に書き込める主体が一時ファイルや原本・バックアップを差し替える場合、
  原本・バックアップの整合性は保証しない。例えば一時ファイルを symlink に差し替えられると、
  バックアップ自体が symlink となり元データが保存されないことがある。これは sandbox やアクセス権
  による隔離の代替ではない。
  `pr-reviewer` はこの verb も原本も触れない。
- `--round` 省略時の round は進行ポインタの `round`（0＝未取込。欠落・非 ASCII 数字・負数・Issue 不一致は拒否）＋1 で、ロックの内側で決める。
  台帳が無い Issue の `activate` は round 0 を書くため、その直後に主文脈の `ingest-review` で
  `--round` を省略すると round 1 として取り込む。`ingest-reviewer` も round 0 を自動導出に使う。
  明示した `--round 0` は拒否する。
  保護モードの `ingest-review` は最新 round の明示で同じ round に追記できる。
  ポインタが遅れて省略値が台帳の最新 round と一致した場合も同じ round への追記になる。小さい round は
  拒否し、省略値が次 round なら次 round を使う。範囲外指摘の追記には最新 round を明示する。
  オーナー確定の印で覆しを判定するため、台帳書込みの失敗後に同じラウンドを再試行しても、
  レビューアの新しい scope をオーナーの覆しと誤判定しない。
- `decide` / `activate` / `ingest-review` はどのロールの許可集合にも入れない
  （`agent-command-gate.sh` の `KARTE_SUBCOMMANDS_BY_ROLE`）。`issue-fixer` の許可 verb は従来どおり
  `render`/`append`/`close-attempt`/`check`/`status`。

`handoff-preview`・`handoff-post`・`handoff-recheck` も主文脈専用で、両 gate のロール許可表に追加しない。
Codex では現時点の構成に context-mode の `ctx_execute`・`ctx_execute_file`・`ctx_batch_execute` が提供されていない（F-809-21）。
Claude 側 gate だけがこれらを検査し（`.claude/hooks/agent-command-gate.sh:40,1422`、`.claude/settings.json:14`）、
Codex 側 gate はシェル系ツールだけを見て非シェルツールは対象外とする（`.codex/hooks/agent-command-gate.sh:105,996`、`.codex/hooks.json:19`）。
根拠: `.codex/config.toml`（1〜161 行）に `mcp_servers` 登録がなく、工程ロール（issue-fixer・issue-implementer・pr-reviewer 等）の
Codex custom agent も無い（`python3 -m asset_parity check` の `.codex/agents` 列が `exempt`、
`docs/methods/codex-workspace-binding.md:18-19,275-281`）。`codex_worktree_exec` は同書の起動形（:89-94）で role profile を選び、
profile は filesystem・network の規則だけを定める。MCP サーバの有無は repo 外・非版管理の利用者 `~/.codex/config.toml` に依り、
`serena` の codex 文脈は `execute_shell_command` を除外する（`serena/resources/config/contexts/codex.yml:12-18`）。
Codex が実行するコマンドは `agent_type` を持たず、Codex 版 gate のロール専用層（karte verb の許可表を含む）の対象外で、
Codex 経路で効くのは gate ではなく permission profile である（`docs/methods/codex-workspace-binding.md:160-163`）。
これは「現時点の構成の確認」であって機械的保証ではない。将来 repository または利用者設定に context-mode 等の MCP サーバが
追加されると、Codex gate は検査せず verb のロール拒否は成り立たない。この連携の `agy` は `python3 -m agy_delegate` からだけ起動する子プロセスである。
管理形が許す読み取り専用コマンドは `Get-ChildItem` と `Select-String` に限る。Codex gate は MCP ツール一般を検査しない。
この回帰を検出する試験・gate は今回追加していない（オーナー決定）。根拠の詳細は `.ai/rationale/karte-handoff-verification.md` §4。

カルテの改ざん防止（`karte/model.py` の「改ざん防止の機械的裏付けと既知の限界」）と同じく、
静的検査で閉じきれない面はプロンプト規律・レビュー分離・GitHub 側の保護と併用して塞ぐ
（Issue #129）。

### verdict の定義

`clean` は「未解消 finding が 0 件」ではなく **「`clean` を妨げる未解消 finding が 0 件」**。

- `blocking_findings`（`status --json`）＝未解消の finding のうち、**`harm: real` かつ
  `disposition` が `deferred`/`waived`** のものを除いた残り。これが空のときだけ `clean`。
- そのうち `harm: real` があれば `harmful-open`、無ければ `no-harm-only`。
- `blocking_harmful`＝**`clean` を妨げる実害あり**（`blocking_findings` ∩ `harmful_open`）。
  `harmful-open` の verdict を成立させている当の集合。
- `undecided_disposition`＝`harm: real` かつ `disposition` 未決定のまま未解消の finding。
  **`scope: out` でも免除されない**。
- **`no-harm-only` は「台帳の未解消が全件実害なし」ではない**。意味は「**`clean` を妨げる**
  未解消がすべて実害なし」であり、申し送り（`deferred`）／処置不要（`waived`）と決めた
  `harm: real` の finding は `status: open` のまま別に残りうる。`harmful_open`（`--json`）と
  `status` の「実害あり」行は**台帳上の未解消全件**の内訳なので、そこには残った `harm: real`
  も出る（verdict と食い違って見えるのはこのため）。

#### `harm: real` の 3 集合の包含関係（PR #496 F-495-06）

`undecided_disposition` ⊆ `blocking_harmful` ⊆ `harmful_open`。

| キー | 含むもの | 用途 |
|---|---|---|
| `harmful_open` | 未解消かつ `harm: real` の**全件**（`deferred`/`waived` を含む） | 台帳上の実害ありの内訳 |
| `blocking_harmful` | そのうち `clean` を妨げるもの（＝`disposition` が未決定か `fix-here`） | **verdict `harmful-open` の説明** |
| `undecided_disposition` | さらにそのうち `disposition` が未決定のもの | オーナー判断がまだ要るもの |

`blocking_harmful` と `undecided_disposition` の差は `fix-here`（当該 PR で直すと決めたが
まだ直っていない）の分。`undecided_disposition` が空でも `fix-here` が残れば `harmful-open`
のままなので、**verdict の説明に `undecided_disposition` を使わない**。

消費者には `blocking_harmful` を直接返す。消費者側に集合の積計算を委ねない。

**`status` の本文出力（非 `--json`）も同じ3集合を包含関係順で表示する**（`clean を妨げる未解消` → `clean を妨げる実害あり` → `実害あり・disposition 未決定`）。「実害あり（未解消・申し送り/処置不要と決めたものを含む）」行は
これらとは別の軸（`harmful_open`＝台帳上の未解消全件の内訳）なので、包含関係の 3 行とは
分けて読む。

### `deferred` と `resolved` の取扱い

`status: resolved` は当該PRで実際に直った場合だけ使用する。`deferred` / `waived` は `status: open` のまま台帳に残し、`harm: real` の場合は `Finding.needs_remediation` の集合からだけ除外する。verdict と check はこの集合を入口として共有し、`check` は #614 の担当・検証済み処置による追加除外を行う。無進捗の追加除外は検証済みhandoffを要する。導入根拠は [rationale](../.ai/rationale/karte-review-history.md) を参照する。

### verdict・check と無進捗の除外規則（Issue #503・#683）

無進捗の追加除外は 1 箇所に置く（`finding_handoff_exemption.is_stall_exempt`）。
新しい判定は `karte/finding_record.py` の `Finding.needs_remediation` を経由し、無進捗の追加除外は `is_stall_exempt` に置く。

| 判定経路 | 集合の入口 |
|---|---|
| `status` の verdict | `Karte.remediation_findings()`（`blocking_findings`） |
| `check` の診断網羅要求 | 同集合を当該ラウンドで絞り、`check_diagnosis.exemption_reason` で診断対象外を除く |
| 無進捗検知（`escalate`） | 同集合から `finding_handoff_exemption.is_stall_exempt` を追加で除く `karte/stall_detection.py::stalled_ids` |

`render` の `★無進捗` も `stalled_ids` から引く。

### `check` の判定規則（Issue #503・#614）

```
python3 -m karte check [--issue <N>] [--round <R>]
```

`check` は SubagentStop フック（`.claude/hooks/subagent-stop-gate.sh`）が `issue-fixer` の
停止可否を判定するために使う。**合格（`EXIT_OK`）の条件は次の 2 つを同時に満たすこと。**

1. **当該ラウンドの Attempt が、診断が要る未解消 finding を網羅している。**
   - 対象は「当該ラウンドで挙げられた（`rounds` に `R` を含む）」かつ
     「`Finding.needs_remediation` が真」から診断対象外を除いた finding。
   - **`harm: real` で `disposition` が `deferred` / `waived` の finding は対象から外れる**（上表の集約）。
     診断を求めるべきなのは「これから直す finding」であって「直さないと決まった finding」
     ではない。後者に診断を書かせることは、`.claude/rules/03-operational.md`
     「スコープ拡大禁止」に反する記録を台帳へ入れさせることでもある。
   - 除外した finding は黙って落とさず、`診断不要（…）` 行として理由を出力する。
   - 当該ラウンドの Attempt が 1 件も無ければ `EXIT_ERROR`。
2. **カルテ上の全 Attempt が `close-attempt` 済み**（`### Result k` を持つ）。
   当該ラウンド以前だけでなく、**先のラウンドを名乗った Attempt も含めて全件**
   （`append --round <大きい値>` を逃げ道にしない）。

### 診断対象の追加除外（Issue #614）

`harm: none` に `status` の解除力を与えない原則を維持する。ただし `check` は
「是正担当が割当分を診断したか」を検査するため、次を診断対象外とする。
診断免除は `karte/check_diagnosis.py` に集約する。

- `harm: none / deferred` は #683 の検証済み handoff（`handoff_state: verified`、
  内容ハッシュ・行き先整合）だけ対象外。未検証・変更済みのものは診断必須。
- `harm: none / waived` は #523 の有効な `override_ref` により
  `override_gate.pending` で保留されない場合だけ対象外。
  `waived_by` 自己申告のみでは免除しない。
- `fix-here` は主文脈専用 `karte decide --finding F-... --diagnosis-owner main`
  で明示的に割り当てた未解消 finding だけ是正担当の診断対象外。
  値は `fixer | main`。旧カルテで未記載の場合は `fixer`。
  解消または `fix-here` 以外の disposition へ移った際は `fixer` に戻る。

`scope: out` は免除条件にしない。すべて `status` の未解消集合・verdict・
escalate を変えない。診断対象が空でも当該ラウンドに Attempt がなければ NG、
未クローズ Attempt が残れば NG。役割割当は解消の証拠ではない。
設計理由と制約は `.ai/rationale/karte-check-diagnosis-614.md` を参照。

**互換性**：従来のカルテは新しいフィールドなしで読める。
`diagnosis_owner: main` の指定がある場合だけ新しい行を保存する。
条件を満たした `check` が OK になっても `status` は従来どおりブロックし得る。
従来 `EXIT_ERROR` だったラウンドが `EXIT_OK` になるため、フック・CI の
停止結果は変わり得る。既存の `deferred`/`waived` の出力文言は維持する。

### `change_kind` の語彙（Issue #503 観測2）

`append --change-kind` に指定できる値。類似判定の**宣言信号**（`root_cause` 一致に加えて
`change_kind` 一致か `targets` 交差を見る）の入力であり、飽和検知の材料になる。

| 値 | 意味 |
|---|---|
| `logic` | 処理・分岐・アルゴリズムの変更 |
| `data-structure` | 型・データ表現・スキーマの変更 |
| `interface` | 関数シグネチャ・CLI 面・公開 API の変更 |
| `config` | 設定値・設定ファイル・閾値の変更 |
| `test` | テストの追加・修正 |
| `doc` | **文書だけの変更**（README・`docs/**`・エージェント定義本文・docstring。コードの挙動を変えない） |
| `revert` | 前の変更の取り消し |

- **既存カルテの `config` 記録は遡って読み替えない。** 選択理由と飽和判定への影響は [rationale](../.ai/rationale/karte-review-history.md) を参照する。

### ハンドオフの `out_of_scope_findings`

`issue-implementer` / `issue-fixer` がハンドオフに書く `out_of_scope_findings` も、finding と
同じキー（`harm`/`harm_detail`/`severity`/`scope: out`/`locus`/`summary`/`evidence`/
`expected`/`recheck`）を揃える。主文脈がそれを finding ブロックへ写して `ingest-review` する。
保護モードでは最新 round を `--round` で明示して追記し、レビューアの申告原本には記録しない。
**取り込みの実行は主文脈**で、是正当事者には
`ingest-review` を許さない（`.claude/hooks/agent-command-gate.sh` と
`.codex/hooks/agent-command-gate.sh` のロール別許可表）。

## `harm_detail` の内容 lint（Issue #511）

混入事例と設計判断は [rationale](../.ai/rationale/karte-review-history.md) に記録。以下は現在の拒否条件。

### 何を拒否するか

`ingest-review` は `harm_detail` に次の語彙を検出したら、他の検証エラーと同様に
**レポート全体の取り込みを拒否**し（fail-close）、該当行と検出語を示す。

| 区分 | 語彙（`karte/model.py`） |
|---|---|
| 処置方針（`DISPOSITION_TERMS`） | `対応不要` / `処置不要` / `修正不要` / `対応は不要` / `別 Issue` / `別の Issue` / `申し送り` / `繰り越し` / `据え置き` / `次スプリント` / `本 PR で直す` / `fix-here` / `deferred` / `waived` |
| 判断経緯（`PROCESS_TERMS`） | `オーナー確認済み` / `新規発生ではない` / `差分範囲外` / `スコープ外` |

- 照合は決定論的な部分文字列一致。前処理で ASCII 大小文字を畳み、空白を除去するので
  「別 Issue」と「別Issue」は同一視される。形態素解析器のような外部依存は持てない
  （標準ライブラリのみ）。
- **書き換え先**：`harm_detail` には放置時の実害そのものを書き直す。決まったオーナー判断は
  `disposition` / `deferred_to` / `waived_reason` へ（レビュー担当が書く欄ではない）。
  別 Issue にすべき等の**見立てはどの欄にも書かない**——レビュー担当の申告は `scope: out` まで
  である（`.ai/agents/pr-reviewer.md`）。`expected` は「期待する観測可能な状態」を書く欄であり、
  見立ての退避先ではない。
- **内容lintの適用範囲は新規の `ingest-review` / `ingest-reviewer`**。既存カルテを読む `karte/model.py` の `parse` には適用しない。

### false positive の抑制（`karte/allowlist.py`）

部分文字列一致である以上、**実害そのものを述べるためにその語を使わざるを得ない**ケースが
原理的に残る（例：`karte` 自身をレビューしたときの「`deferred` の finding が診断網羅から
外れない」）。その場合は `karte/allowlist.py` の `ALLOWLIST` へ
`AllowlistEntry(issue=..., term=..., harm_detail=..., reason=...)` を追加する。

- **`reason` は必須**。空のまま登録すると `ValueError` でモジュールの import 自体が失敗する
  （理由なき例外登録を作れない）。`time_fixture_lint/allowlist.py`・
  `asset_parity/exceptions.py` と同じ「消さず理由を残す」運用。
- 抑制の粒度は **`harm_detail` の全文一致**。文面を変更したら登録し直す。
- **まず言い換えを試すこと**。allowlist は逃げ道ではなく、言い換え不能を記録する場所。

### 既知の限界（語彙一致の取りこぼし）

決定論的な語彙一致なので、**語彙表に無い言い回しの処置方針は通る**（fail-open 側）。
本 lint は「観測された混入の型を確実に捕まえる」ことを狙ったもので、処置方針の混入一般を
機械的に完全排除するものではない。契約（`.ai/agents/pr-reviewer.md`）・レビュー分離と
併用する（`karte/model.py` の「改ざん防止の…既知の限界」と同じ多層防御の考え方＝Issue #129）。

## `close-attempt` の既定値解決規則

```
python3 -m karte close-attempt --issue <N> --outcome <fixed|partial|no-change|regressed> \
    [--attempt <k>] [--base <ref>] [--diff-file <path>] [--finding-ids ...] [--note <text>]
```

### `--attempt`（対象 Attempt 番号・Issue #378）

- **省略時**：カルテ上で**未クローズ**（`### Result k` を持たない）Attempt を数える。
  - **ちょうど1つ**なら、それを対象にする（最新でなくてもよい）。「1つ append → すぐ close」
    という一般的な運用ではこれで従来どおり動く。
  - **2つ以上**あれば、どれに記録するつもりか読み取れないため **fail-close**（`EXIT_ERROR`）
    し、未クローズの Attempt 番号を列挙したうえで `--attempt` の明示を要求する。
  - **0個**なら fail-close し、`--attempt` の明示または先に `append` することを促す。
    「0個」は2通りの状態を含みうるため、`--help`・実際のエラーメッセージはそれぞれを
    区別して述べる（F-378-03）——
    - **Attempt が1件も無い**（`append` をまだ1度も呼んでいない）。
    - **Attempt はあるが全件クローズ済み**（結果は既に記録されている）。
- **明示時**：その番号をそのまま使う（既存 Attempt の存在・未クローズであることは
  引き続き検証する）。

複数の Attempt を先に `append` してからまとめて `close-attempt` する運用では、必ず
`--attempt` を明示すること。省略した状態で複数未クローズが残っていると、狙った Attempt
とは違う Attempt へ記録が吸い込まれる事故が過去に2ラウンド連続で発生した（PR #364
是正ラウンド2・3）。

### `--base` / `--diff-file`（実測 touched-set の算出元・Issue #355）

- `--diff-file` を指定すると、そのファイルの内容を unified diff として touched-set を
  算出する（git を呼ばない）。
- 省略時は `git diff --unified=0 --no-color <--base>` を実行する。`--base` の既定は
  `HEAD`。
- **注意（footgun）**：commit・push を済ませたあとに既定 `--base HEAD` で
  `close-attempt` を実行すると、作業ツリーが HEAD と一致しているため diff が**空**に
  なる。この場合は変更前の commit（例：直前の commit 1つだけの場合は `HEAD~1`）を
  `--base` に明示するか、commit 前に取得した diff を `--diff-file` で渡すこと。
- **空 diff は fail-close する**：実測 touched-set が空のまま `--outcome` が
  `fixed` / `partial` / `regressed` だと、無言で `touched: []` が append-only の台帳に
  固定されてしまう（訂正不可）。これを防ぐため、touched-set が空のときは
  `--outcome no-change`（差分なしで解消と判定される finding。例：ドキュメントの解釈違い
  で実装は元々正しかった等）である場合を**除き** fail-close する。

### 宣言 targets と実測 touched の不一致検知（保険的チェック・Issue #378 C）

`close-attempt` は、Attempt の宣言 `targets`（ファイルレベル）と実測 `touched`
（ファイルレベル）が**一切重ならない**場合、警告を stdout に出す（拒否はしない）。
`--attempt` を誤って別の Attempt に向けてしまった場合の事後検知として働く。ただし
touched-set 自体が空（`--base` を誤って空 diff になったケース）は検知できない——
そちらは上記の空 diff fail-close が別途担う。

## 終了コード

`dsv2` に合わせる：`0` OK ／ `2` 未検出 ／ `3` 類似飽和（`append` 拒否）／
`4` 前提違反・検証失敗（fail-close）。加えて `5`（`EXIT_INCOMPLETE`・定義は `karte/exit_codes.py`）は
`ingest-reviewer` が台帳へ**取り込み済み**だが、過去に申告した是正対象の未解消 finding の再掲漏れがあり
完了扱いにしない印（失敗ではない。台帳は書き込み済みで期待値も消費済み・Issue #375）。
主文脈専用の保護モードの `ingest-review` は再掲漏れを警告するだけで、終了コード 5 の対象外である。
`handoff-preview` / `handoff-post` は、転記ブロックを `parse_block` で読み戻して元の内容と一致しない場合
（マーカー文字列を含む等）、`gh` を呼ぶ前に使用エラーとして `4` で拒否する（F-809-20）。

次の入力は例外（traceback の終了コード 1）ではなく `4` で拒否する（上の 4 種に収まる）：

- **不正な UTF-8 の入力**（レポート本文のファイル・標準入力、台帳、進行ポインタ、`--diff-file`）。
- **整数は ASCII 数字だけ**：整数引数（`--issue` / `--round` / `--attempt`）、台帳・ポインタ内の整数
  （`rounds`・`resolved_round`・`round`・`issue`）、finding ID・見出し（`F-<issue>-<seq>`・`# Karte: issue-N`・
  `Attempt N`・`Result N`）の番号。`²` のような非 ASCII 数字や、`int_args.MAX_DIGITS`（18 桁）を超える
  桁数は `4`（Python の変換上限 4300 桁ちょうどは `int()` を通り、`+ 1` した値の `str()` が `ValueError` になる）。
  変換の入口は `karte/int_args.py` の `ascii_int_or_none` / `require_ascii_int` / `parse_int` に
  一本化してある。`+ 1` して書く値（`ingest-review` の `--round` 補完・finding の連番・Attempt 番号）は、
  足した結果も読み戻せる桁数でなければ `4` で拒否する（書けば台帳が以後読めなくなるため）。
- **進行ポインタ `tmp/_karte/active.json` の JSON が壊れている／ネストが深すぎる**（再帰上限の
  `RecursionError` も `4`）。JSON オブジェクトでない中身も `4`。末尾改行付きの `--issue $'5\n'` も `4`
  （検査は `fullmatch`・正規表現の末尾は `\Z`）。`render` の見出しに出す `round` も、`append` の補完と同じ
  読み方（`pointer_completion.recorded_round`）で検証し、整数でない値は `4`（subagent の文脈へ注入される本文に
  検証前の値を出さない）。ポインタが別 Issue を指す・`round` が 0/欠落のときは見出しに出さない。
- **ロック内で拒否された `ingest-review`／`ingest-reviewer`** は共通経路 `ingest_locked` で、どちらも
  `4` を返し台帳・ポインタは書かないが、新規 repo でも `tmp/_karte/` と `.writer.lock` は残る。
  何も作らずに拒否できるのは、ロック前に行う引数・ポインタ・本文の検証だけである。

### scope の出所（#797）

`tmp/_karte/issue-<N>.scope-origin.jsonl` は各 ingest の書込み前 `pending` と台帳書込み後
`committed` を対で保存する。各行は `tx`、`phase`、`round`、`entries`（`id`、`scope`、`source`、
`new`）を持つ。`source` は `main` または `reviewer`。申告原本とは別であり、
この記録は reviewer 申告を作らない。`activate` はどちらも作らない。

消費側は `karte.scope_origin.first_writers(issue, repo_root)` で最初の書き手を取得し、
`karte.scope_origin.reviewer_declarations(issue, repo_root)` で reviewer 申告の round と値を取得する。
辞書に ID がない場合、出所または申告は未証明であり、#523 の消費側は reviewer 申告なしを
「覆しなし」として clean にしてはならない。`unknown` も未証明として扱う。既存履歴や
書込み途中は `unknown` となり、途中失敗からの再試行でも先書き履歴を推定しない。
この API は現時点の scope の書き手ではなく最初の書き手と申告履歴を返す。
申告 API は出所記録で台帳への反映が確定し、かつ原本に存在する申告だけを返す。
原本自体の書込み後に台帳が失敗した申告は返さない。出所の確定書込みが台帳の保存後に
失敗した場合、台帳は保存済みでポインタは進まず、出所は未証明となる。再取り込みせず
`karte render` で台帳を確認し、`karte activate` でポインタを回復する。未証明の出所は
回復後も推測しない。出所記録の消失・破損は
保証を損ない、破損は拒否する。非協調なファイル操作からの完全性は保証しない。
