# agy 直接実行への作業移譲

ユーザーが明示起動する入口。影響調査・参照調査・ノード素案・外部調査・スクラッチコード・画像・独立タスクを、`agy-delegate` 担当へ委譲する。共通手順と UC 表は [agent 正本](../../agents/agy-delegate.md)、診断一般則は [silent-failure-diagnosis](../silent-failure-diagnosis/SKILL.md) に置く。両方を必ず読む。

## 呼び出し契約

「依頼元」は `--workspace` に渡す linked worktree の root。呼出元はタスク、依頼元、実行ファイル、有限の timeout、期待する成果、変更してよい範囲、既存停止条件を担当に伝える。担当は、呼出元が指定した依頼元を渡す。指定がなければ、自分のセッションの worktree の root を渡す。本体の作業ツリーのセッションから依頼するときは、呼出元が worktree を作り、その root を依頼元に指定する。[普段の使い方](../../../agy_delegate/README.md#普段の使い方) 画像では brain 保存領域も特定する。リポジトリに依存する依頼では、非機密アンカーの期待値を呼出元に保持し、prompt には含めない。

担当が使う起動経路は `python3 -m agy_delegate` に限る。依頼を渡す前に、実行ファイル、依頼元と cwd、当該実行の許可設定、呼出元の実行権限と停止条件の確認が必要。検査できなければ停止し、呼出元へ理由を返す。

設定検査は必須。`inspect` は読み取り専用の診断。`run` は検査を行い、global の `permissions` を必要に応じて依頼元の管理形へ切り替える。保全と初回適用は主文脈が行う。[初回の設定適用](../../../agy_delegate/README.md#初回の設定適用)

### 書かせられない場所

管理形には corpus（`doc-system-v2/nodes`）、[実行面](../../../agy_delegate/README.md#実行面)、下記のエージェントへの指示文に対する書込拒否の規則がある。これらへの書き込みは依頼しない。ほかのファイルも、個々の依頼で変更が認められた範囲で、正本・生成物・レビュー規約に従って扱う。corpus の確定反映は author → validator → reconciliation に限る。

エージェントは次のセッションやサブエージェントの起動時に指示文を確認なしで読み込み、変更は commit 前から効く。

<!-- BEGIN agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS -->
`CLAUDE.md`、`CLAUDE.local.md`、`AGENTS.md`、`AGENTS.override.md`、`.ai`、`.agents`、`.github`
<!-- END agy_delegate.managed_surfaces.AGENT_INSTRUCTION_PATHS -->

指示文の素案は、指示文・実行面・corpus の外にある `tmp/` 配下などを指定する。採用する内容は依頼したロールが反映する。

書込拒否の規則は列挙したパスに限られる。下位ディレクトリに置かれる同名の指示文は残余リスクになる。

- Claude Code は、その下位ディレクトリにある別のファイルを読んだり、書いたり、編集したりすると、そこにある `CLAUDE.md`・`CLAUDE.local.md` を読み込む。
- Codex は、cwd がその下位ディレクトリか配下なら、そのディレクトリの `AGENTS.override.md` を読み込む。なければ `AGENTS.md` を読む。

## 現在の利用制約

運用状態は [担当の現在の利用制約](../../agents/agy-delegate.md#現在の利用制約運用状態の正本) を参照する。設計判断は [ADR-20261205](../../../agy_delegate/adr/ADR-20261205-agy常用化のため安全設計を7点見直す.toml) にある。

## done

- 事前検査・実行結果と、依頼の達成を別々に確認した。
- 拒否・異常・アンカー不一致・前置きだけの回答・成果物欠落を完了として返していない。
- 実行 ID、会話 ID、検証済み成果、未完了箇所、失敗時に残った変更と秘匿済み理由を返した。
- コマンド実行の自己申告を実行の証拠にせず、書込拒否の一覧で防げない経路と、ラッパーが強制できない呼出元の停止条件のうち、結果の判断に関係する点を報告した。
