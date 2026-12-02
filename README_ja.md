# SwiftStudio Builder

SwiftStudio Windows IDE 向けの GitHub Actions ベースのクラウドビルドエンジン。

## ビジョン
Windows 上で Swift/iOS プロジェクトを編集し、GitHub にソースを送信、GitHub-hosted macOS runner 上の Xcode でビルド／テストし、成果物とログを IDE で確認する。Apple の Xcode や SDK を Windows 上に再実装するものではない。

## 検証済みの機能
- v0.5：Swift サンプルのコンパイル／起動確認、iOS Simulator サンプルのビルド、アプリ検証、ZIP／manifest／SHA-256 作成、成果物アップロード。
- v0.6：バージョン付き要求／結果 JSON 契約、入力検証、再利用可能 Actions workflow。
- v0.7：呼び出し元プロジェクトの Simulator ビルド、scheme 検出、アプリ検証、成果物アップロード。
- v0.8：GitHub 連携、ソースレビュー／コミット、workflow dispatch、実行／ログ／成果物 UI。
- v0.9：同梱サンプルの署名なし汎用 iOS デバイス IPA ビルド／検証。

署名なし IPA は通常の iPhone/iPad に直接インストールできない。署名、証明書、provisioning、物理デバイスへのインストールは対象外。

## Windows アプリ
Python/Tkinter の IDE プロトタイプと PyInstaller 単体 EXE がある。プロジェクト作成／編集、GitHub 接続、ソース送信、クラウドビルド、ログ／成果物確認、Auto Track、読み取り専用 Sync Preview、静的補完、SwiftUI Mirror Preview に対応する。

EXE CI の8秒間プロセス生存テストは起動確認に限られ、対話的 GUI の完全検証ではない。実 Windows デスクトップでの操作確認は別途必要。

## CI 記録
- Builder CI #569 成功：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865223
- Windows EXE Build #49 成功（パッケージ化と8秒間の起動スモーク）：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865241
- C9 SourceKit-LSP Windows Probe #119 成功：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46564578830
- C10 Windows Probe #123 成功：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175402

## ドキュメント
[日本語ドキュメント一覧](docs/README_ja.md) から読み進める。英語版はそのまま保持する。
