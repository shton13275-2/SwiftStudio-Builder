# プロジェクト状況と目標

## プロジェクト情報
- Project：SwiftStudio-Builder
- Repository：https://github.com/shton13275-2/SwiftStudio-Builder
- Default branch：main
- Client：Windows。ローカル Mac 不要。
- IDE prototype：Python/Tkinter、PyInstaller package。
- Apple build：GitHub Actions macOS runner と Xcode。
- Signing／provisioning：対象外。
- unsigned IPA は通常の iPhone/iPad に直接 install できない。

## 目標
Windows で Swift/iOS project を作成／編集し、ソースをレビューして GitHub に送信、リモート macOS Xcode build を起動、run を追跡、log を確認し、Simulator または unsigned device artifact を取得する。

## 現在の実装
Cloud Builder は repository inspection、Swift compile、Simulator build、unsigned generic-device IPA build、validation、package、artifact upload を行う。再利用 workflow は caller repository から request を受け、指定 target を build する。Windows IDE は project editing、GitHub 接続、source review／commit、workflow dispatch、run／log／artifact 表示に対応する。

## 検証済みの進捗
- C9 自動受け入れ：Windows GUI mock E2E 10/10、Windows SourceKit-LSP live Probe が成功。
- C10 自動受け入れ：21 tests、標準 library typecheck、SourceKit-LSP completion、production client の連続 request が成功。
- Builder CI／Windows EXE packaging smoke は記録された run で成功。
- 実 Windows デスクトップでの対話検証は未完了。
- SourceKit-LSP transport はエディター補完 popup に未接続。エディターは静的 fallback を使用。
- unsigned IPA は物理デバイスへ直接 install できない。

## 残る優先事項
1. 実 Windows desktop で GUI、credential、source submission、dispatch、polling、logs、artifacts を対話検証。
2. 実 token を使った caller repository live build。
3. worker task の詳細 progress と安全な cancellation UI。
4. reusable workflow／tool version pinning と再現性方針。
5. Tkinter UI の段階的 module 化。
6. SourceKit-LSP editor integration の前に async lifecycle／UI regression test を整える。

## 安全性と完了条件
source commit、workflow dispatch、artifact overwrite は明示確認する。Sync Preview は読み取り専用。token を log／file／chat に出さない。unsigned IPA を install 可能と説明しない。完了は実装だけでなく test、docs、CI evidence、必要な実環境検証で判断する。CI green は実行された step のみを証明する。
