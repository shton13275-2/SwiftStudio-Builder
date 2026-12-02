# ロードマップ

## 完了したマイルストーン
- v0.1 Actions scaffold：repository、README、macOS workflow、Builder entry point、config validation。
- v0.2 Swift project inspection：Swift file／package／Xcode container detection、JSON report、test／CI。
- v0.3 Swift compile experiment：macOS 上で制御された Swift sample を compile、diagnostic／report。
- v0.4 Simulator build prototype：署名なし Simulator sample、app bundle validation。
- v0.5 packaging：ZIP、safe path、manifest／SHA-256、artifact upload。
- v0.6 reusable request/result interface：versioned schema、path validation、reusable workflow。
- v0.7 caller Simulator build：workspace／project／scheme detection、build、validation、upload。
- v0.8 cloud build trigger／IDE handoff：workflow template、GitHub client、source commit、dispatch、run／job／artifact UI。
- v0.9 unsigned generic-device IPA：sample build、package、validation、upload。caller project live build は未検証。

## SwiftUI Mirror Preview
- Batch 1：Rectangle／RoundedRectangle／Circle／Capsule／Ellipse／Divider、fill／stroke、Canvas 描画。PR #2 merged。
- Batch 2：static overlay、alignment、clipShape limitation diagnostics。PR #3 merged。
- Batch 3：Image asset placeholder、systemName の Unicode stand-in。PR #4 merged。
- Stage 4：project-local PNG／GIF／PPM／PGM と xcassets image-set の読み込みを実装中。CI fixture 修正履歴あり。CI 検証前に完了扱いしない。
- 今後：実アセットと image sizing、device dimensions／Safe Area、Spacer／alignment、未対応構文診断の改善。

## Windows IDE
実装済み：Tkinter editor、starter project、tree／tabs／save、GitHub workflow integration、artifact UI、PyInstaller EXE、read-only Sync Preview、bounded binary submission、static completion、workflow config warning。
未完了：実 Windows desktop validation、詳細 worker progress／cancel UI、main.py の段階的分割。

## Swift editor intelligence
静的 fallback、popup 操作、SourceKit-LSP detection、JSON-RPC transport groundwork を実装。C9 で Windows standard-library typecheck と nonempty live completion を検証。C10 で transport concurrency／timeout／cancel を強化。ただし SourceKit-LSP は editor completion popup に未接続。静的 fallback を維持する。

## 再現性／保守
- [ ] reusable workflow／tool revision pinning または release update policy。
- [ ] job timeout／runner policy。
- [ ] Builder version metadata 一元化。
- [ ] UI orchestration／network worker state test。
- [ ] repair backlog の監査項目を解決。

## 完了規則
実装、テスト、docs、関連 CI／runtime evidence がそろった場合のみ milestone complete。green run は実行された step だけを証明する。queued／cancelled／superseded は成功ではない。C10 は最終 planned stage。C11 以降は作らず、保守と実用改善を行う。
