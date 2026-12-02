# SwiftStudio IDE — GitHub 統合 API

## 目的
Windows IDE は呼び出し元 repository に接続し、確認済みソースを commit、呼び出し元 workflow を dispatch、run／job 状態と log を取得し、artifact を download する。

## 呼び出し元 workflow
templates/swiftstudio-cloud-build.yml を呼び出し元 repository の .github/workflows/swiftstudio-cloud-build.yml にコピーして commit する。ソースは dispatch 前に選択 branch へ commit しておく。Build ボタンはローカル変更を暗黙に upload しない。target は simulator または device_ipa。複数 shared scheme がある場合 scheme 指定が必要。現在 workflow／Builder checkout は main を参照し、version pinning は未解決。

## 要求入力
- request_id：artifact／report の関連付け ID。
- project_path：repository 相対 project folder。ドットは repository root。
- target：simulator または device_ipa。
- scheme：任意 shared scheme。複数ある場合は必須。

validator は absolute path、traversal、Windows separator、未対応 target、未知 field、不正 request ID を拒否する。

## API 操作
- repository access：GET /repos/{owner}/{repo}
- branch list：GET /repos/{owner}/{repo}/branches
- source commit：Git blobs/tree/commit/ref API
- dispatch：POST /repos/{owner}/{repo}/actions/workflows/{workflow}/dispatches
- run status：GET /repos/{owner}/{repo}/actions/runs/{run_id}
- jobs：GET /repos/{owner}/{repo}/actions/runs/{run_id}/jobs
- job logs：GET /repos/{owner}/{repo}/actions/jobs/{job_id}/logs
- artifact list：GET /repos/{owner}/{repo}/actions/runs/{run_id}/artifacts
- artifact download：GET /repos/{owner}/{repo}/actions/artifacts/{artifact_id}/zip

API path は安全な相対 path に限定し、Bearer token が任意 URL へ送信されないようにする。dispatch 応答に run ID／URL が含まれる場合は表示し、なければ Check Build で手入力する。

## ソース送信の保護
既定で1ファイル1 MB、合計10 MB、1,000ファイル。UTF-8 text と許可 binary asset に対応。既知 credential file、generated directory、symlink、大部分の hidden path を除外。対象 workflow はレビュー対象として含める。疑わしい file name は警告。UI は対象 file／size／count／repository／branch／commit message を表示し、commit 前に明示確認する。同名 remote path は上書きされる可能性がある。filter は秘密情報不在を保証しない。

## 実行追跡と artifact
手動 Check Build、job／step summary、選択 job log、diagnostic 抽出、artifact 選択、保存先指定、最大500 MBの streaming download、一時ファイル／atomic replacement、上書き確認、ZIP 展開なしの metadata／checksum 検査、Auto Track polling に対応。

## 権限
- repository／branch 読み取り：Metadata read
- source commit：Contents write
- workflow dispatch：Actions write
- run／job／artifact 読み取り：Actions read

token は対象 repository に限定し必要最小権限を与える。Credential store は検証済み Windows Credential Manager のみ使用。token はログに出さず、redirect は HTTPS 限定で Authorization を除去。再利用 workflow に Windows token は渡さない。

## テストと制約
API unit test は mock response を使い、実 commit／dispatch を行わない。EXE CI は8秒 process smoke のみ。実 Windows GUI／token／source／dispatch と別 caller repository の live build は未検証。unsigned IPA は物理デバイスに直接 install 不可。Sync Preview は読み取り専用で remote delete／commit は未実装。
