# SwiftStudio Windows IDE — Architecture

## Purpose

SwiftStudio is a Windows-first IDE prototype for editing Swift/iOS projects without a local Mac. GitHub Actions macOS runners provide Apple's Xcode and iOS SDK build environment. The Windows app submits source to GitHub and dispatches a caller workflow that invokes the reusable Builder.

Build outputs supported by the cloud workflow:
- Unsigned iOS Simulator app package (ZIP).
- Unsigned generic iOS-device IPA (not directly installable on a normal iPhone/iPad without signing/provisioning).

## Current prototype implementation

- Python/Tkinter desktop application and PyInstaller standalone EXE.
- Create starter SwiftUI project (Swift source, .xcodeproj, shared scheme, README).
- Open project folder, browse visible files, multiple editor tabs, save/save-all, unsaved-change prompts.
- Line numbers, synchronized scrolling, simple Swift token highlighting, cursor position.
- GitHub repository access verification and branch chooser.
- Token storage through verified Windows Credential Manager backend.
- Source submission preview and confirmed commit, bounded UTF-8 and allowlisted binary assets.
- Confirmed cloud build dispatch with workflow, project path, target and optional scheme.
- Manual run status, job/step details, selected job-log retrieval and diagnostic extraction.
- Artifact listing, confirmed destination download, ZIP metadata/checksum inspection without extraction.
- Auto Track background polling for a dispatched run.
- Read-only source Sync Preview for additions, updates and conservative deletion candidates.
- Static fallback completion popup (Ctrl+Space/typing, filtering, keyboard navigation).

The Windows EXE workflow's smoke test only verifies that the process remains alive for eight seconds. Actual desktop interaction and live GitHub-token operations are not verified.

## Implemented workflow

1. Create/open a Swift project folder.
2. Edit and save source.
3. Connect a GitHub repository and branch.
4. Review selected files and explicitly confirm source commit.
5. Confirm cloud workflow dispatch. Source must already be committed to the selected branch and the caller workflow must exist.
6. Check status, view jobs/steps, retrieve selected job logs, or enable Auto Track.
7. Select an artifact, choose a destination, and download it with size limits and overwrite confirmation.
8. Inspect artifact ZIP metadata/checksum without extraction.
9. Use read-only Sync Preview to compare additions, updates and deletion candidates. No remote deletions or commits occur from this preview.

## Known UI and integration limitations

- Connect GitHub verification/branch listing, source commit, cloud-build dispatch, Check Build run/job/artifact listing, and artifact download/ZIP inspection now run in worker threads, with UI results returned via `root.after`. Detailed progress and cancellation controls remain pending.
- `.github/workflows` is now exposed as a restricted tree view containing direct `.yml`/`.yaml` files only. Submission review labels these as `WORKFLOW CONFIG` and adds a warning that they control GitHub Actions execution. Other hidden directories remain excluded.
- Real Windows GUI behavior and live token/source/dispatch interactions remain unverified.
- A separate caller repository dispatch has not been performed with a real token.
- Auto Track runs its polling request in a worker; Sync Preview runs remote tree work in a worker.

## Technology choices

- Python for the initial IDE/integration layer.
- Tkinter for the prototype.
- GitHub API client: `builder/integration/github_actions_client.py`.
- Windows Credential Manager through keyring; module refuses unverified/non-Windows backends.
- macOS Xcode builds run on GitHub Actions; no Apple toolchain is recreated locally.

## Source submission safeguards

`builder/windows_ide/source_submission.py` selects allowlisted text and binary assets. Hidden paths are excluded except eligible `.github/workflows/*.yml|yaml` and root `.gitignore`; known credential filenames, generated directories, symlinks, invalid text, and oversized files are excluded. Default limits: 1 MB per file, 10 MB total, 1,000 files. Suspicious filename matches are included with a review warning. Filtering does not guarantee secrets are absent; review and explicit confirmation are required before remote commits. Existing remote files at selected paths may be overwritten.

## Cloud build prerequisites and limitations

- Caller repository must contain the workflow template copied to `.github/workflows/swiftstudio-cloud-build.yml` (or the workflow filename entered in the UI).
- Caller source must already be committed to the selected branch before dispatch.
- Fine-grained token permissions: source commit requires Contents: write; dispatch requires Actions: write; run/job/artifact reads require Actions: read.
- The workflow does not receive the user's token. Checkout credentials are not persisted.
- Xcode build scripts and dependencies may execute code; do not add secrets to build workflows.
- Reusable workflow and tool checkout currently use `main`, so builds are not version-pinned/reproducible.
- Simulator ZIP and device IPA are unsigned; neither output is directly installable on physical devices.

## Current build targets and verification

- CI Run #400 verified the bundled sample's generic iOS-device build, unsigned IPA packaging, metadata, and artifact upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- Cloud target selection (unsigned Device IPA / iOS Simulator) is CI-verified in Run #407.
- Artifact ZIP inspection and metadata display tests passed Run #413: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- Windows executable packaging/startup smoke tests have passed, including Run #31: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226306
- These CI runs do not validate interactive Windows GUI behavior.

## Read-only source Sync Preview

- `GitHubActionsClient.list_repository_tree(repository, branch)` fetches branch reference, commit tree SHA and recursive tree. If the tree is truncated, it aborts.
- `builder/windows_ide/sync_preview.py` compares local selected file content with remote blob SHAs to detect additions/updates and generates restricted deletion candidates. Local existing paths, including filtered-out files, are protected.
- GUI has a Preview Sync button and separate lists for additions, updates, deletion candidates. Work runs in a background thread.
- No remote commit/delete operation exists in Sync Preview. Deletion execution must remain a separate operation with full review and explicit confirmation.

## Code completion

- `swift_completion.py`: static fallback candidates for Swift keywords, common types and selected SwiftUI APIs; prefix matching and a simple member list. It is not type-aware.
- Editor popup: Ctrl+Space, typing filter, keyboard navigation, insertion, Escape. Toolbar LSP button only detects the executable.
- `sourcekit_lsp_client.py` is transport groundwork, not connected to the editor.
- Windows Probe #22: Visual Studio prerequisite installation, Swift 6.4.3 installation/discovery, and probe tests passed. Real compiler typecheck still failed with `unable to load standard library for target x86_64-unknown-windows-msvc`; SourceKit-LSP completion failed with 0 items. Diagnostic artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46333352391/artifacts/15338698787.
- The probe is being expanded to inspect versioned Windows platform SDK paths as well as compiler/runtime module locations. This is diagnostic-only; no module placement is assumed.
- Keep local fallback active. Do not integrate LSP completion until a nonempty completion response succeeds.

## Documentation links

- [Project Status](PROJECT_STATUS.md)
- [AI Handoff](AI_HANDOFF.md)
- [GitHub Integration API](IDE_INTEGRATION_API.md)
- [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md)
- [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md)


### SourceKit-LSP diagnostics remediation (2026-11-30; pending CI)
- Probe now separates valid compiler typecheck from incomplete completion-only source; the latter is no longer used as typecheck input.
- Minimal Swift Package workspace is generated; `swift build`, clean typecheck, LSP initialize, and completion results are reported separately.
- Toolchain-matched SDK selection is preferred, with numeric-version fallback; selected SDK is exposed in report and passed via `-sdk`, `SDKROOT`, and workspace SwiftPM configuration.
- LSP debug stderr and server log notifications are retained. The LSP client diagnostic capture has been improved but is not connected to the editor.
- CI and real Windows completion outcome are pending. Static fallback remains the active completion path.


### Remediation verification update (2026-11-30)
- Builder CI #744 passed all jobs, including 198 Python tests and the configured Apple build/package checks.
- Windows EXE Build #173 is pending; SourceKit-LSP Windows Probe #41 has not yet reached the completion test. The actual Windows completion outcome remains unknown.


### SourceKit-LSP Probe #41 diagnosis
- Confirmed launch issue: Swift 6.4.3 SourceKit-LSP rejects `--log-level` CLI flag. The client and probe now omit it; probe logging is configured through isolated user config.
- Clean Swift typecheck with detected SDK passed. Package build manifest evaluation failed; generated package now declares an executable product and will be retested.
- Probe rerun is pending. LSP is still not wired into the editor; static completion remains the active fallback.
