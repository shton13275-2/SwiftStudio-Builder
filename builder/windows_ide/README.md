# SwiftStudio Windows UI Prototype

This is an early desktop UI prototype using Python's Tkinter.

## Run on Windows

1. Install Python 3 (ensure Tkinter is included).
2. Download/clone the SwiftStudio-Builder repository.
3. Open a terminal in the repository folder.
4. Run:

```powershell
python builder/windows_ide/main.py
```

## Current features

- New project creates a small SwiftUI starter project in a selected folder.
- Open project folder and display a basic file tree.
- Open text files in a simple editor and save them.
- Build button clearly indicates cloud integration is not yet connected to the UI.

## Not implemented yet

- Swift syntax highlighting and advanced editor features.
- GitHub sign-in/token storage.
- Push source files / dispatch workflow from UI.
- Build status polling and artifact download.
- iOS device signing or IPA export.

This is a prototype; project files are created locally and no GitHub upload is performed.
\n\nThe generated project template is validated in macOS CI with xcodebuild for the iOS Simulator. This does not yet verify the Tkinter application on Windows.\n