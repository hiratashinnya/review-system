# Issue #895 設計文書

## 読む順

1. [工程の定義の説明](../transition/change-lifecycle.md)：16工程の順序、終わりの条件、止まったときの行き先。規範は [change-lifecycle.json](../transition/change-lifecycle.json) 1.0.0 の一つだけで、ほかの文書に遷移の規則を複製しない。
2. [895-method-design.md](895-method-design.md)：方式の比較、責任の分け方、定義を動かすプログラムへの要求、既存の決定との関係、実機の観測。
3. [895-conformance.md](895-conformance.md)：ほかの Issue の PR が設計に反していないかを見るチェックリストと、修正の完了（#898）を判定する検証。
4. [895-resolution-map.md](895-resolution-map.md)：不具合・欠け・関連 Issue と、解消先・実装のまとまり・順番の対応。
5. [architecture/](../architecture/)：設計書 v0.9.6、その記録編、要件書。

[replay-cases.json](../transition/replay-cases.json) と [review-cases.md](../transition/review-cases.md) は、定義を過去の事例で確かめた記録であり、規範ではない。

## まだ決まっていないこと

方式の採否、過去の50の動きの最終区分、定義と設計書の最終承認は、オーナーの判断前である。したがって、ここにある文書は承認済みの実装仕様ではない。
