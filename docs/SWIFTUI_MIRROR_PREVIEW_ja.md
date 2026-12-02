# SwiftUI Mirror — ライブプレビュー設計

## 目標
編集中に Windows 上で SwiftUI layout の近似を自動更新する。Apple SwiftUI runtime や Xcode／Simulator の代替ではない。

## モード
1. Mirror：対応する静的 SwiftUI 構文を data-only view tree に解析し、ローカル描画。編集後 debounce 更新。
2. Apple runtime validation：macOS／Xcode workflow 経由の任意 Simulator preview。実際の Apple rendering を確認するが、即時ではない。

## 静的対応範囲
Text literal、VStack／HStack／ZStack、Lazy stack、ScrollView、Form、Group、Button label、Spacer、Image placeholder、基本 Color、padding、frame、alignment、foreground／background／font／fontWeight／multilineTextAlignment／lineLimit など。ZStack の寸法や SwiftUI の spacing／font metrics／safe area／navigation／state／animation／platform controls は近似。

parser は brace／parenthesis、string、comment を扱い、曖昧または未対応構文を診断／placeholder にする。Swift code、closure、expression、script、build command は実行しない。Tk main thread 上で描画を更新する。

## 描画方式とマイルストーン
parser/model は UI から分離し、data-only node を Tk renderer が widget 化する。純粋 helper test は Tkinter に依存させない。
- M0 design/spec 完了
- M1 parser/model と regression test 完了
- M2 standalone Tk renderer と helper test 完了（対話 widget は Windows 検証が必要）
- M3 toolbar integration、600 ms debounce、status／theme 完了
- M4 supported subset／modifier／source-to-preview selection 改善は継続
- M5 任意の remote Simulator validation は未実装

## 追加済みの描画機能
- flexible frame maxWidth／maxHeight infinity の近似。
- directional padding と fontWeight の近似。
- Rectangle、RoundedRectangle、Circle、Capsule、Ellipse、Divider。
- static fill／stroke／strokeBorder、背景色、opacity blending。
- static overlay closure と一般的な alignment。Tk layer として描画し、SwiftUI compositing ではない。
- clipShape は式を取得するが非矩形 pixel clipping は未対応。診断を表示。
- Image asset 名は placeholder、systemName は一般的な Unicode glyph で近似。SF Symbols artwork ではない。
- Stage 4 は project directory と common resource directory、xcassets image set から PNG／GIF／PPM／PGM を読み込む。JPEG／WebP は未対応。path-like asset name は拒否し、project root 外への解決を防ぐ。大画像は整数 subsampling で縮小し、小画像を拡大しない。

## CI fixture 修正記録
Windows GUI smoke fixture で PhotoImage.save() が未対応だったため、埋め込み PNG bytes を直接書き込む方式へ変更。その後 byte literal の二重 escape による失敗を確認し、commit ef29870 で通常の Python byte escape に修正。CI 再実行で確認するまで Stage 4 を検証済みとしない。
