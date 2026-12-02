# リポジトリ監査 — 2026-11-29

## 範囲と方法
SwiftStudio-Builder の main tree を監査。追跡対象72ファイル（Python 45、Markdown 10、YAML 5、JSON 5、その他7）。architecture／status／handoff／roadmap、Windows IDE UI／helper、GitHub API client、cloud build runner、IPA／Simulator packaging、workflow／template、全 test を確認。ソースと Actions history を照合した。これは source／CI audit であり、対話的 Windows desktop validation は含まない。

## 確認事項
- **AUD-01 API endpoint 制限：** 以前は任意 HTTPS URL に Bearer token を付与できた。現在は安全な相対 API path のみ許可し、absolute URL、protocol-relative URL、backslash、control character を拒否。
- **AUD-02 artifact checksum 曖昧一致：** basename が一意の場合だけ検証し、重複時は warning と未検証扱い。
- **AUD-03 SourceKit runtime path：** runtimeLibraryPaths を診断 inventory に追加。
- **AUD-04 Tkinter blocking：** GitHub connect／source commit／dispatch／run／job／artifact／download は worker 化。詳細 progress／cancel／timeout／stale callback protection は残る。
- **AUD-05 workflow file visibility：** .github/workflows と直下 YAML のみ tree に表示し、WORKFLOW CONFIG 警告を付ける。
- **AUD-06 SourceKit-LSP integration：** 過去 Probe では標準 library 読み込み失敗。C9 で Windows dependency／SDK／installer を修正し live Probe 成功。LSP は editor popup に未接続。
- **AUD-07 EXE CI：** 8秒間の process liveness のみ。editor／GitHub 操作の対話検証ではない。
- **AUD-08 reproducibility：** caller template と Builder checkout は main を参照。version tag／commit pinning が未解決。
- **AUD-09 docs drift：** docs index を追加し、binary submission／Sync Preview の状態を更新。
- **AUD-10 LSP dialog newline：** 表示改行を修正。
- **AUD-11 ZIP path：** Windows drive prefix、colon component（ADS風）、不正 component を拒否。
- **AUD-12 LSP thread safety：** 以前は request ID と stdin write が直列化されていなかった。C10 で transport を強化したが editor integration は未完了。

## 良好な制御
source selection に file/type/size limit、symlink exclusion、credential filename filter、review warning がある。GitHub log／artifact redirect は HTTPS 限定で Authorization を除去。download は streaming／size cap／temporary file／atomic operation。overwrite は明示確認。Cloud Build は Simulator と unsigned device IPA を別 target として扱い、IPA は物理 device install 不可と明記。Sync Preview は読み取り専用。

## 推奨優先順位
1. 最新 audit CI を確認。
2. SourceKit-LSP を実デスクトップで検証し、editor integration 前に async lifecycle test を整える。
3. worker task の progress／cancel／timeout を改善。
4. workflow review 表示を維持。
5. reusable workflow／tool の version pinning を決定。
6. Windows GUI を実機検証するか smoke-only 制約を明示。
7. regression test を保ちながら UI module を段階的に分割。
