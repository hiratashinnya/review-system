# オーナー判断の捕捉台帳

実データは非公開リポジトリ `review-system-feedback` の `.ai/feedback/` に置く。この公開 checkout にはコード・schema・合成テストだけを保持する。

`REVIEW_SYSTEM_FEEDBACK_ROOT` に非公開 checkout の絶対パスを設定してから、コード checkout で `python3 -m feedback_ledger` を実行する。直接編集は禁止。下書き・原史料・導出ビュー・検証ログは公開側へ置かない。

[運用手順](../../docs/tools/feedback-ledger-external-storage.md) / [形式契約](../../feedback_ledger/README.md)
