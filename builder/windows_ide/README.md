# SwiftStudio Windows UI Prototype and Executable

This is an early desktop UI prototype using Python/Tkinter.

## Standalone executable

Latest verified packaging/startup smoke test: [Windows Executable Build Run #31](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226306). Download the `SwiftStudio-Windows-Executable` artifact, extract it, and run `SwiftStudio.exe`. The smoke test checks that the process remains alive for eight seconds; it does not validate interactive behavior.

Future pushes affecting Builder source/build files trigger the Windows executable workflow; manual dispatch is also supported. See [Windows executable build notes](../../docs/WINDOWS_EXE_BUILD.md).

## Run from source on Windows

1. Install Python 3.12 (Tkinter included).
2. Install the optional credential-store dependency: `python -m pip install -r requirements-windows.txt`.
3. Download/clone the SwiftStudio-Builder repository.
4. Open a terminal in the repository folder.
5. Run:

```powershell
python builder/windows_ide/main.py
```

## Current features (source-reviewed; interactive desktop verification pending)

- New project creates SwiftUI starter files, a minimal Xcode project and shared scheme.
- Open project folder and browse visible nested file/directory tree.
- Multiple editor tabs, save selected/save all, dirty markers, close prompts and project-relative tab names.
- Line numbers, synchronized vertical scrolling, regex Swift syntax highlighting, cursor row/column.
- GitHub repository connection, branch selection, verified Windows Credential Manager token storage.
- Source submission preview with text/binary labels, warnings, bounded file selection and explicit commit confirmation.
- Cloud-build target selection: unsigned Device IPA or iOS Simulator; workflow/project path/scheme/request ID; explicit dispatch confirmation.
- Manual run status, job/step details, selected job logs and diagnostic extraction.
- Auto Track background polling for a dispatched workflow.
- Artifact listing, save destination, streaming size cap, overwrite confirmation, ZIP manifest/checksum inspection without extraction.
- Read-only Sync Preview for additions, updates and conservative deletion candidates (no remote delete or commit action).
- Static completion popup: Ctrl+Space or typing, prefix filter, Up/Down selection, Tab/Enter insertion, Escape; fallback is not type-aware.
- SourceKit-LSP executable detection and client transport groundwork; see project status for current editor integration state.
- SwiftUI Mirror Preview: static SwiftUI subset parsed and rendered locally; toolbar action requires an active `.swift` tab. Preview refreshes 600 ms after edits and on tab changes, with light/dark toggle.

## GitHub connection security

- Restrict a fine-grained token to the repository you intend to use and only the permissions required.
- Repository verification needs metadata read.
- Source commit requires Contents: write; workflow dispatch requires Actions: write; run/artifact reads require Actions: read.
- Token is not written to project files, source files, logs, or workflow payloads.
- Token storage is rejected on non-Windows platforms or if keyring reports an unverified backend.
- Token is stored only after repository access verification.
- Download redirects require HTTPS and strip Authorization.
- Never paste a token into chat, commit it, or share screenshots containing it.

## Limitations

- Real Windows desktop interaction is not yet validated. EXE CI is an eight-second process-liveness smoke test.
- Live GitHub token/source commit/dispatch and separate caller-repository build have not been verified.
- GitHub network operations and artifact download/inspection are worker-based; detailed progress and cancellation UI remain pending.
- `.github/workflows` files are included in submission preview but hidden in the project tree; review-visibility improvement is pending.
- Source must be committed to the selected branch before dispatch; dispatch does not upload local edits.
- Syntax highlighting is regex-based, not a Swift parser.
- No debugger, local Apple toolchain, code signing, provisioning or physical-device install support.
- Simulator ZIP and device IPA are unsigned; unsigned IPA is not directly installable on a normal iPhone/iPad.
- Windows LSP completion is blocked by the current installed toolchain configuration failing standard-library loading. Keep static fallback completion.

## Swift completion prototype

- Local fallback candidates for Swift keywords, common types and a starter SwiftUI API list.
- Ctrl+Space opens suggestions; typing filters; Up/Down navigates; Tab/Enter accepts; Escape dismisses.
- Dot/member context selects a static member candidate set.
- **Check Swift LSP** only detects whether SourceKit-LSP is found; it does not launch/connect the server.
- Windows Probe #17: tool install/discovery and probe unit tests passed, but actual typecheck/completion failed with standard-library loading. Diagnostic run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226283
- Builder CI and Windows EXE CI do not validate the interactive GUI.


## SwiftUI Mirror Preview

Use the **SwiftUI Mirror** toolbar action while a Swift source tab is active. The preview is a local, static approximation using a conservative parser and Tk renderer. It updates after edits with a 600 ms debounce and follows the active Swift tab. Unsupported constructs are reported rather than executed.

The mirror never executes Swift code, action closures, dynamic expressions, scripts, or project build commands. It does not reproduce Apple's actual SwiftUI runtime; layout, typography, safe areas, platform controls and dynamic behavior can differ. Use Xcode/Simulator builds for authoritative results. See [SwiftUI Mirror design and supported subset](../../docs/SWIFTUI_MIRROR_PREVIEW.md).
