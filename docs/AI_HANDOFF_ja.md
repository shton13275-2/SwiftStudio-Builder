# SwiftStudio Builder — AI 引き継ぎとプロジェクト規則

## 最初に読む
PROJECT_STATUS_ja.md、次に本書、ARCHITECTURE_ja.md、IDE_ARCHITECTURE_ja.md、IDE_INTEGRATION_API_ja.md、関連コード／test。

## プロジェクト
- Repository：https://github.com/shton13275-2/SwiftStudio-Builder
- Branch：main
- Client：Python/Tkinter Windows IDE prototype、単体 EXE。
- Cloud builder：Xcode を備えた GitHub Actions macOS runner。
- 目標：Windows で Swift/iOS project を編集し、レビュー済み source を GitHub に送信、remote build を起動、結果追跡、Simulator または unsigned device artifact を取得。
- signing／certificate／provisioning／physical device install は対象外。

## 開発ワークフロー
ユーザーは初心者で、手動コード手順より repo への直接編集と完成した結果を希望。重要な変更を日本語で説明し、小さく変更し、test／CI を確認し、docs を更新する。推測を避ける。

## 現在の実装
Cloud Builder：Swift project inspection、sample compile、unsigned Simulator build／package、reusable caller workflow、unsigned device IPA build／validation、manifest／checksum／artifact upload。
Windows IDE：project create/open、tree／tabs／save、GitHub repository／branch、source preview／commit、cloud dispatch、run／job／log／diagnostic、artifact list／download／ZIP inspection、Auto Track、read-only Sync Preview、static fallback completion、SwiftUI Mirror Preview。

## 検証と制約
- C9 Windows GUI mock E2E：10/10。live SourceKit-LSP Probe も成功。
- C10 Windows Probe #123：21 tests、standard-library typecheck、raw completion 200件、production client の連続3回 completion 200候補が成功。
- Builder CI #123 と Windows EXE Build #123 成功。
- 実 Windows desktop の対話検証は未完了。
- SourceKitLSPClient は editor completion popup に未接続。static fallback を使用。
- EXE CI は8秒間の process-liveness smoke のみ。

## 今後の作業規則
1. 編集前に最新 Actions と main commit を確認。
2. 関連 docs／source／tests を読む。
3. 焦点を絞った変更を行い、無関係な UI refactor を避ける。
4. regression test を追加／更新。
5. 連続更新前に最新 file SHA を取得。
6. CI の実際の conclusion／log を確認。queued／cancelled／superseded／failed は成功ではない。
7. 必要に応じ PROJECT_STATUS、handoff、roadmap／backlog を更新。
8. 変更、証拠、制約、次の優先事項を報告。

## 安全性とリモート変更
source commit、workflow dispatch、artifact overwrite は UI で明示確認。remote deletion を自動実行しない。token を log／file／chat に出さない。Windows Credential Manager を検証して使う。file filter は秘密情報がない保証ではない。unsigned IPA を通常の iPhone/iPad に install 可能と主張しない。

## C9／C10 の記録
C9 は Swift 6.4.3 Windows installer、SDKROOT 検出、標準 library typecheck、SourceKit-LSP completion 200件で自動受け入れ条件を満たした。C10 は段階別 metrics、generation gate、直列化 request、cancel／timeout recovery、regression test を実装。詳細は C10_PERFORMANCE_STABILITY_ja.md。C10 は最終 planned stage で、以後は保守／実用改善のみ。
