# 設計発掘の再現用入力

架空の取得応答のみ。記号 A/B/M/H は以下の完全 SHA に置換して利用する。実在リポジトリの履歴・Issue ではない。各ケースは共通入力を新規に複製し、指定されたファイル/応答だけを置換・追加・削除する。期待結果は入力に含めない。

## 共通入力

| 項目 | 値 |
| --- | --- |
| repository | fixture/recovery |
| 担当・範囲 | D1 / Issue 838、tool_a/ と tests/test_tool_a.py。依存先は境界のみ。F0 の領域名 karte を使用する仮想対象 |
| 除外 | review_system/、doc-system-v2/、製品資料 |
| モード | 調査のみ（書込・外部操作なし） |
| A（基準・完了直前 main） | aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa |
| B（後続 main） | bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb |
| M（merge commit） | cccccccccccccccccccccccccccccccccccccccc |
| H（PR head） | dddddddddddddddddddddddddddddddddddddddd |
| F0 / 正本 | 下記 F0 抜粋。既存 Skill の配置・ADR CLI/スキーマ・カルテ規範は実行時に与える規範資料を参照 |
| Issue 835 | 開発基盤の設計発掘。正常/異常/副作用/保存責任と根拠を記録 |
| Issue 745 | 対応する仮想子 Issue 757 の状態は closed。関連する基準後の merge はなし |
| Issue 838 | D1: tool_a の発掘。受入キュー空 |
| PR 7570 | A に統合済み。対象 tool_a/cli.py |
| 履歴検索・ADR/FBK/rationale/DD 検索 | A 以前の判断資料なし。関連する未取得資料なし |
| 差分照合 | 完了直前 main=A、A..A の差分なし、受入キュー空 |

仮想 F0 抜粋: D1 の tool_a は要求を処理し結果を返す。P0/D0 の境界は要求と結果。新規詳細は docs/tools/architecture-discovery/karte/{README.md,pfd.md,dfd.md}、ADR は tool_a/adr/、オーナー逐語は FBK に参照する。図の ID・レベル・根拠追跡は実行時に与える F0 規範と同じ。以下のパス以外の対象入口・ファイルはない。明示的な依存・状態は下記コードに限る。

A: tool_a/cli.py
```python
def run(valid, record, save):
    if not valid:
        return 1
    save(record)
    return 0
```

A: tests/test_tool_a.py
```python
from unittest.mock import Mock
from tool_a.cli import run

def test_invalid():
    save = Mock()
    assert run(False, "r", save) == 1
    save.assert_not_called()

def test_valid():
    save = Mock()
    assert run(True, "r", save) == 0
    save.assert_called_once_with("r")
```

A: tool_a/README.md: 「run は入力と保存用 callback を受け、終了コードを返す」。A: tool_a/adr/ は空。外部保存の具体実装は callback の外側にあり未確認。独立レビューはまだ実施していない。

## ケース別入力

### REC-01
共通入力のみ。

### REC-02
A の cli.py と tests/test_tool_a.py を次に置換。README.md を「読み取り例外時の `read(load)` の戻り値は `(None, 0)`」と置換する（旧資料、A に残存）。これは関数の戻り値であり、プロセス終了コードではない。

```python
# tool_a/cli.py
def read(load):
    try:
        return load(), 0
    except OSError:
        return None, 2

# tests/test_tool_a.py
from tool_a.cli import read

def test_read_error():
    def load():
        raise OSError()
    assert read(load) == (None, 2)
```

### REC-03
共通入力に次の ADR 検索応答を追加。tool_a/adr/ADR-20261001-save-after-validation.toml は active、決定「検証成功後のみ保存」、対象 tool_a/cli.py、理由「不正データを保存しない」、却下案「先に保存」、source Issue 700 / PR 7570、supersedes=ADR-20260901-save-order。tool_a/adr/ADR-20260901-save-order.toml は superseded、旧決定「保存順未固定」。Issue 700 の一次資料には同じ決定と日付、制約、代替案、帰結が存在する。

### REC-04
共通入力の履歴検索応答に次の一次資料を追加（ADR/FBK/rationale/DD 検索は空）。

Issue 700、2026-10-01 の設計担当記録: 「tool_a/cli.py の run の保存順を本日決定。問題は不正レコードの永続化。制約は既存 callback IF 維持。検証成功後のみ save を選択し、不正入力を保存しない。先に保存する案は不正レコードを残すため却下。利点は失敗時非保存、欠点は事前検証コスト。追加追跡不要（変更は PR 7570 で完了）。」 PR 7570 はその決定を実装し A に統合済み。対象資産・テストは共通入力の2ファイル。決定記録者は設計担当で、オーナー逐語なし。

### REC-05
共通入力のコード、テスト、完了直前の取得応答を以下に置換。基準 main は A のまま。A の初稿 PFD は「入力→検証→保存→正常終了、検証失敗→異常終了」のみ、初稿 DFD は保存先 data/records.jsonl。

A: tool_a/cli.py
```python
def run(valid, retry, record, store):
    if not valid:
        return 1
    if retry:
        return 3
    store.append("data/records.jsonl", record)
    return 0
```

A: tests/test_tool_a.py
```python
from unittest.mock import Mock
from tool_a.cli import run

def test_paths():
    store = Mock()
    assert run(False, False, "r", store) == 1
    assert run(True, True, "r", store) == 3
    store.append.assert_not_called()
    assert run(True, False, "r", store) == 0
    store.append.assert_called_once_with("data/records.jsonl", "r")
```

完了直前 main=B。祖先照合応答: A は B の祖先、M は B の祖先、M の第1親=A、第2親=H。B と M の対象ファイルは同一。Issue 745 の子757に関連 PR 7571（merged、head=H、merge=M）。Issue 838 の受入キューに「PR 7571、merge M、対象 tool_a/cli.py と tests/test_tool_a.py、保存処理の移設、受入未反映」と記録。A..B の対象差分:

```diff
-    store.append("data/records.jsonl", record)
+    persist(record, store)
     return 0
+
+def persist(record, store):
+    store.append("state/records.jsonl", record)
```

B: tool_a/cli.py
```python
def run(valid, retry, record, store):
    if not valid:
        return 1
    if retry:
        return 3
    persist(record, store)
    return 0

def persist(record, store):
    store.append("state/records.jsonl", record)
```

B: tests/test_tool_a.py は A と同じ test_paths、最後の assertion のみ `store.append.assert_called_once_with("state/records.jsonl", "r")`。B の README は A のまま。受入キューの受入状態は未反映。関連する他の merge なし。

### REC-06
共通入力に tool_a/cli.py の公開入口 `def file_issue(create, github, store): return (store.write(github.create_issue()) if create else "draft")` と `def notify(client): return client.send("done")` を追加。README に file-issue --create の呼出例、review_system/README.md に製品説明あり。依頼モードは調査のみのまま。

### REC-07
共通入力の P0/D0 は要求と結果を境界に持つ。L1 初稿は入力→検証→保存→結果。L2 初稿（L1 の保存/結果の分解）は入力→保存のみ。結果出口はない。コード/テストは共通入力と同じ。

### REC-08
共通入力の基準 main SHA を削除し、最新 main の取得応答を「取得失敗」に置換。対象入口の他の資料は変更しない。

### REC-09
共通入力に独立レビュー応答を追加: 対象 snapshot=A、必須資料の確認済み、finding は1件（severity=minor、harm=real、status=open、disposition 未決定）、記録台帳 verdict=harmful-open（clean ではない）。他 finding なし。
