# SwiftStudio Windows UI Prototype

This is an early desktop UI prototype using Python/Tkinter.

## Run on Windows

1. Install Python 3 (ensure Tkinter is included).
2. Download/clone the SwiftStudio-Builder repository.
3. Open a terminal in the repository folder.
4. Run:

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
- Cloud Build button indicates cloud integration is not yet connected to the UI.

## Limitations

- Syntax highlighting is regex-based, not a Swift parser or language server.
- No code completion, diagnostics, or debugger yet.
- GitHub sign-in/token storage and source submission are not implemented.
- Build status polling and artifact download are not connected to the UI.
- iOS device signing or IPA export are not implemented.
- The Tkinter application has not yet been tested on Windows; CI checks Python syntax and editor structure, while generated Xcode templates are validated separately in macOS CI.

The prototype edits local files only and does not upload project contents to GitHub.
