# SwiftStudio Windows UI Prototype

This is an early desktop UI prototype using Python/Tkinter.

## Run on Windows

1. Install Python 3 (ensure Tkinter is included).
2. Install the optional Windows credential-store dependency: `python -m pip install -r requirements-windows.txt`.
3. Download/clone the SwiftStudio-Builder repository.
4. Open a terminal in the repository folder.
5. Run:

```powershell
python builder/windows_ide/main.py
```

## Current features

- New project creates a SwiftUI starter with a minimal Xcode project and shared scheme.
- Open project folder and browse a nested file/directory tree.
- Open multiple files in separate editor tabs; selecting an already-open file switches to its tab.
- Save the selected editor tab or save all modified tabs.
- Modified tabs are marked with an asterisk; paths relative to the project are shown to distinguish same-named files.
- Close the active tab with a save/discard/cancel prompt.
- Opening another project and closing the app prompts before discarding unsaved changes.
- Editor line numbers and synchronized vertical scrolling.
- Basic Swift syntax highlighting for keywords, common types, numbers, strings, and comments.
- Cursor row/column display.
- Connect GitHub by entering a fine-grained personal access token and a repository in owner/name format.
- Verify repository access through GitHub's API and store the token in Windows Credential Manager when the connection succeeds.

## GitHub connection security

- Create a fine-grained personal access token limited to the one repository you intend to connect.
- For the initial connection check, repository metadata read access is sufficient.
- The token field is masked. The app does not write the token to project files, source files, logs, or GitHub.
- Token storage is accepted only when Python keyring reports the Windows Credential Manager backend. Other backends and non-Windows platforms are rejected.
- The token is stored only after GitHub confirms access to the selected repository.
- Do not paste a token into chat, commit it to a repository, or share screenshots containing it.

## Limitations

- GitHub connection is currently a repository-access check and secure token-storage step only. Source submission and workflow dispatch are not connected to the UI yet.
- Syntax highlighting is regex-based, not a Swift parser or language server.
- No code completion, diagnostics, or debugger yet.
- Build status polling and artifact download are not connected to the UI.
- iOS device signing or IPA export are not implemented.
- The Tkinter application has not yet been tested on Windows; CI checks Python syntax and helper logic, while generated Xcode templates are validated separately in macOS CI.

The prototype edits local files only and does not upload project contents to GitHub.
