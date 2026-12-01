# SwiftStudio Builder — AI Handoff & Project Rules

**Read first:** [PROJECT_STATUS.md](PROJECT_STATUS.md), then this file, [ARCHITECTURE.md](ARCHITECTURE.md), [IDE_ARCHITECTURE.md](IDE_ARCHITECTURE.md), [IDE_INTEGRATION_API.md](IDE_INTEGRATION_API.md), and the relevant code/tests.

## Project identity and goal

- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Branch: `main`
- Client: Windows IDE prototype in Python/Tkinter, packaged as a standalone EXE.
- Cloud builder: GitHub Actions macOS runners with Xcode.
- Goal: edit Swift/iOS projects on Windows, submit reviewed source to GitHub, dispatch remote build, track results and retrieve Simulator or unsigned device artifacts.
- No signing, certificates, provisioning, or physical-device installation support.

## User and development workflow

The user is a beginner and prefers direct repo edits and complete outcomes over manual code instructions. Explain important changes in clear Japanese, keep work small, verify tests/CI, and update docs. Avoid speculative claims.

## Current implementation

### Cloud Builder
- Swift project inspection, compile sample, unsigned iOS Simulator build and package.
- Reusable caller-project workflow and request/result contract.
- Unsigned generic iOS-device build and IPA packaging/validation.
- Metadata, manifest/checksum and artifact upload.

### Windows IDE prototype
- Create/open projects, file tree, editor tabs, saving and dirty prompts, line numbers and regex highlighting.
- GitHub repository/branch connection, source submission preview and explicit commit.
- Cloud target dispatch (Simulator or unsigned device IPA).
- Run status, job/step details, selected job logs and diagnostic extraction.
- Artifact list/download, overwrite confirmation, streaming size cap and ZIP metadata/checksum inspection.
- Auto Track background polling.
- Read-only Sync Preview (add/update/deletion candidates; no remote delete action).
- Static fallback completion. SourceKit-LSP detection exists; client transport is groundwork and not connected to editor.

## Verification and current blockers

- Windows Executable Build #49 passed the eight-second process-liveness smoke test. This is not interactive GUI validation: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865241
- Builder CI #569 passed after current audit edits: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46263557237
- Unsigned device IPA sample CI #400 passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- Artifact metadata UI tests Run #413 passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- SourceKit-LSP Probe #17 installed/discovered tools and passed probe unit tests, but actual Swift typecheck/completion failed with standard-library loading. The inventory found runtime DLLs but no `Swift.swiftmodule` in the checked import paths: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226283
- Builder CI #569 fully passed the configured test/build/package stages, including reusable caller Simulator build. Windows Executable Build #49 passed packaging and an 8-second process smoke test. Interactive GUI and live GitHub operations remain unverified.

## Audit and open issues

See [REPOSITORY_AUDIT_2026-11-29.md](REPOSITORY_AUDIT_2026-11-29.md) and [REPAIR_BACKLOG_2026-11-29.md](REPAIR_BACKLOG_2026-11-29.md).

Audit fixes committed:
- GitHub API requests now reject arbitrary absolute endpoints; prevents accidentally sending a bearer token to arbitrary HTTPS destinations.
- ZIP checksum verification requires a unique artifact basename; ambiguous matches are not verified.
- SourceKit diagnostics inspect runtimeLibraryPaths as well as resource/import paths.
- LSP detection dialog newline formatting fixed.
- Documentation entry point and stale status documents refreshed.

Open priorities:
1. Verify the latest audit Builder CI.
2. Continue SourceKit-LSP diagnosis; keep static fallback until actual nonempty completions succeed.
3. GitHub Connect verification/branch listing, source commit, dispatch, run/artifact checks, and download/inspection are now worker-based. Detailed progress/cancellation UI remains outstanding.
4. Workflow review visibility implemented: restricted `.github/workflows` tree view and `WORKFLOW CONFIG` warnings in source review; verify CI.
5. Pin reusable workflow/tool versions or establish a versioned release policy.
6. Validate interactive Windows runtime when available.
7. Refactor monolithic Tkinter UI gradually with regression tests.

## Required workflow for future AI work

1. Inspect latest Actions runs and main branch commit before editing.
2. Read the relevant docs and source/tests.
3. Make a focused change; do not make unrelated UI refactors during fixes.
4. Add/update regression tests.
5. Fetch latest GitHub file SHA before sequential updates.
6. Run CI and inspect the actual run conclusion/logs; queued, cancelled, superseded and failed runs are not passes.
7. Update PROJECT_STATUS, this handoff, roadmap/backlog as relevant.
8. Report what changed, evidence, limitations, and the next priority.

## Safety and remote-change rules

- Source commits, workflow dispatch and artifact overwrite require explicit confirmation in UI.
- No automatic remote deletion. Sync Preview is read-only.
- Do not expose tokens in logs, files, or chat. Use verified Windows Credential Manager.
- Keep source submission bounded and allowlisted; filename filtering is not a guarantee secrets are absent.
- Never claim an unsigned IPA can be installed on a normal iPhone/iPad.

## Documentation index

See [docs/README.md](README.md) for the documentation index.


### Additional audit repair: ZIP member paths

Artifact ZIP inspection rejects Windows drive-prefixed member paths and malformed components; AUD-11 is CI-verified by Builder CI #569.


### ZIP member path validation expanded

The artifact inspector rejects drive prefixes and colon-containing path components (including ADS-like names), traversal and malformed components; regression tests passed in Builder CI #569.


## Latest verification (2026-11-29)
- Builder CI #569: successful full configured CI https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865223
- Windows EXE Build #49: packaging and 8-second process-liveness smoke passed https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865241
- Interactive GUI/live token operations still unverified; worker tasks do not yet have detailed progress or cancellation UI.

## C9 continuation (2026-12-01)
- Windows GUI E2E: 10/10 PASS using Mock LSP; live provider is not covered by that result.
- Latest probe fix: keep compiler standard-library typecheck input valid and separate from the incomplete pri completion source.
- Added a unit test asserting this separation.
- Latest commits pushed to main; CI for the fix must be inspected before marking it verified.
- C9 remains incomplete until Windows SourceKit-LSP typecheck and nonempty completion succeed. C10 remains not started.


## C9 Windows SourceKit-LSP prerequisite repair (2026-12-01)
- Verified the previous live probe failed: Swift compiler could not load the Windows standard library and SourceKit-LSP returned 0 completion items.
- The Windows runner image was Windows Server 2025 / `windows-2025-vs2026`; the probe installed Swift Toolchain but did not explicitly install Swift.org's documented Windows platform dependencies.
- Updated the probe workflow to install Visual Studio 2022 Community with the documented MSVC x64/x86, ARM64, and Windows SDK 22621 components before Swift; timeout is 60 minutes.
- Added a step to locate the Swift Windows SDK at the documented install path and set `SDKROOT` for later steps when found.
- This is a corrective environment change, not yet verified successful: inspect the new Actions run for dependency installation, SDKROOT detection, typecheck, and nonempty completion. C9 remains incomplete until both checks pass; GUI/device checks remain separate.


## C9 SDK path correction (2026-12-01)
- Follow-up review of the official Windows toolset layout confirms Swift components are vendor-scoped beneath the install root. The previous workflow omitted the system-wide vendor directory `%ProgramFiles%\\Swift\\Platforms\\Windows.platform\\Developer\\SDKs\\Windows.sdk` from its candidate list.
- Corrected SDK detection to include system-wide and per-user vendor-scoped paths, plus legacy/unvendor-scoped candidates; added a bounded recursive fallback under known platform roots.
- SDK detection now fails the workflow immediately with path diagnostics if `Windows.sdk` is not found instead of proceeding with an unset SDKROOT.
- Commit `ad90084` contains the workflow correction. CI result has not yet been verified; C9 is still incomplete. C10 remains blocked.


## C9 Windows workflow speed improvement (2026-12-01)
- Switched SourceKit-LSP probe runner from `windows-latest` (Windows Server 2025 / VS 2026 image) to `windows-2022`, whose official runner image documentation lists Visual Studio 2022 Build Tools, MSVC x64/x86, and Windows SDK 22621 preinstalled.
- Removed the workflow's WinGet installation of Visual Studio Community with `--force`; this was a large, redundant install step on the selected runner image.
- Added a fast prerequisite verification step using `vswhere` and checking the Windows SDK include directory. It fails if MSVC is absent; SDK versions are logged if the 22621 path is not found.
- Swift.Toolchain install via WinGet is retained because the Swift compiler and SourceKit-LSP are still required. This should reduce setup time; actual timing and the C9 probe result are not yet verified.
- Workflow optimization commit: `b9632d9`. C9 remains incomplete; C10 remains blocked.


## C9 latest runner failure and Swift installer fallback (2026-12-01)
- Run #46563831100: prerequisite verification succeeded (preinstalled Visual Studio Build Tools and Windows SDK 22621 found), then the Swift install step failed because `winget` was not present on the Windows Server 2022 runner. All later probe steps were skipped. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46563831100
- Workflow commit `86e284b` replaces the WinGet-only step with Swift.org's official Swift 6.4.3 x64 Windows installer. It downloads the installer, checks the pinned SHA-256, runs it with quiet/no-restart options, and removes the temporary installer.
- The fallback is committed but not yet CI-verified. Inspect the next Actions run, especially installer exit status, Swift/sourcekit-lsp discovery, SDKROOT, valid standard-library typecheck, and nonempty live completion. Do not mark C9 complete until both live checks pass. C10 remains blocked.


## C9 Windows SourceKit-LSP probe passed (2026-12-01)
- Run #119 succeeded on workflow commit `86e284b`: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46564578830. All job steps passed.
- Swift 6.4.3 official Windows installer download and SHA-256 check succeeded; installer exit code was 0. Both `swift.exe` and `sourcekit-lsp.exe` were located.
- Swift Windows SDK was found under the versioned per-user Swift platform directory and set as `SDKROOT`.
- SourceKit probe unit tests: 4/4 passed. The valid standard-library typecheck returned exit code 0. SourceKit-LSP initialize and completion both succeeded; `completionItemCount=200`.
- Together with the already documented mock GUI E2E 10/10, C9's automated acceptance criteria are met. Do not overstate this as validation on the user's own Windows desktop; interactive Windows GUI behavior remains unverified.
- Historical note: C10 had not started at the time of the preceding C9 verification entry. Its current completed automated status and remaining limitations are recorded in the C10 section below.



## C10 — Performance & Stability (2026-12-01)
- C10 automated acceptance is complete and is the final planned evolution stage. Do not create a C11+ stage; after C10, keep work to maintenance and practical improvements.
- Added bounded per-stage completion metrics (median/P95/min/max), UI timing display/JSON export, stale debounce-generation protection, serialized SourceKit-LSP writes, synchronized request IDs, cancellation notification, timeout cleanup/recovery, server-error handling, and regression tests.
- Windows Probe Run #123 passed 21 tests, standard-library typecheck, raw SourceKit-LSP completion, and three repeated live requests through the production client (200 candidates each): https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175402
- Builder CI Run #123 passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175484
- Windows Executable Build Run #123 passed packaging and an 8-second process-liveness smoke test: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175429
- One-run latency observations: LSP completion median 47.100 ms / P95 766.437 ms; response normalization median 0.018 ms / P95 0.023 ms. The small sample and slower first request are not a stable baseline; do not create strict timing CI gates.
- Critical limitation: `SourceKitLSPClient` is still not wired into the Tk editor completion popup. The editor remains on static fallback; live LSP measurements come from a separate Windows probe. Real interactive Windows desktop behavior remains unverified.
- Detailed report: [C10 Performance & Stability](C10_PERFORMANCE_STABILITY.md).


## SwiftUI Mirror Preview
- Toolbar action: **SwiftUI Mirror**; requires an active `.swift` editor tab.
- `swiftui_mirror_parser.py` creates data-only nodes and diagnostics; `swiftui_mirror_helpers.py` contains pure layout/color helpers; `swiftui_mirror_renderer.py` renders the supported subset with Tk widgets.
- Refresh is debounced by 600 ms after editor changes and refreshed on tab changes. Preview uses the active Swift editor content.
- Do not execute Swift code, closures, expressions, scripts, or project build commands in the local preview. Keep unsupported syntax visible as diagnostics/placeholders and describe rendering as approximate.
- Tests: `builder/tests/test_swiftui_mirror_parser.py`, `builder/tests/test_swiftui_mirror_renderer.py`; Windows GUI smoke: `builder/windows_ide/validate_swiftui_mirror_gui.py`.


## SwiftUI Mirror Preview — current fidelity work (2026-12-01)
- Static shapes PR #2 merged into main (merge commit `0836ba2`).
- Overlay/clipping PR #3 merged into main (merge commit `8969cd51ae862c2bbc2c0d184e516b1fd462d7ca`). Overlay closure children render as aligned Tk layers; clipShape pixel masking is unsupported and diagnosed.
- Batch 3 branch `preview-fidelity-images-symbols`: static image asset names are placeholders; common `systemName` values are represented by portable Unicode stand-ins and unknown symbols use a generic glyph. This is not Apple's SF Symbols rendering. CI verification is pending.
- Keep static preview restrictions: never execute Swift, closures, or dynamic expressions. Update `docs/SWIFTUI_MIRROR_PREVIEW.md` and `docs/ROADMAP.md` with each batch and confirmed evidence.


## SwiftUI Mirror Preview Stage 4 — current branch (2026-12-01)
- Stage 3 PR #4 merged to main; merge commit `ae0045a4c7bc707b22c438d1a56642b576b3fe47`; its Builder CI and Windows Executable Build both passed on PR head.
- Stage 4 branch: `preview-fidelity-image-assets`. Adds safe static asset lookup from the active Swift file's directory, common resource folders, and `.xcassets` image sets. Currently supports Tk's PNG/GIF/PPM/PGM formats. The preview holds Tk image references to prevent garbage collection and downsizes large images by integer subsampling. No upscaling or dynamic image expressions.
- Resolver rejects asset names with path separators and requires resolved files to remain under the project directory. JPEG and other formats are not supported in this batch.
- Added resolver unit tests and Windows GUI smoke fixture for actual PNG loading. Await CI; do not mark Stage 4 complete before checks pass.

### Stage 4 smoke fixture correction (2026-12-01)
- PR #5 Windows Executable Build failed at the GUI smoke fixture: `tk.PhotoImage.save()` is not a supported method.
- Fixed fixture generation by writing a valid embedded PNG byte fixture (no Tk save API or additional package required). This corrective commit is pushed to `preview-fidelity-image-assets`; inspect the rerun CI before considering Stage 4 verified.

### Second Stage 4 smoke-fixture correction (2026-12-01)
- CI on head `7029a62` failed the Windows GUI smoke assertion because the fixture PNG byte literals were double-escaped (the file contained literal `\\x..` text, not binary escape bytes). The fixture now uses proper Python byte escapes (`\\x..`) to generate valid PNG data; commit `ef29870` fixes the test fixture. Re-run both checks and verify before claiming Stage 4 passes.


## SwiftUI Mirror Preview Stage 5.3 handoff
- Working branch/PR: `preview-fidelity-device-safe-area` / PR #6. This branch now also contains Stage 5.3 Spacer expansion; the PR title/body need to be updated to reflect 5.1–5.3.
- Root preview widget is packed to fill the content viewport. Spacer uses axis-aware pack fill and expansion: VStack vertical, HStack horizontal.
- GUI smoke sample/assertions added for vertical/horizontal Spacer. Check both Builder CI and Windows EXE GUI smoke; not yet verified.
- Known limitation: Tk pack is not SwiftUI's proposal-based layout engine; Spacer distribution and nested/fixed sizing may differ.


## SwiftUI Mirror Preview Stage 5.4 handoff
- PR #6 branch now includes 5.4 stack-alignment smoke checks: VStack trailing => east anchor; HStack bottom => south anchor.
- Renderer alignment behavior existed; this stage adds regression coverage rather than a new algorithm. CI pending.
- Custom alignment guides remain unsupported.


## Stage 5.4 device-test follow-up — adaptive text wrapping (2026-12-01)
- Real Windows preview testing found Text and image-symbol labels clipping horizontally even when Device and Safe Area settings changed.
- Confirmed renderer cause: Text Labels used a fixed `wraplength=300` instead of the available parent width.
- Text and placeholder/system-symbol labels now calculate wraplength from their parent width and update when the parent resizes. The local preview remains a Tk approximation; native SwiftUI text metrics are not reproduced.
- Added helper tests and a Windows GUI smoke assertion for width adaptation. CI/device validation is pending.


## Dynamic Island visual refinement (2026-12-01)
- Refined the island pill with a dark fill and subtle outline.
- Added a small camera/sensor detail to iPhone presets, scaled with the viewport; generic preset hides it.
- Added helper geometry checks and GUI smoke assertions for sensor visibility.
- Still a Tk approximation: it does not emulate live Dynamic Island activities, animations, or iOS status-bar behavior.


## Dynamic Island shape refinement
- Replaced the ellipse with a smooth capsule outline (rounded ends, elongated pill silhouette).
- Moved the camera/lens detail to the left end of the capsule.
- Added geometry unit tests and a GUI smoke assertion for the capsule renderer.
- This remains a Tk approximation, not native iOS rendering.


## Latest follow-up (PR #6, 2026-12-01)
- CI is green for `6c8cea5` on Builder CI and Windows Executable Build.
- The direct-import fallback now imports the capsule polygon helper used by the Dynamic Island drawing path.
- Keep PR #6 unmerged until user review and Windows visual validation; preview is an approximation, not Swift execution.


## SwiftUI Mirror Preview window enhancement
- The preview offers a user-controlled **Always on top** checkbox (default off), implemented using Tk's native `-topmost` window attribute. GUI smoke validation checks the toggle transitions.


## SwiftUI Mirror runtime error handling
- A Windows user screenshot reported a partially displayed preview window. The exact exception is not yet captured.
- Renderer refresh should now show an error placeholder/diagnostic rather than a blank canvas, and initialization errors should be reported with partial-window cleanup.
- Validate on Windows and do not infer root cause until the surfaced exception is reviewed.


## PR #6 runtime init bug verified
- Windows GUI smoke failed with `AttributeError: SwiftUIMirrorPreview has no attribute _toggle_always_on_top` during Checkbutton construction. Add/keep method and rerun Windows smoke before user testing.


## PR #6 post-incident code audit
- Focused review found the adaptive-wrap helper's tests were not testing the renderer's actual formula. Renderer now calls the helper directly.
- Narrow containers now use a wrap width capped to available parent width instead of an 80 px floor.
- GUI smoke now exercises error placeholder and recovery path by injecting a render exception.
- Check latest CI before user testing.


## SwiftUI Mirror launch path audit
- Launch path now handles stale/destroyed preview references and constructor exceptions. It destroys partial preview Toplevels and shows the initialization error. Verify latest CI.


## GUI smoke wrap assertion
- The smoke test root is withdrawn; widths may not be mapped yet. Compare wraplength to helper result, not raw width limit, then rerun Windows GUI smoke.

- Launch exception dialog now uses readable line breaks.

- Smoke PNG fixture now persists for the whole GUI test, including forced-render-error recovery and normal rerender, to prevent false asset loading failures.

- GUI smoke setup fixed so the temporary PNG fixture is available throughout the test.

- Corrected a missing closing parenthesis in the smoke PNG fixture helper after Windows CI syntax check failure.
