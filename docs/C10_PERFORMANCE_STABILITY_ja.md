# C10 — パフォーマンスと安定性

## 状況
C10 の自動受け入れ条件は 2026-12-01 に完了。実デスクトップ検証とエディターへの SourceKit-LSP 統合は未完了の制約として扱う。C10 は計画上の最終ステージであり、C11 以降は計画しない。

## 実装
- completion の debounce、SourceKit-LSP request、応答正規化、fallback 候補順位付け、UI 描画の各段階を計測。
- サンプル数、中央値、P95、最小値、最大値を集計する bounded metrics と JSON export。
- 古い予約 callback を無効化する generation gate。
- SourceKitLSPClient の stdin 書き込み直列化、request ID 同期、cancelRequest、timeout 後の cleanup／recovery、server error 処理。
- 並行 request、timeout、cancel、malformed response、empty result などの回帰テスト。
- Windows で production client を使い3回連続の実補完を行う Probe を追加。

## 検証
- Windows Probe Run #123 成功：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175402
- Windows テスト21件成功、標準ライブラリ typecheck 成功、SourceKit-LSP completion 200件。
- production SourceKitLSPClient の連続3要求が成功し、各200候補を返した。
- completion request：3サンプル、中央値47.100 ms、P95 766.437 ms、最小39.162 ms、最大766.437 ms。
- response normalization：中央値0.018 ms、P95 0.023 ms。
- Builder CI Run #123 成功：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175484
- Windows EXE Build Run #123 成功：https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175429

3サンプルの値は安定した性能基準ではない。初回要求が遅く P95 に影響しているため、参考値として扱い、厳格な時間 CI 閾値を設けない。

## 残る制約
SourceKit-LSP client はエディター補完 popup に接続されておらず、エディターは静的 fallback を使う。ライブ計測は別の Windows Probe によるもので、IDE の対話入力を通じた計測ではない。EXE CI はプロセスが8秒間生存することのみを確認し、実デスクトップの GUI 動作は未検証。以後は保守と実用的改善のみ。
