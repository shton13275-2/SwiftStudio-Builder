# SwiftStudio Builder — AI Handoff & Project Rules

**Start here:** Read [PROJECT_STATUS.md](PROJECT_STATUS.md) for the current project goal, progress, scope exclusions, acceptance criteria, and roadmap. Also read README.md, docs/ARCHITECTURE.md, docs/ROADMAP.md, and relevant modules/tests before changing the repository.

## Project identity

- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Default branch: main
- Purpose: cloud build backend for a future SwiftStudio Windows IDE.
- The Windows user has no Mac; GitHub-hosted macOS runners are the Apple toolchain environment.
- The user is a beginner. Make small, tested changes, explain in simple language, and prefer direct repository edits over requiring manual local commands.
- Keep changes on main only as repository workflow currently does; avoid force-push and never claim unverified results.

## Goal and scope

Windows IDE creates/edits a Swift project, commits source to GitHub, dispatches a caller workflow, and eventually displays status/logs/artifacts from a macOS build.

Current Builder targets include an **unsigned iOS Simulator package** and the unsigned device IPA pipeline (unit tests added; cloud device build verification pending). The unsigned device IPA target is implemented: generic iOS device build with signing disabled, then validated `Payload/<App>.app` IPA packaging, manifest, and checksum. Unit tests are added; actual cloud Xcode device-build verification remains pending. Signing, certificates, provisioning profiles, and signed IPA export are explicitly out of scope. Unsigned IPA packaging does not itself make the app installable on a device.

## Verified historical milestones

- Run #22: controlled Swift compile and smoke-run.
- Run #37: unsigned Simulator sample build.
- Run #46: package validation, ZIP, manifest/checksum, artifact upload.
- Run #94: request/result contract and inspect handoff.
- Run #135: caller-project Simulator build.
- Run #146: reusable workflow exercised with repository-root path.
- Run #217: generated Windows IDE project template built in Xcode CI.
- Run #280: CI success for project-tree symlink/root checks.
- Run #282: latest confirmed full CI success observed during this repair sequence, including cloud-project-path validation UI at commit 6a91fce. Subsequent broad audit changes are not yet verified.

Do not treat these historical green runs as proof of the latest branch. Latest verified results: Builder CI Run #448 succeeded after executable-packaging changes. Windows Executable Build Run #1 succeeded, including packaging, an 8-second startup smoke test, and artifact upload.

## Current implementation

### Cloud Builder
- Versioned build request/result schemas and validators.
- Swift/Xcode project inspection.
- Controlled Swift compile/smoke run.
- Sample unsigned iOS Simulator build and packaging.
- Reusable workflow for caller-project Simulator builds.
- Caller workflow template at templates/swiftstudio-cloud-build.yml.
- Build output, reports, package, manifest, SHA-256, and Xcode log are uploaded as artifacts.

### Windows IDE prototype and standalone package
- Create/open Swift project, browse files, multiple editor tabs, save/save-all, unsaved-change prompts, line numbers, synchronized scrolling, simple highlighting, cursor status.
- GitHub repository verification and branch selection.
- Token storage through the verified Windows Credential Manager keyring backend.
- Source selection preview and explicit commit confirmation.
- Cloud-build dialog for workflow filename, project path, optional scheme, request ID, and explicit dispatch confirmation.
- Client requests workflow-run details and UI displays run ID/URL when response contains them.
- Automatic run polling (20-second interval, requests off the UI thread, stop control) is implemented.
- Manual Check Build displays run metadata, job status/conclusion, failed/cancelled/timed-out step names, and a job-log viewer that downloads selected job logs asynchronously (size-limited and token-redacted), with extraction of compiler error/warning/note lines.
- Artifact listing and ZIP download are available from the Check Build flow; artifact ZIPs are saved without automatic extraction.
- Standalone PyInstaller `SwiftStudio.exe` was built on `windows-latest`; Run #1 succeeded. Artifact link: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46255774476\n- Startup smoke test confirms the executable stayed alive for 8 seconds. Full interactive Windows behavior, token storage, live dispatch, and artifact retrieval remain unverified.
- Windows desktop runtime and live token/dispatch have not been verified.

## Audit repairs made on 2026-11-29

1. Fixed a literal escaped newline in main.py that caused SyntaxError in the GitHub connection dialog.
2. Corrected branch-pagination test mock: the client correctly continues only when the API page is full (100 items); the earlier test used an unrealistically short page and expected another page.
3. Made generated-directory exclusions case-insensitive.
4. Hardened cloud project-path validation and aligned the JSON schema.
5. Excluded symlinks/generated folders from project tree and inspection; improved Xcode container discovery.
6. Added regression tests confirming normal named Xcode project/workspace containers (e.g. Demo.xcodeproj) are included in the project tree and source submission. An earlier claim that these names were hidden was incorrect because the folder names do not begin with a dot.
7. Hardened result validation for malformed types, boolean-as-integer values, checksum format, and HTTP(S) artifact URLs.
8. Workflow dispatch requests run details so the dialog can display the returned run ID and URL.
9. Source-commit client now prevalidates paths/content and limits (up to 1,000 files, 1 MB/file, 10 MB total) before creating blobs; source selection skips files that exceed remaining total budget instead of stopping the scan.
10. Generated bundle identifiers replace underscores with hyphens; Simulator app packaging validates Info.plist type and executable path.
11. Builder CI has same-ref concurrency configured to cancel superseded runs, reducing duplicate queued macOS builds.
9. Added/updated tests for the repairs.

## Files changed/reviewed during audit

- builder/windows_ide/main.py
- builder/windows_ide/editor_helpers.py
- builder/windows_ide/source_submission.py
- builder/integration/github_actions_client.py
- builder/integration/build_simulator_request.py
- builder/integration/validate_build_request.py
- builder/integration/result_report.py
- builder/run_builder.py
- builder/integration/build_request.schema.json
- related builder/tests files
- README.md and docs/ROADMAP.md, plus docs/IDE_INTEGRATION_API.md

## CI state and current unsigned-IPA work (2026-11-29)

- Unsigned device IPA pipeline was added in commits after Run #384. Includes request target, runner, packaging/validation, metadata/checksum, tests, and artifact upload.
- Runs #385–#389 were superseded/cancelled or failed while fixing the implementation/test issues. Run #390 is queued as of the last check; do not treat it as green until inspected.
- Current head commit: `f8facfb7a74ebcec9e8f2f802017056e776f56ee` (mock target fix; subsequent docs/workflow improvements may advance it).
- Actual generic-device Xcode build on a caller project and artifact retrieval remain unverified.

## Historical CI state (2026-11-29)

- Run #366 at commit `9e0257c197a1e57d135fed754aeb2f281abd0671` completed with **success**.
- Verified steps include unit tests, generated Windows IDE template build with Xcode, integration request validation, repository inspection, Swift sample compile/smoke run, unsigned iOS Simulator build, package validation, and artifact/report upload.
- The prior toolbar escaped-newline syntax error is fixed; the unit-test job and reusable Simulator build job both passed.
- Windows runtime, real GitHub token permissions, live external-repository workflow dispatch, and artifact retrieval through the IDE remain unverified.

## Required workflow for future AI work

1. Read project documentation and relevant code/tests first.
2. Check the current main commit and latest Actions runs.
3. Make one small repair/change at a time when practical.
4. Add regression tests for behavior.
5. Review the diff/current file content before committing.
6. Wait for CI, inspect logs on failure, and fix failures before adding unrelated features.
7. Update README, handoff, architecture, and roadmap when state changes.
8. Clearly distinguish verified, unverified, and planned work.

## Audit follow-up\n\nSee [REPAIR_BACKLOG_2026-11-29.md](REPAIR_BACKLOG_2026-11-29.md) for the audit-reported issue list and repair sequence. The findings are pending independent source verification; verify current code/tests/CI before acting.\n\n## Next priorities
1. Run CI and verify device_ipa workflow end-to-end on macOS with a real caller project; inspect artifact upload and IPA contents.

1. Confirm the latest full CI run green; repair any failing tests or build stages.
2. Re-audit source submission, project tree, and cloud path/dispatch behavior.
3. Improve diagnostics grouping and clickable source navigation; extracted compiler error/warning/note lines are now shown separately.
4. Validate artifact download behavior on Windows; keep ZIPs unopened unless the user explicitly chooses extraction.
5. Validate the actual Tkinter application on Windows when a Windows runtime is available.
6. Test a separate caller repository live only after the user confirms a suitable repository/token; do not create unnecessary remote runs.
7. Continue IPA/signing research separately; do not imply a Simulator package is installable on a physical device.



## New real-device CI verification stage (2026-11-29)

- Added `builder/verify_device_ipa_sample.py` to perform a real generic iOS-device Xcode build for the bundled `HelloIOS` sample on macOS CI and verify IPA ZIP integrity, required Payload entries, safe paths, signing-disabled metadata, bundle ID, and manifest SHA-256 consistency.
- Builder CI now runs this script and uploads the resulting unsigned IPA, manifest, validation report, and device build log as `swiftstudio-builder-device-ipa`.
- This workflow change is committed, but its first completed Actions run must be inspected before calling the stage verified. The actual build remains unsigned and is not installable on ordinary devices.


## Verified device IPA and next UI change (2026-11-29)
- Run #400 completed successfully with device build, IPA validation, and artifact upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- Artifact `swiftstudio-builder-device-ipa` is confirmed present.
- Cloud Build target selection is now implemented: Device IPA (unsigned) or iOS Simulator. The UI change is not yet CI-verified.
- Follow next: validate UI target dispatch in CI, then add artifact metadata display (IPA name, bundle ID, file size, SHA-256) without enabling signing.


## Latest CI-verified update (2026-11-29)
- Run #407: Cloud Build target selector passed full CI (unsigned Device IPA or Simulator).
- Run #413: artifact ZIP inspection, manifest display, checksum/size verification, and integration tests passed full CI: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- The metadata inspector reads ZIP contents without extraction and rejects unsafe archive paths or excessive entries/declared size.
- Next priority is safe deleted-file source synchronization with explicit preview/confirmation; then bounded binary-file submission. Windows runtime remains unverified.


## Current handoff — 2026-11-29
- Run #441 is confirmed green for sync-preview deletion expectation correction; link: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46254033207. Earlier Run #428 was green for binary assets and per-file blob tests.
- Multi-file commit content bug was fixed: each blob now encodes the corresponding file content, not a reused previous variable. Regression assertions were added.
- Safe sync foundation: `GitHubActionsClient.list_repository_tree()` retrieves a recursive tree and refuses truncated responses; `builder/windows_ide/sync_preview.py` calculates additions, updates by Git blob SHA, and restricted deletion candidates. Local paths skipped by source submission can be protected via `local_existing_paths`.
- Sync preview backend and read-only GUI integration are now implemented (toolbar button Preview Sync). GUI fetch runs on a background thread, lists Additions/Updates/Deletion Candidates, and makes no commits/deletions. Latest UI change still needs CI verification. No deletion commit operation or live sync exists.
- For deletion safeguards: never include hidden paths, `.github` workflows, generated/protected directories, secret-like names, unsupported suffixes, or files that still exist locally (including excluded files). Show the complete candidate list and require an explicit second confirmation. If remote-tree listing is truncated or fails, abort preview/sync.


## Sync preview GUI integration — 2026-11-29
- Run #441 passed after correcting deletion candidate test expectations.
- Added `Preview Sync` toolbar button and read-only dialog in `builder/windows_ide/main.py`.
- Dialog asynchronously retrieves Git tree, collects eligible submission files, and enumerates physically existing local paths (including excluded files) to protect them from deletion candidate classification.
- Shows additions, updates, and deletion candidates in separate tabs. Preview failure aborts display and performs no remote changes.
- No commit/delete action exists. Verify CI for this UI change before further work; Windows GUI runtime remains unverified.


## Swift completion implementation (2026-11-29)

- Module: `builder/windows_ide/swift_completion.py` provides `CompletionItem`, prefix filtering, member fallback candidate lists, prefix extraction, and SourceKit-LSP discovery.
- `main.py` integrates a popup into Swift editor tabs: Ctrl+Space, auto-show on typing, dot/member suggestions, Up/Down, Tab/Enter accept, Escape hide. Toolbar includes **Check Swift LSP**.
- This is fallback completion only. The SourceKit-LSP executable is detected but not launched or connected yet. Xcode project/SwiftUI language-server support on Windows remains unverified; avoid claims of type-aware completion.
- CI Run #462 passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46257472251. Windows executable Run #7 passed packaging/startup smoke test: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46257472250. Interactive GUI remains unverified.
- Next planned work: investigate official Swift Toolchain/SourceKit-LSP on Windows, validate supported project modes and protocol behavior, then build an asynchronous LSP client with tests before wiring real completion into the UI.


## SourceKit-LSP Windows feasibility probe (2026-11-29)

- Official Swift.org docs list Windows as supported for SourceKit-LSP and provide WinGet installation for the Swift Toolchain. This does not yet prove compatibility with generated Xcode/iOS project contexts.
- Added `builder/windows_ide/sourcekit_lsp_probe.py` to launch detected SourceKit-LSP, send JSON-RPC initialize, check completionProvider, and shutdown. Added framing unit test `builder/tests/test_sourcekit_lsp_probe.py`.
- Added manual/push Windows workflow `.github/workflows/sourcekit-lsp-windows.yml` which installs `Swift.Toolchain` via WinGet and runs the probe. **Await workflow result before claiming the LSP runs successfully on Windows.**
- Probe currently validates initialize handshake and server capability only. It does not yet request actual completion results or connect the language server to Tkinter.
- Next sequence: confirm workflow success; add Swift document-open and completion request test with a simple sample; then build/test asynchronous LSP client and editor integration, preserving local fallback.


### Latest Windows SourceKit-LSP probe repair (2026-11-29)
- Run #7 failed at PowerShell invocation after successful WinGet installation. The search fallback returns file objects, so using `.Source` for their path was invalid; normalize to `.FullName` when the result is a file object.
- Workflow corrected and committed. SourceKit-LSP Windows Probe #8 and Builder CI #480 were queued/in progress at handoff; do not claim runtime verification until both results are inspected.


## SourceKit-LSP client groundwork (2026-11-29)

- Added `builder/windows_ide/sourcekit_lsp_client.py`: JSON-RPC framing, subprocess reader thread, initialize/initialized handshake, open/change document notifications, completion response normalization, and shutdown/termination cleanup. The synchronous API is intentionally designed to be called from GUI worker threads; Tk calls must remain on the UI thread.
- Added `builder/tests/test_sourcekit_lsp_client.py` for framing, Unicode byte length, response parsing, response-shape normalization, and document version rules.
- These commits are not yet CI-verified. Do not connect to Tkinter until Builder CI confirms the client tests and probe #9 has actual completion evidence. Next: inspect Windows probe #9, then implement asynchronous editor integration using a worker thread and retain local fallback on timeout/error.


## SourceKit-LSP completion blocker (2026-11-29)

- Windows Probe #9 verified Swift 6.4.3 and SourceKit-LSP installation, executable discovery, and initialize capability negotiation, but failed on the actual completion request: `Loading the standard library failed` (LSP -32001). This is a real blocker; no successful completion response has been confirmed.
- The probe script was updated to typecheck a Swift sample using the installed `swiftc` before starting LSP and capture stderr to aid diagnosis. CI result for this diagnostic revision is pending.
- Do not integrate LSP completion into Tkinter yet. Keep the local fallback active. Investigate whether Windows Swift standard library typechecking works and use the preserved SourceKit-LSP diagnostics to isolate the failure before proceeding.


## Repository audit handoff — 2026-11-29

- Read [docs/README.md](README.md) as the documentation index and [REPOSITORY_AUDIT_2026-11-29.md](REPOSITORY_AUDIT_2026-11-29.md) for findings.
- Confirmed audit repairs committed: safe relative-only API endpoint validation (avoids bearer-token leakage to arbitrary HTTPS URLs), unique ZIP basename requirement for checksum verification, expanded Swift runtime-path diagnostics, and corrected LSP dialog newlines. CI verification for these edits is pending.
- Current open P1: synchronous GitHub network operations in Connect, Submit Source, Check Build, and artifact download/inspection can block the Tk UI. Move to workers with UI-thread marshaling and progress/error states.
- Current open P2: workflow files are included in the submission review but hidden in the IDE project tree; add safe workflow visibility and prominent executable-configuration review warning.
- Bounded binary source submission and read-only Sync Preview are implemented. No deletion action exists.
- Windows EXE CI is only an 8-second process-liveness smoke test; real GUI and GitHub workflow interactions are not validated.
- SourceKit-LSP: actual completion still fails due standard-library loading on Windows Swift 6.4.3. New probe inspects runtimeLibraryPaths in addition to import/resource paths. Check latest probe report before further conclusions; do not integrate LSP into editor until nonempty completion is confirmed.


### Probe #17 follow-up evidence

- Probe #17 completed with failure at the actual standard-library typecheck/completion stage. Installation, executable discovery, unit tests, and diagnostic artifact upload passed.
- Expanded inventory found `swiftCore.dll` under runtime DLL directories, but did not find `Swift.swiftmodule` in the standard-library import paths checked by the compiler diagnostics. The toolchain's reported import directories were absent.
- Run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226283
- Do not state that the full Swift standard library is missing from every possible toolchain location; the confirmed fact is the expected import paths checked by the diagnostic were absent and typecheck/completion failed. Continue investigating a supported Windows package/layout or compiler configuration.
