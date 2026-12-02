# SwiftStudio Windows IDE — アーキテクチャ

## 目的
SwiftStudio はローカル Mac なしで Swift/iOS プロジェクトを編集する Windows-first IDE プロトタイプ。GitHub Actions macOS runner が Xcode／iOS SDK 環境を提供する。Windows アプリは GitHub にソースを送信し、再利用 Builder workflow を呼び出す。

## 実装済み機能
- Python/Tkinter アプリと PyInstaller 単体 EXE。
- SwiftUI starter project の作成、プロジェクトを開く、file tree、複数 editor tab、保存、未保存変更の確認。
- 行番号、同期スクロール、Swift token 強調、cursor 位置。
- GitHub repository／branch 接続、token の Windows Credential Manager 保存。
- ソース送信 preview、明示確認付き commit、サイズ制限付きテキスト／binary asset。
- Simulator または unsigned Device IPA の cloud build dispatch。
- run／job／step 状態、選択 job log、diagnostic 抽出。
- artifact 一覧／download、ZIP metadata／checksum 検査。
- Auto Track、読み取り専用 Sync Preview、静的 fallback completion。
- SwiftUI Mirror Preview（静的解析、Tk renderer、600 ms debounce、theme 切替）。

## ワークフロー
プロジェクト作成／open → 編集／保存 → GitHub 接続 → 送信対象をレビュー → 明示 commit → cloud workflow dispatch を確認 → run／job／log を確認 → artifact を選択してサイズ制限付きで保存 → ZIP を展開せず検査。Sync Preview は差分候補を表示するだけで、削除／commit は行わない。

## 制約
GitHub 接続、commit、dispatch、run／job／artifact 取得、artifact download／inspection は worker thread で実行され、結果は Tk main thread に戻す。詳細進捗／キャンセル UI は未実装。実 Windows GUI と実 token を使うライブ操作は未検証。EXE の8秒スモークテストは対話動作を保証しない。

送信対象は許可リスト方式。既定上限は1ファイル1 MB、合計10 MB、1,000ファイル。既知の credential file、generated directory、symlink、不正／巨大ファイルを除外する。疑わしい名前は警告するが、秘密情報が含まれない保証にはならない。送信前に確認すること。

unsigned IPA と Simulator ZIP は物理デバイスに直接インストールできない。workflow と依存関係がコードを実行する可能性があるため秘密情報を含めない。再利用 workflow は現状 main を参照する。

## Sync Preview と補完
Sync Preview は remote tree と local file を比較し、追加／更新／削除候補を表示する読み取り専用機能。削除操作はない。completion は静的 fallback が editor に接続済み。SourceKit-LSP client は transport 基盤と live probe があるが editor popup には未接続。

## SwiftUI Mirror Preview
アクティブな Swift source tab の静的サブセットを解析し Tkinter で近似表示する。編集後600 ms debounce、タブ切替時に更新。Swift、closure、dynamic expression、build command は実行しない。未対応構文は診断／placeholder とし、正確な描画には Xcode／Simulator を使う。
