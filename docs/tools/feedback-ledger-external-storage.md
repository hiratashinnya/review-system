# フィードバック台帳の外部 checkout（移行準備）

## CLI 契約

コード checkout と台帳 checkout を独立させる。外部台帳は既存の
`.ai/feedback/{ledger,queue,triage}` 構造と ID・TOML バイト列を維持する。
`--root` はコード資産の検査対象、`--ledger-root` は台帳の Git checkout の
絶対パスであり、両者は重ならず同じ Git common directory を共有しない。
未指定時は従来の挙動を維持する（移行完了までの互換性）。

```sh
python3 -m feedback_ledger --ledger-root /absolute/private-checkout check --canonical --require-base
python3 -m feedback_ledger --ledger-root /absolute/private-checkout status
python3 -m feedback_ledger --ledger-root /absolute/private-checkout new-entry --from tmp/_feedback/example.toml
```

外部モードでは draft、writer lock、保存・参照、L6/P1 の Git base、
render 設定・原史料は台帳 checkout を基準とする。L2 の資産存在検証のみ
コード checkout を基準とする。検証例外は台帳 checkout の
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
実データの移行・削除・公開設定変更はこの準備変更に含まない。

## 運用接続（切替準備）

コード checkout の外に承認済み `review-system-feedback` の checkout を用意し、
`REVIEW_SYSTEM_FEEDBACK_ROOT` にその絶対パスを設定する。CLI・Karte・ADR・週次計測は
同じ設定を使用する。設定された値が空・不正、または origin の fetch/push URL が承認済み
リポジトリと一致しない場合は拒否する。URL 一致は GitHub の可視性の認証ではない。
`--ledger-root` と環境変数の異なる指定も拒否する。
`.ai/feedback-external-required` を置く切替段階では、未設定の従来経路も拒否する。
合成テスト用の独立 checkout はマーカーも環境変数もない状態で明示指定できる。
公開側の実データ除去およびマーカー有効化は、非公開環境の実測と公開 CI の合成化後に行う。
