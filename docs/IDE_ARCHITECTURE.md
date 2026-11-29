# SwiftStudio Windows IDE — Architecture Draft

## Purpose

SwiftStudio is a Windows-first IDE prototype for editing Swift/iOS projects without a local Mac. GitHub Actions macOS runners provide Apple's Xcode and iOS Simulator toolchain. The Windows app submits source to GitHub and dispatches a caller workflow that invokes the reusable Builder.

The current build product is an unsigned iOS Simulator app package, not a physical-device IPA.

## Current prototype implementation

- Python/Tkinter application.
- Create starter SwiftUI project (Swift source, .xcodeproj, shared scheme, README).
- Open project folder, browse nested files, multiple editor tabs, save/save-all, unsaved-change prompts.
- Line numbers, synchronized scrolling, simple Swift token highlighting, cursor position.
- GitHub repository access verification and branch chooser.
- Token stored only through verified Windows Credential Manager backend.
- Source file selection/preview, path list, file count/size, commit message and explicit upload confirmation.
- Confirmed cloud-build dispatch UI (workflow filename, relative project path, optional scheme, request ID).
- Requests run details from GitHub and shows run ID/URL when returned.

The Windows runtime has not been tested on an actual Windows desktop. The UI source-submit and dispatch paths have not been tested with a live token or caller repository.

## User workflow supported in code

1. Create or open a Swift project folder.
2. Edit/save project source.
3. Connect to a GitHub repository and select a branch.
4. Review eligible files and explicitly confirm the source commit.
5. Confirm cloud workflow dispatch. The source must already be committed to the selected branch and the workflow file must already exist there.
6. The dialog displays run ID and URL if GitHub's response provides them.

## Planned workflow, not yet implemented in UI

7. Refresh/poll the selected run and show queued/in-progress/completed state.
8. Show diagnostics, failure information, and link to GitHub logs.
9. List artifacts and allow the user to choose a download destination.
10. Validate downloaded archive/metadata; do not automatically extract into the project directory.

## Technology choices

- Python for initial IDE/integration layer.
- Tkinter for a small first prototype.
- GitHub API client in builder/integration/github_actions_client.py.
- Windows Credential Manager through keyring; the module refuses unverified/non-Windows backends.
- macOS Xcode builds happen in GitHub Actions; no Apple toolchain is recreated locally.

## Source submission safeguards

builder/windows_ide/source_submission.py selects UTF-8 text files with a whitelist and conservative filters. It skips hidden files/directories except Xcode project/workspace containers, likely-secret filename patterns, known generated folders, symlinks, NUL-containing/binary or invalid UTF-8 files, and oversized files. Defaults: 1 MB per file, 10 MB total, and 1,000 files. Filtering is not a guarantee secrets are absent; preview and explicit confirmation are required before a remote commit. The remote branch may contain files at these paths that are overwritten.

## Cloud build prerequisites and limitations

- Caller repository must contain the workflow template copied to .github/workflows/swiftstudio-cloud-build.yml (or the filename entered in the UI).
- Caller source must already be committed to the selected branch before dispatch.
- Fine-grained token must have the required repository permissions for the operations used. Source commit requires Contents: write; workflow dispatch requires Actions: write; status/artifact reads require Actions: read.
- The workflow does not receive the user's token. Checkout credentials are not persisted.
- Xcode build scripts and dependencies may execute code; do not add secrets to the build workflow.
- Live caller-repository dispatch and actual Windows runtime are unverified.
- Simulator ZIP is unsigned and not installable on physical iPhone/iPad.


## Current build targets and verification
- CI Run #400 successfully builds and uploads the sample unsigned device IPA, manifest, validation report, and device log: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- Cloud build dialog now has explicit choices: Device IPA (unsigned) and iOS Simulator. This implementation's CI confirmation is pending.
- The UI's actual Windows runtime and dispatch to a separate caller repository remain unverified.


## Latest verified artifact UI update
- Cloud Build target picker (Device IPA unsigned / Simulator) is CI-verified in Run #407.
- Artifact download now performs ZIP inspection without extraction and displays app filename, Bundle ID, target, signing state, byte size, SHA-256, checksum verification, and physical-device installability when manifest data exists. Run #413 passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- Next: implement safe deletion synchronization with preview and explicit confirmation, followed by bounded binary file submission. Windows runtime remains unverified.


## Safe sync preview foundation (not UI-integrated yet)
- `GitHubActionsClient.list_repository_tree(repository, branch)` fetches branch reference, commit tree SHA, and recursive tree; if GitHub marks the result truncated, it raises and does not provide a partial tree.
- `builder/windows_ide/sync_preview.py` compares selected local file contents with remote blob SHAs to detect additions/updates and creates a restricted deletion-candidate list. Existing local paths (even those filtered out from upload) can be passed to protect them.
- This foundation performs no commits or deletions. UI integration and explicit deletion confirmation are future work; remote deletion must never be automatic.


## Code completion foundation (2026-11-29)

- `swift_completion.py`: fallback candidates for language keywords, common types, and selected SwiftUI symbols; prefix matching and basic member-context list.
- Editor popup: Ctrl+Space, auto-filtered suggestions, keyboard navigation and insertion. A toolbar check searches for SourceKit-LSP.
- SourceKit-LSP is **not yet started or connected**. Local fallback suggestions are not type-aware. Windows compatibility with the generated Xcode project and SwiftUI context must be validated before the language server integration is considered complete.
- CI Run #462 verified test suite and Builder workflows; Windows executable Run #7 verified packaging/startup only. Real desktop interaction is not yet verified.


## SourceKit-LSP feasibility gate (2026-11-29)

- Swift.org's platform support page lists Windows support for Swift Package Manager and SourceKit-LSP. Toolchain installation is officially documented through WinGet. These platform facts do not imply that Windows SourceKit-LSP has complete iOS SDK/SwiftUI/Xcode project support.
- `sourcekit_lsp_probe.py` is a standalone smoke probe that discovers the executable, launches it, performs JSON-RPC initialize, checks `completionProvider`, and requests shutdown.
- A dedicated Windows Actions workflow installs the Swift Toolchain and runs the probe. Until that workflow passes, runtime support is unverified.
- After handshake verification, the next proof should send didOpen/completion to a small Swift file; then implement an asynchronous client in the IDE. The fallback completion provider remains active if the LSP is missing or fails.
