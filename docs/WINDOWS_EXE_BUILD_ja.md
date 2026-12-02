# Windows 実行ファイルのビルド

## 目的
PyInstaller で SwiftStudio-Builder の Windows GUI を単体実行ファイルにする。実行時に Python の別途インストールは不要。アプリはプロトタイプであり、process-liveness smoke は GUI 全機能の証明ではない。

## 設定
- Workflow：.github/workflows/windows-exe.yml
- Trigger：Builder file／build requirement／workflow に関係する main push、または手動 dispatch
- Runner：windows-latest
- Python：3.12
- Packaging：PyInstaller --onefile --windowed
- Artifact：SwiftStudio-Windows-Executable（SwiftStudio.exe）

## ローカルビルド
Python がある Windows で、まず次を実行：
python -m pip install -r requirements-build-windows.txt

リポジトリ root で PyInstaller を実行：
pyinstaller --noconfirm --clean --windowed --onefile --name SwiftStudio --paths . --hidden-import keyring.backends.Windows --collect-submodules keyring builder/windows_ide/launcher.py

出力先は dist/SwiftStudio.exe。

## 検証範囲
workflow は EXE を起動し、GUI process が8秒間生存することを確認して終了する。基本的な起動 smoke であり、対話 GUI test ではない。GitHub token 保存、live API、project editing、cloud build action は別途機能検証が必要。
