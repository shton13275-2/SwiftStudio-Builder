# Project Status and Goal

Last updated: 2026-11-29

## Windows executable milestone (verified)

- A standalone `SwiftStudio.exe` was packaged using PyInstaller `--onefile --windowed` on `windows-latest`.
- Windows Actions Run #1 succeeded: build, startup smoke test (8-second process-liveness check), and artifact upload. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46255774476
- Artifact `SwiftStudio-Windows-Executable` is available from the run page; size is about 14 MB and expiry is 2027-02-27.
- Smoke test confirms only basic startup/process liveness, not full interactive functionality. Real Windows GUI, GitHub token connection, source commit, dispatch, and artifact download via the UI remain unverified.

This document is the concise project overview for the user and for AI assistants continuing development. Read this together with `README.md`, `docs/AI_HANDOFF.md`, `docs/ARCHITECTURE.md`, and `docs/ROADMAP.md` before making changes.

## Project identity

- Project: SwiftStudio-Builder
- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Default branch: `main`
- User environment: Windows; no Mac available
- IDE prototype: Python/Tkinter
- Remote Apple toolchain: GitHub Actions macOS runners with Xcode
- Apple Developer signing: intentionally excluded
- Target deliverable: unsigned iOS-device IPA package, generated and downloadable through the IDE

## Final goal

Provide a Windows workflow where the user can:

1. Create a Swift/iOS project in the IDE.
2. Browse and edit Swift and project files; save changes.
3. Connect a GitHub repository and branch.
4. Submit source files to the selected repository after reviewing and confirming.
5. Dispatch a cloud build on GitHub Actions/macOS using Xcode.
6. Track the run, view job details and build logs, and inspect compiler diagnostics.
7. Build for iOS Simulator and generic iOS device with signing disabled.
8. Generate an unsigned IPA by packaging the device-built app in a `Payload/<App>.app` ZIP structure.
9. Validate and retrieve the IPA artifact in the IDE, view basic metadata, and verify its checksum.

**Important limitation:** An unsigned IPA is a package artifact; it is not ordinarily directly installable on an iPhone/iPad. Installability is not part of this project's acceptance goal.

## Scope exclusions

Do not implement or plan work for:
- Apple Developer certificates or certificate management
- Provisioning profiles
- Signing or signed IPA export
- Signed-device installation workflows
- A native Swift/Xcode compiler replacement
- A Mac desktop IDE

Use Apple-provided Xcode/Swift tooling on the hosted macOS runner; the Windows IDE is the client and orchestration layer.

## Current implementation recorded in repository docs

Implemented in code (runtime validation may still be outstanding):
- Tkinter IDE prototype and project creation/opening
- Project file tree and multiple editor tabs
- Saving active tab and Save All; unsaved-change prompts
- Line numbers, synchronized scrolling, simple Swift syntax highlighting, cursor status
- GitHub repository/branch selection and source submission preview/confirmation
- Token storage through Windows Credential Manager backend
- Cloud workflow dispatch and run detail retrieval
- Build status tracking with automatic polling and stop control
- Build/run diagnostics, selected-job log retrieval, and extraction of compiler error/warning/note lines
- Artifact listing and ZIP download
- Builder workflows for inspection, Swift compile experiment, unsigned Simulator build, and unsigned device IPA build/package (CI verified)
- Reusable workflow for caller-project Simulator builds

## Not yet verified or not yet implemented

- Actual Windows runtime/interactive GUI behavior (basic packaged startup smoke test now passed on a Windows Actions runner)
- Live GitHub token storage, permissions, and dispatch end-to-end on Windows
- Full live dispatch from a separate caller repository and artifact retrieval through the IDE
- Diagnostic parsing into structured source file/line/column fields and source navigation
- Device IPA target code and a real generic-device sample CI verification stage are committed; latest CI result for the new stage is pending inspection
- Hosted generic iOS-device build and packaging end-to-end validation (new CI stage added; result pending
- IDE IPA-specific artifact filtering/download and metadata display
- Live unsigned IPA build test from an actual caller repository

Do not confuse code implementation with runtime verification. A CI run verifies only the stages it actually executes.

## Deferred audit repairs\n\nTrack findings, priorities, and verification status in [REPAIR_BACKLOG_2026-11-29.md](REPAIR_BACKLOG_2026-11-29.md). Items in that backlog are audit-reported and pending source verification.\n\n## Roadmap and next work

### 1. Verify the new unsigned device IPA pipeline in CI
- Run CI for the new target, package validator, and regression tests.
- Inspect failing steps and logs; fix and rerun until green.
- Then test an actual caller project on hosted macOS and confirm the IPA/report artifacts.

### 2. Finish compiler diagnostics
- Parse diagnostic records into severity, file path, line, optional column, and message.
- Improve grouping and presentation.
- Add source navigation only if supported by the editor's project/file state.
- Add regression tests.

### 3. Audit the Windows IDE and cloud integration
- Review relevant code and tests.
- Validate GitHub API permission handling and credential storage.
- Test source preview/commit, dispatch, polling, log retrieval, and artifact download.
- Run and visually inspect the app on Windows when a Windows runtime is available.

### 4. Complete and validate the Simulator prototype
- Build an actual caller-project Simulator target.
- Confirm artifact contents and IDE retrieval.
- Fix issues and document validation evidence.

### 5. Complete unsigned device IPA output
- Add a versioned request target for device build (unsigned only).
- Build for generic iOS device with signing disabled.
- Validate the built app bundle and metadata.
- Package app under `Payload/<App>.app` and create the IPA ZIP.
- Validate IPA structure and safe paths.
- Generate manifest and SHA-256.
- Upload IPA/report artifacts and expose them in IDE artifact UI.
- Display IPA metadata such as bundle identifier, version, size, and checksum where available.

### 6. Final acceptance and documentation
- Run CI and inspect results.
- Perform an end-to-end test with a caller project.
- Verify artifact integrity and retrieval.
- Update docs with verified results and limitations.
- Mark the initial release complete only when acceptance checks are evidenced.

## Acceptance criteria

The initial project goal is met only when:
- The IDE runs on Windows and its core editing/project operations work.
- GitHub source submission and workflow dispatch work with the user's configured repository.
- Simulator build and artifacts are verified end-to-end.
- An unsigned device IPA can be generated by Actions, structurally validated, uploaded, downloaded by the IDE, and inspected.
- The docs clearly state that the unsigned IPA is not ordinarily directly installable.
- No signing/certificate/provisioning feature is introduced.

## Development rules

- Documentation-first and incremental.
- Prefer reusing the existing Builder, request/result contracts, and workflows.
- Make small changes; tests for behavior changes.
- Inspect diffs and current branch/head before committing.
- Wait for CI and inspect failures before declaring milestones.
- Update this document, handoff, architecture, and roadmap when state changes.
- Be explicit about confirmed, unverified, and planned items.


## Device IPA CI verification update (2026-11-29)

A dedicated CI script now builds the bundled HelloIOS sample for generic iOS Device with signing disabled, packages it into an IPA, and checks ZIP integrity, Payload entries, path safety, manifest metadata, and checksum consistency. Builder CI uploads the IPA, manifest, validation report, and device build log. The code/workflow is committed; verification status remains pending until the Actions run completes and its logs are reviewed.


## Verified update — unsigned device IPA (2026-11-29)
- CI Run #400 passed all steps, including generic-device build, validation, and upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- Artifact `swiftstudio-builder-device-ipa` is uploaded with IPA, manifest, validation report, and device build log.
- Cloud Build UI target selection (Device IPA unsigned / iOS Simulator) is implemented; latest UI commits need CI confirmation.
- Real caller-project builds and Windows GUI runtime remain unverified.


## Latest CI-verified IDE progress (2026-11-29)
- Run #407 verified Cloud Build target selection (unsigned Device IPA or iOS Simulator).
- Run #413 verified artifact ZIP inspection, manifest display, checksum/size validation, UI integration, and full CI: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- Artifact metadata now includes app filename, Bundle ID, target, signing state, size, SHA-256, checksum/size verification, and physical-device installability metadata when available.
- Next priority: safe deleted-file sync preview/confirmation and bounded binary source support; Windows GUI validation remains unverified.


## Latest progress — 2026-11-29
- Run #428 passed and verified bounded binary asset submission plus binary blob upload tests.
- Follow-up repair: multi-file blob encoding was corrected so each file's own content is encoded before blob creation; a regression test verifies two distinct file blobs. CI verification for this commit is pending.
- Safe sync foundation is being added: remote tree inspection rejects truncated trees, and a pure preview helper classifies additions, content updates (Git blob SHA), and conservative deletion candidates. This is not yet wired into the IDE UI and has no deletion execution path.
- Next: verify sync-preview CI, then implement a UI preview with local-excluded-file protection, explicit deletion confirmation, and a separate delete commit path. Never auto-delete.


## Swift code completion progress (2026-11-29)

- Implemented a local fallback completion candidate provider for Swift keywords, common types, and starter SwiftUI APIs.
- Tk editor completion popup supports Ctrl+Space, prefix filtering, member-context fallback suggestions, Up/Down selection, Tab/Enter insertion, and Escape dismissal.
- Added SourceKit-LSP executable discovery (PATH and common Swift toolchain locations) and a UI check button. **Discovery only; the LSP process is not yet connected to the editor.**
- The fallback is intentionally not type-aware and is not a substitute for SourceKit-LSP.
- CI Run #462 succeeded (unit tests and full Builder jobs); Windows Executable Run #7 succeeded (packaging and startup smoke test). These do not verify interactive popup use on a physical Windows desktop.
- Next: SourceKit-LSP compatibility/connection feasibility for Windows and generated Xcode project SwiftUI files; implement LSP transport and completion requests only after verifying protocol/toolchain behavior.


## SourceKit-LSP Windows feasibility probe (2026-11-29)

- Swift.org currently documents Swift Toolchain installation on Windows via WinGet (`Swift.Toolchain`) and lists SourceKit-LSP as supported on Windows. This establishes platform/tool availability, not proof that the IDE's Xcode/iOS project context is fully supported.
- Added `builder/windows_ide/sourcekit_lsp_probe.py`: a subprocess probe that performs the LSP JSON-RPC initialize handshake, checks the advertised completionProvider, then shuts down cleanly.
- Added a Windows Actions workflow `.github/workflows/sourcekit-lsp-windows.yml` that installs the official Swift Toolchain package and runs the probe. The workflow is the next evidence gate; do not claim Windows LSP runtime success until it completes green.
- Added a unit test for JSON-RPC Content-Length framing. The main CI and Windows executable build also need to confirm these new Python files don't regress.
- Probe tests toolchain/server startup and LSP initialization only. It does not yet test a completion request, Xcode project support, SwiftUI SDK completion, or editor integration.
- Next: inspect the Windows probe workflow; if green, extend it to open a sample Swift source and request completions before implementing an asynchronous editor LSP client.


### SourceKit-LSP Windows probe update (2026-11-29)
- Windows Probe Run #7 failed in the PowerShell tool-discovery step after WinGet installation succeeded. The root cause was using the `.Source` property for a file object returned by recursive `Get-ChildItem`; file objects expose `.FullName`.
- Updated the workflow to normalize both discovered tool paths (CommandInfo uses `.Source`, file objects use `.FullName`) before invoking Swift or adding the LSP directory to PATH.
- Follow-up Windows Probe Run #8 and Builder CI Run #480 are queued/in progress at the time of this update. Runtime verification remains pending.


### SourceKit-LSP Windows runtime checkpoint (2026-11-29)
- SourceKit-LSP Windows Probe Run #8 passed all steps on Windows Actions: Swift Toolchain 6.4.3 installed, Swift and SourceKit-LSP executables located, framing unit test passed, LSP initialize advertised completionProvider, and shutdown succeeded. This verifies server startup and initialization on the CI Windows runner only.
- Extended the probe to open a temporary Swift document containing the prefix `pri`, issue `textDocument/completion`, and require a nonempty response. Probe Run #9, Builder CI #483, and Windows EXE Run #17 are pending at this checkpoint.
- Actual editor integration, project-specific SwiftUI/Xcode context, and interactive GUI remain unverified.


### SourceKit-LSP transport foundation (2026-11-29)
- Added `sourcekit_lsp_client.py` with JSON-RPC transport, process lifecycle, initialize handshake, didOpen/didChange, and completion response normalization. Added focused protocol unit tests.
- The client groundwork is committed but CI verification is pending. No editor integration yet; local fallback remains the active completion provider until probe #9 and client tests pass.
- Windows EXE Run #17 passed packaging/startup smoke testing, but it does not validate SourceKit-LSP completion integration.


### SourceKit-LSP completion probe failure and diagnosis (2026-11-29)
- Windows Probe #9 successfully installed Swift 6.4.3, located Swift and SourceKit-LSP, passed framing tests, and initialized LSP with completion capability. The actual completion request failed with `Loading the standard library failed` (LSP error -32001). This is confirmed; do not mark real completions as working.
- The probe is being extended to typecheck a sample with the bundled `swiftc` before LSP requests and preserve SourceKit-LSP stderr diagnostics. This diagnostic update is committed; verification is pending.
- SourceKit-LSP transport client is groundwork only. UI integration is paused until standard-library completion behavior is resolved.


## Full repository audit update — 2026-11-29

- Audited the repository tree (72 tracked file entries) and reviewed documentation, Windows IDE modules, GitHub client, build/packaging paths, workflows and tests. Findings and follow-up priorities: [REPOSITORY_AUDIT_2026-11-29.md](REPOSITORY_AUDIT_2026-11-29.md).
- Confirmed fixes committed: GitHub API client rejects arbitrary absolute endpoints; artifact checksum verification requires a unique ZIP basename; LSP diagnostics now inspect all runtime-library paths reported by `swiftc -print-target-info`; the LSP detection dialog's line breaks are corrected.
- Follow-up CI for these audit changes is pending; don't claim them CI-verified yet.
- Remaining priority findings: synchronous network calls can block Tkinter; workflow files are hidden from the project tree despite being included in source review; Windows EXE CI is process-liveness smoke-only; SourceKit-LSP completion is not integrated and remains blocked by standard-library loading.
- Added `docs/README.md` as the documentation entry point and refreshed the repair backlog.


## SourceKit-LSP Probe #17 result — 2026-11-29

- Windows Swift 6.4.3 installation and tool discovery succeeded; probe unit tests passed; diagnostic artifact upload succeeded.
- Actual typecheck/completion still failed. The expanded runtime inventory found `swiftCore.dll` in runtime binary locations, but no `Swift.swiftmodule` in the checked standard-library import locations. The reported import directories are absent. The LSP error remains `Loading the standard library failed`.
- Probe #17: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226283
- This is evidence that the current WinGet-installed toolchain lacks or misreferences the standard-library module files needed by the probe; it does not yet establish the correct Windows toolchain install/configuration.
- Keep local fallback completion active and defer editor LSP integration.
