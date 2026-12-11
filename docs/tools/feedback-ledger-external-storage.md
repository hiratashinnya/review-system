# フィードバック台帳の外部 checkout（非公開運用）

## CLI 契約

コード checkout と台帳 checkout を独立させる。外部台帳は既存の
`.ai/feedback/{ledger,queue,triage}` 構造と ID・TOML バイト列を維持する。
`--root` はコード資産の検査対象、`--ledger-root` は台帳の Git checkout の
絶対パスであり、両者は重ならず同じ Git common directory を共有しない。
実運用では `REVIEW_SYSTEM_FEEDBACK_ROOT` を設定する。公開 checkout のマーカーがある場合、未設定・不正な接続先は拒否する。

```sh
python3 -m feedback_ledger --ledger-root /absolute/private-checkout check --canonical --require-base
python3 -m feedback_ledger --ledger-root /absolute/private-checkout status
python3 -m feedback_ledger --ledger-root /absolute/private-checkout new-entry --from tmp/_feedback/example.toml
```

外部モードでは draft、writer lock、保存・参照、L6/P1 の Git base、
render 設定・原史料は台帳 checkout を基準とする。L2 は通常の資産をコード checkout で検証し、移設した既存台帳・原史料・例外設定の参照は非公開 checkout の対応パスだけを検証する。検証例外は台帳 checkout の
`.ai/feedback/migration_allowlist.json` から読み、コード側の実データへ
fallback しない。ファイル不在は例外なし、存在時は各 CLI・直接 API 操作の開始時に JSON 配列と
全登録（理由必須、文字列型、値全文一致の登録）を検証する。同じ root の入れ子では検証済み設定を
共有し、不正なら CLI は終了コード4、直接 API は例外で拒否する。
従来モードの登録先は `feedback_ledger/migration_allowlist.json`。外部モードではそこに
実データを追加しない。外部モードの出力を公開ログへ書かない。

## 移行完了条件（未完了の間は運用切替しない）

- 保存先の Private 設定・アクセス権・バックアップを確認する。
- 原本・改訂案・棚卸し・原史料・導出ビュー設定・実データ固有例外を
  退避し、移行前後のパス集合・バイト列・参照整合性を検証する。
- Karte/ADR/週次レポート等の直接参照、Skill、権限制御、CI を切り替える。
  公開 CI では合成 fixture のみを用い、実台帳の検証は非公開環境で行う。
- 公開側への新規記録・誤 push を拒否する検査を整備してから、
  退避済みデータを公開ブランチから除去する。
- 公開済み履歴・派生ログ・コメントの処置は別途決定する。

外部パスの検査は GitHub の公開設定や remote のアクセス権を認証するものではない。
公開設定の変更、Git 履歴の改変、過去のログ・コメントの削除はこの切替に含まない。

## 運用接続

コード checkout の外に承認済み `review-system-feedback` の checkout を用意し、
`REVIEW_SYSTEM_FEEDBACK_ROOT` にその絶対パスを設定する。CLI・Karte・ADR・週次計測は
同じ設定を使用する。同じ値を設定した複数のコード worktree は同じ非公開台帳を参照する。
コード worktree isolation だけでは外部台帳の書込み隔離を保証しない。設定された値が空・不正、または origin の fetch/push URL が承認済み
リポジトリと一致しない場合は拒否する。URL 一致は GitHub の可視性の認証ではない。
`--ledger-root` と環境変数の異なる指定も拒否する。
公開 checkout の `.ai/feedback-external-required` により、未設定の従来経路と公開側への直接台帳書込みも拒否する。
合成テスト用の独立 checkout はマーカーも環境変数もない状態で明示指定できる。
合成テストの fixture は呼出元の運用環境変数を除去して終了時に復元する。運用接続テストのみ専用の合成 root を設定する。
公開 Tests CI の全テストでは別の合成台帳を運用設定に注入し、実行前後のファイルバイトと Git HEAD の不変性を検査する。
公開 CI は合成テストと公開データ混入検査を行う。`gitgate push` は送信対象の Git 履歴にある保護パスの新規・変更を拒否する。任意の生の git push や、別名ファイルへの転載をすべて防ぐ機構ではない。非公開 CI の検証コードはレビュー済み SHA に固定し、コード更新後はレビュー・検証済みの SHA に切り替える。

Claude Code のファイル直接編集禁止は公開・非公開 checkout の台帳・原史料・移行対応表にも適用する。導出ビューは生成物なので、正常終了した render の出力でのみ更新する。旧メイン checkout 相対パスの実測は外部絶対パスの権限制御の実効性を証明しない。
現行の外部絶対パス設定は Claude Code 実機で未検証。設定は OS レベルのアクセス制御を代替しない。

### 初回ローカル設定

コード checkout と並列に非公開リポジトリを clone し、コード checkout を作業ディレクトリとして次を設定する（例）。

```sh
export REVIEW_SYSTEM_FEEDBACK_ROOT="$(realpath ../review-system-feedback)"
python3 -m feedback_ledger check --canonical --require-base
```

非公開台帳の下書き・変更・生成ビューの commit/push は非公開 checkout の Git 履歴にだけ行う。公開コード checkout に copy しない。非公開側の GitHub Actions で実データを検証する。

### 工程 dispatch の入力検証

工程 dispatch はコード側の artifact の commit/digest 束縛を維持し、外部台帳は独立した Git 証拠として検証する。
非公開 checkout のローカル HEAD を OID に固定し、台帳・改訂案・棚卸しの TOML と allowlist のパス集合・バイトを照合する。
未commitの変更・追加・削除、symlink、検証中の HEAD 変化を拒否する。外部台帳は参照索引には含めるが、コード側の工程入力artifactの候補にはしない。
正規 CLI で確定した判断は非公開 checkout に commit すれば工程から参照できる。
`origin/main` との一致や取得済み追跡参照の存在、push・merge は工程 dispatch の前提にしない。
未commitの台帳入力がある場合は、正規の記録・検証を終えて非公開 checkout へ commit してから再実行する。
接続先の検査・非公開側の CI・既存の commit/push/merge の認可は維持する。ローカル OID 照合は remote の最新性・承認者認証を保証しない。
