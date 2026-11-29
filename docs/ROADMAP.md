# Roadmap

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the current goal, progress, acceptance criteria, and next steps. Also read AI_HANDOFF.md for project rules and current context.

## v0.1 — Actions scaffold (completed)
- [x] Repository and project direction
- [x] README and macOS Actions workflow
- [x] Python Builder entry point
- [x] Configuration validation
- [x] Workflow summary/logging

## v0.2 — Swift project inspection (completed)
- [x] Detect Swift sources and package manifests
- [x] Detect Xcode project/workspace containers
- [x] JSON inspection report
- [x] Unit tests
- [x] CI success confirmed (Run #14)

## v0.3 — Swift compile experiment (completed)
- [x] Compile a controlled Swift sample on macOS
- [x] Capture diagnostics and exit status
- [x] Produce structured result metadata
- [x] Tests
- [x] CI success confirmed (Run #22)

## v0.4 — iOS Simulator build prototype (completed)
- [x] Record Xcode/SDK toolchain details
- [x] Minimal SwiftUI sample Xcode project and shared scheme
- [x] Build for generic iOS Simulator without signing
- [x] Validate generated app bundle
- [x] CI success confirmed (Run #37)

## v0.5 — Packaging and artifacts (completed)
- [x] Define Simulator output and package metadata
- [x] Validate app bundle structure before packaging
- [x] ZIP package and verify archive contents/path safety
- [x] Manifest and SHA-256 checksum
- [x] Upload package and reports
- [x] CI success confirmed (Run #46)

## v0.6 — Reusable Builder integration interface (completed)
- [x] Define versioned build request/result schemas
- [x] Define request fields and supported target values
- [x] Implement input validation and workspace-relative path safeguards
- [x] Add sample request and validator tests
- [x] Add contract validation step to CI
- [x] Implement common structured result helper and tests
- [x] Create reusable workflow for contract validation
- [x] Wire CI to call the reusable workflow with a sample request
- [x] CI green for current request runner and inspection workflow (Run #94)
- [x] Verify request/result/inspection JSON artifact handoff for inspect (Run #94)

## v0.7 — Caller-project Simulator builds (completed)
- [x] Execute simulator target through reusable workflow
- [x] Detect one Xcode workspace/project; prefer workspace if present
- [x] Discover schemes; auto-select a sole scheme or accept explicit scheme
- [x] Build caller project for generic iOS Simulator without signing
- [x] Validate app bundle metadata and executable
- [x] Package ZIP, manifest, package report, and SHA-256
- [x] Generate structured result with toolchain/artifact metadata
- [x] Upload request/result/build outputs, including log
- [x] CI verification confirmed (Run #135)

## v0.8 — Cloud build trigger and IDE handoff (in progress)
- [x] Add workflow-dispatch template for caller repositories
- [x] Template supports request ID, project path (including repository root), and optional scheme
- [x] Template calls reusable Builder Simulator workflow
- [x] Add static template tests and CI verification
- [x] Document dispatch/status/artifact API contract
- [x] Python GitHub API client for source commits, dispatch, run status, and artifact APIs
- [x] Add submit_and_dispatch orchestration and mocked unit tests
- [x] GitHub repository/branch selection in the connection dialog
- [x] Source submission preview and confirmed GitHub commit
- [x] Confirmed cloud workflow-dispatch UI
- [x] Request workflow-run details; show returned run ID and URL in the dialog
- [ ] Live dispatch from a separate caller repository
- [x] Show run progress through manual status check and automatic tracking (20-second polling; API call runs off UI thread)\n- [x] Show run details, job summaries, failed/cancelled/timed-out step names, and retrieve selected workflow job logs and extract compiler diagnostics in the IDE
- [x] Retrieve build artifacts from the IDE
- [ ] Verify permissions and credential handling end-to-end

## Windows SwiftStudio IDE — prototype and first executable (in progress)
- [x] Initial Tkinter window and toolbar
- [x] Create starter SwiftUI project locally
- [x] Open project and browse nested file tree
- [x] Open multiple files in separate tabs
- [x] Save active editor tab and Save All
- [x] Show unsaved-change markers and confirm unsaved changes before switching projects or closing
- [x] Close active tab with save/discard/cancel prompt
- [x] Distinguish same-named files using project-relative tab paths
- [x] Destroy old tab frames when replacing the open project
- [x] Add line numbers, synchronized scrolling, basic Swift highlighting, and cursor position
- [x] CI checks for Python syntax and editor action structure
- [x] GitHub repository access verification and branch chooser
- [x] Store tokens only through the verified Windows Credential Manager backend
- [x] Safe source selection with size/file limits, secret-name filtering, and generated-folder exclusions
- [x] Source preview and explicit remote-commit confirmation
- [x] Cloud build dialog with workflow, project path, optional scheme, and explicit dispatch confirmation
- [x] Package standalone one-file/windowed `SwiftStudio.exe` with PyInstaller
- [x] Windows Actions build and 8-second startup smoke test passed (Run #1)
- [ ] Run and visually validate Tkinter app interactively on Windows
- [ ] Validate GitHub connection and token storage on Windows
- [x] Show cloud build status with automatic polling and stop control\n- [x] Show diagnostics and detailed results, including selected workflow job logs
- [x] Retrieve artifacts

## 2026-11-29 standalone Windows executable
- [x] Add PyInstaller Windows build workflow
- [x] Build one-file, windowed executable on Windows runner
- [x] Smoke test process remains alive for 8 seconds
- [x] Upload executable artifact
- [ ] Interactive Windows validation\n\n## 2026-11-29 repository audit repairs
- [x] Fix Tkinter dialog syntax error found by CI
- [x] Correct branch-pagination test to mock a full 100-entry first page
- [x] Make generated-folder exclusions case-insensitive
- [x] Harden project-path validation and align JSON schema
- [x] Exclude symlinks and generated directories from project tree/inspection/container discovery
- [x] Add regression coverage confirming normal named Xcode project/workspace containers appear in tree and source submission (corrected earlier false hidden-folder diagnosis)
- [x] Harden result validation for malformed types, hashes, and URLs
- [x] Validate app-bundle executable names and plist metadata before packaging
- [x] Normalize underscores in generated bundle identifiers
- [x] Validate source-commit paths/content/limits before creating Git blobs
- [x] Skip over files that exceed remaining source-submission byte budget
- [x] Reject invalid build paths/schemes before source commit
- [x] Add same-ref CI concurrency to cancel superseded runs
- [x] Request workflow-dispatch run details so the UI can show run ID/URL
- [x] CI green for the latest repair set (Run #375)
- [ ] Live Windows runtime test

## Audit follow-up backlog\n\nSee [REPAIR_BACKLOG_2026-11-29.md](REPAIR_BACKLOG_2026-11-29.md) for the prioritized issues to verify and repair, including submission/security, source sync, artifact handling, reproducibility, and documentation cleanup. Do not mark audit items complete without evidence.\n\n## v0.9 — Unsigned device IPA pipeline (implementation started; CI verification pending)
- [x] Add `device_ipa` target to request schema and validator
- [x] Add generic iOS-device `xcodebuild` runner with code signing disabled
- [x] Validate `.app` metadata and executable
- [x] Package into `Payload/<App>.app` and create `.ipa`
- [x] Validate ZIP integrity, required entries, and path safety
- [x] Create manifest and SHA-256
- [x] Add IPA and device-build log to artifact upload patterns
- [ ] Confirm CI tests pass
- [x] Add dedicated CI verification script and artifact-upload step for IPA, manifest, validation report, and device build log (CI result pending)
- [ ] Live end-to-end build in a separate caller repository
- [ ] IDE IPA artifact filtering/download and metadata display

Signing, certificates, provisioning profiles, and signed IPA export are explicitly out of scope.

## Completion rule

A milestone is complete only after implementation, tests, documentation, and CI/validation evidence are complete. A green CI run only proves the steps actually included.


## 2026-11-29 device IPA CI verification stage added
- [x] Add `builder/verify_device_ipa_sample.py` to run a real generic-device Xcode build of the HelloIOS sample and validate the generated unsigned IPA, required Payload entries, safe paths, signing metadata, and SHA-256 consistency
- [x] Add the verification script to Builder CI and upload its IPA/manifest/report/log artifact
- [ ] Inspect completed CI run and fix any real Xcode or packaging failures
- [ ] Confirm uploaded artifact contents from the Actions run


## v0.9 verification completed — sample device IPA
- [x] CI Run #400 successfully built, validated, and uploaded the unsigned device IPA sample and companion metadata/logs: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- [x] Confirm uploaded artifact `swiftstudio-builder-device-ipa` exists.
- [ ] Caller-repository live build and Windows runtime validation.
- [ ] IDE-specific artifact metadata display/filtering.

## Cloud Build target selection (implementation)
- [x] Add friendly UI choices for unsigned Device IPA and iOS Simulator.
- [x] Pass selected target in workflow dispatch inputs.
- [ ] Confirm latest UI change in CI.


## v0.9 — verified unsigned device IPA and IDE metadata (2026-11-29)
- [x] Run #400 confirms device build, IPA validation, and upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- [x] Cloud Build UI target selection for unsigned Device IPA and iOS Simulator (Run #407).
- [x] Inspect downloaded artifact ZIP without extracting; show manifest metadata and verify inner artifact checksum and size when present (Run #413).
- [x] Tests for safe ZIP inspection, checksum mismatch, no manifest, UI target dispatch, and metadata display integration.
- [ ] Live caller repository and actual Windows runtime tests.

## Next implementation priorities
1. Safe source synchronization for locally deleted files: preview exact remote deletions and require explicit confirmation.
2. Bounded binary file submission (images and app resources) with per-file/total size limits and preview.
3. Improve artifact metadata UI into a dedicated readable details window if needed.
4. Split the large Tkinter main.py into modules incrementally with tests.
5. Windows runtime testing when access is available.


## v0.9 — Safe source synchronization preview (in progress)
- [x] Remote Git tree listing with truncated-tree fail-closed behavior
- [x] Pure local/remote preview helper for additions, changed content, and conservative deletion candidates
- [x] Unit tests for diff classification and protected paths
- [ ] CI pass confirmed for current implementation
- [x] UI preview dialog with separate add/update/delete lists (read-only; CI verification pending)
- [x] Protect existing local files skipped by submission filters by enumerating existing local paths
- [ ] Explicit confirmation for deletion and separate commit implementation
- [ ] End-to-end live repository validation


- [x] Add read-only `Preview Sync` toolbar UI, async remote-tree request, and separated addition/update/deletion-candidate tabs (CI verification pending)
- [ ] Confirm CI for the GUI integration; validate Windows runtime when available


## Swift editor intelligence — initial completion prototype
- [x] Local fallback candidate list for Swift keywords, types, and selected SwiftUI APIs
- [x] Prefix filtering and simple member-context candidates
- [x] Tk popup: manual Ctrl+Space and automatic filtering while typing
- [x] Popup keyboard selection, Tab/Enter acceptance, Escape close
- [x] SourceKit-LSP discovery check
- [ ] Validate SourceKit-LSP installation and supported project modes on Windows
- [ ] Connect LSP process with asynchronous JSON-RPC transport and document synchronization
- [ ] Replace fallback with type-aware LSP completion when verified; keep graceful fallback
- [ ] Interactive Windows GUI verification


## SourceKit-LSP integration — feasibility gate
- [x] Add standalone JSON-RPC initialize/shutdown probe
- [x] Add unit test for Content-Length framing
- [x] Add Windows Actions workflow to install official Swift Toolchain and verify LSP initialization/completion capability
- [ ] Confirm Windows workflow result; investigate/fix install or probe failures
- [ ] Add test request for actual completion items from an opened Swift file
- [ ] Validate LSP behavior with generated Xcode project and SwiftUI imports (compatibility may be limited)
- [ ] Implement threaded/asynchronous LSP client, document synchronization, and completion request/response mapping
- [ ] Integrate LSP candidates into popup with timeout/failure fallback to local candidates
- [ ] Verify GUI interactions on real Windows desktop
