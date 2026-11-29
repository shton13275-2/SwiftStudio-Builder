# Windows executable build

## Purpose

This workflow produces a standalone Windows GUI executable for SwiftStudio-Builder using PyInstaller. The user does not need to install Python to run the packaged app. The app remains a prototype; the workflow's process-liveness smoke test does not prove every GUI feature works.

## Build

- GitHub Actions workflow: `.github/workflows/windows-exe.yml`
- Trigger: push to `main` affecting Builder files/build requirements/workflow, or manual workflow dispatch.
- Runner: `windows-latest`
- Python: 3.12
- Packaging: PyInstaller `--onefile --windowed`
- Artifact: `SwiftStudio-Windows-Executable` containing `SwiftStudio.exe`

## Local build (optional)

On Windows with Python installed:

1. Install packaging requirements: `python -m pip install -r requirements-build-windows.txt`
2. Run the PyInstaller command from the repository root:
   `pyinstaller --noconfirm --clean --windowed --onefile --name SwiftStudio --paths . --hidden-import keyring.backends.Windows --collect-submodules keyring builder/windows_ide/launcher.py`
3. The output is `dist/SwiftStudio.exe`.

## Verification scope

The workflow launches the executable and confirms the GUI process remains alive for eight seconds, then terminates it. This is a basic startup smoke test, not interactive GUI validation. GitHub token storage, live GitHub API operations, project editing and cloud build actions still require functional tests.
