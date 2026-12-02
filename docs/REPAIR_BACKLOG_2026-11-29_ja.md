# 修正バックログ — 監査フォローアップ（2026-11-29）

## 優先度0 — セキュリティと中核フロー
- [x] workflow YAML の送信対象を制限付きで含め、他の hidden／generated／credential path を除外。
- [x] 機密に見える file name は review warning とし、既知 credential file は除外。
- [x] download redirect は HTTPS 限定、Authorization を除去。
- [x] unsigned device IPA request、build、package、path／checksum／metadata validation、upload。
- [ ] 実 Windows desktop で GUI／credential／source／dispatch／polling／log／artifact を検証。
- [x] GitHub API は安全な相対 endpoint のみ許可し、任意 URL に Bearer token を送らない。

## 優先度1 — 同期と応答性
- [ ] remote deletion は未実装。preview、候補の全レビュー、明示確認、path protection を伴う独立操作に限る。自動削除禁止。
- [x] binary asset submission：既定1 MB/file、10 MB total、許可リスト方式。
- [x] artifact download：stream、500 MB default cap、一時ファイル、atomic move。
- [x] 既存 artifact の上書きは明示確認。既定では拒否。
- [ ] network operation は worker 化済み。詳細 progress、cancel、stale callback protection は残る。

## 優先度2 — 再現性と保守
- [ ] reusable workflow／tool revision を固定するか release policy を定義。
- [ ] runner／job timeout policy を整備。
- [ ] 巨大な main.py を段階的に module 化。
- [ ] inspect／simulator／device request flow の重複を整理。
- [ ] Builder version metadata を一元化。
- [ ] UI orchestration／network-worker state の test coverage を増やす。
- [x] workflow file を project tree に制限表示し、WORKFLOW CONFIG 警告を表示。
- [x] ZIP manifest basename は一意一致のみ検証し、重複は未検証扱い。
- [x] docs index を追加。
- [x] ZIP 内 drive-prefix／colon path component／不正 component を拒否。

## 推奨順
CI／EXE の最新結果確認 → SourceKit-LSP 診断（静的 fallback 維持）→ worker UI の進捗改善 → workflow review → version pinning → 実 Windows GUI 検証 → UI／request runner の段階的整理。

## 対象外
署名、Apple Developer certificate、provisioning profile、署名済み export、物理デバイス install、Apple Xcode／Swift toolchain の置き換え。unsigned IPA を直接 install 可能と主張しない。

各修正には commit、test、CI URL／結論、runtime 検証状況を記録する。queued／cancelled／superseded は成功ではない。
