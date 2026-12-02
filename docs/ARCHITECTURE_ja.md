# SwiftStudio Builder アーキテクチャ

## 目標と境界
Builder は SwiftStudio Windows IDE 用のクラウドビルドエンジン。Windows クライアントが Swift プロジェクトを編集し、レビュー済みソースを GitHub に送信する。GitHub-hosted macOS runner が Apple 純正の Swift／Xcode／SDK を使用する。Builder は Xcode、Apple compiler／SDK、署名／provisioning 基盤の代替ではない。

## ビルドフロー
Windows IDE → ローカル Swift/Xcode プロジェクト → ソースレビューとコミット → 呼び出し元 workflow dispatch → macOS 上の再利用 Builder workflow → 要求／パス検証 → 検査またはビルド → 出力検証／パッケージ化 → 成果物アップロード → IDE で実行／job／log／artifact を確認。

## Builder ターゲット
- 検査：Swift ファイル、Swift Package manifest、Xcode container を検出し構造化結果を出力。
- Swift コンパイル実験：管理されたサンプルを macOS でコンパイル／起動確認し、toolchain と診断を記録。
- iOS Simulator：workspace/project と shared scheme を検出し、署名なしビルド、Info.plist／Bundle ID／実行ファイル検証、ZIP／manifest／report／SHA-256 を作成。
- 汎用 iOS device IPA：署名なしビルド、アプリ検証、Payload 配下への格納、ZIP の整合性／安全なパス検証、manifest／SHA-256 作成。

署名なし IPA は通常の iPhone/iPad に直接インストールできない。署名、証明書、provisioning、デバイスインストールは対象外。

## 統合とセキュリティ
要求／結果 JSON Schema は builder/integration/ にある。要求検証は絶対パス、traversal、未知フィールドを拒否する。呼び出し元 template は templates/swiftstudio-cloud-build.yml、再利用 workflow は .github/workflows/builder-integration.yml。現在 main を参照しており、version pinning は未解決。

呼び出し元コードと依存関係は信頼せず、パスを検証し、最小権限を使う。Windows token をクラウドビルドへ渡さない。ログ／成果物に認証情報を含めない。ソースコミット、dispatch、上書きは明示確認する。Sync Preview は読み取り専用で、リモート削除を自動実行しない。
