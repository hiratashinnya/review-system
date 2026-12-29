# Issue #895 設計文書（WU-B）

## 読む順

1. [895-method-design.md](895-method-design.md)：第4版。方式比較、責務境界、受け渡す観測値と受理条件、公式文書と実機観測、移行・検証の候補。
2. [issue_pipeline/transition/](../transition/)：工程遷移の唯一の規範定義と初回再生用ケース。工程順・状態別規則・50遷移の区分は方式設計へ複製しない。

方式設計はtransition定義を実行する側の責務・入力・証拠・失敗時の扱いを定める。遷移の判定規則を別に持たない。transition定義の参照先は `issue_pipeline/transition/change-lifecycle.json` v0.3.0 である。`replay-cases.json` と `review-cases.md` は説明と未実行の確認案であり、規範ではない。最終再読ではJSON parseとreplay-cases.jsonのdefinition binding一致を確認した。停止要求の対象を現在のRunと照合する方法は未決で、定義の `Q-STOP-TARGET-MATCH` に選択肢と推奨を置いた。

正式採否、AC3の全判断母集団、50遷移の最終区分、通過IDの経路trace、AC17の未観測条件は未確定または未作成である。本文の案は承認済み実装仕様ではない。
