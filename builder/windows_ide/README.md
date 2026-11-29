# SwiftStudio Windows UI Prototype and Executable

This is an early desktop UI prototype using Python/Tkinter.

## Standalone executable

A first packaged build is available from GitHub Actions: [Windows Executable Build Run #1](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46255774476). Open the run and download the `SwiftStudio-Windows-Executable` artifact. Extract the ZIP and run `SwiftStudio.exe`. The executable was built and startup-smoke-tested on a Windows runner; full interactive use has not yet been verified.

Future pushes touching Builder source/build files trigger the Windows executable workflow, and manual runs are also supported. See [Windows executable build notes](../../docs/WINDOWS_EXE_BUILD.md).

## Run from source on Windows

1. Install Python 3 (ensure Tkinter is included).
2. Install the optional credential-store dependency: python -m pip install -r requirements-windows.txt.
3. Download/clone the SwiftStudio-Builder repository.
4. Open a terminal in the repository folder.
5. Run:

```powershell
python builder/windows_ide/main.py
```

## Current features

- New project creates a SwiftUI starter with source files, a minimal Xcode project and shared scheme.
- Open project folder and browse a nested file/directory tree.
- Open multiple files in separate editor tabs; selecting an already-open file switches to its tab.
- Save selected tab or save all modified tabs.
- Modified tabs are marked; project-relative paths distinguish same-named files.
- Close tabs with save/discard/cancel prompt.
- Unsaved-change prompts before replacing a project or closing the app.
- Line numbers and synchronized vertical scrolling.
- Regex-based Swift syntax highlighting and cursor row/column display.
- Connect GitHub with a repository in owner/name format and a fine-grained token.
- Verify repository access and choose a branch.
- Store the token only through the verified Windows Credential Manager backend.
- Preview eligible source files and explicitly confirm source commit.
- Cloud-build dialog collects workflow filename, repository-relative project path, optional scheme and request ID; dispatch requires explicit confirmation.
- The dispatch response run ID/URL are shown when GitHub returns run details.

## GitHub connection security

- Restrict a fine-grained token to the repository you intend to use and give it only the permissions required for the chosen actions.
- Initial repository check needs repository metadata read access.
- Source commit requires Contents: write; workflow dispatch requires Actions: write; run/artifact reads require Actions: read.
- Token is masked and not written to project files, source files, logs or the workflow.
- Token storage is rejected on non-Windows platforms or when keyring reports an unverified backend.
- Token is stored only after GitHub confirms repository access.
- Never paste a token into chat, commit it, or share screenshots containing it.

## Limitations

- The Windows runtime has not been tested on a real Windows desktop.
- A live GitHub token/source commit/dispatch from the UI has not been verified.
- Source files must already be committed to the selected branch before cloud dispatch; dispatch does not upload local edits.
- Run-status refresh/polling, diagnostics UI and artifact list/download UI are not implemented.
- Syntax highlighting is regex-based, not a Swift parser or language server.
- No code completion, debugger, or local Apple toolchain.
- iOS device signing, provisioning, IPA export and installation are not implemented.
- CI validates the Python module syntax/helpers and generated Xcode project on macOS, not the actual Windows desktop UI.



## Swift completion prototype

- Local fallback completions for Swift keywords, common types, and a small SwiftUI API set.
- Ctrl+Space opens suggestions; typing filters; Up/Down moves; Tab/Enter accepts; Escape dismisses. A dot can trigger member-style fallback suggestions.
- **Check Swift LSP** checks for a SourceKit-LSP executable. It currently only detects availability; it does not launch/connect the server.
- The fallback is not type-aware. SourceKit-LSP compatibility with Windows Xcode project/SwiftUI files is still unverified.
- CI Builder Run #462 and Windows Executable Run #7 succeeded. GUI interaction on a real Windows desktop remains unverified.
