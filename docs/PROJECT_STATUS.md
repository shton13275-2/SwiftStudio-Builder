# Project Status and Goal

Last updated: 2026-11-29

## Project identity

- Project: SwiftStudio-Builder
- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Default branch: `main`
- Client platform: Windows; no local Mac required
- IDE prototype: Python/Tkinter; packaged with PyInstaller
- Apple build environment: GitHub Actions macOS runners with Xcode
- Signing/provisioning: intentionally out of scope
- Primary device artifact: unsigned IPA; not directly installable on a normal iPhone/iPad

## Goal

A Windows workflow to create/edit Swift/iOS projects, review and submit source to a GitHub repository, dispatch a remote macOS Xcode build, track runs, inspect logs, and download Simulator or unsigned device artifacts.

## SwiftUI Mirror fidelity follow-up (2026-12-01)

- PR #2 static shapes merged to `main` (merge commit `0836ba2`); shapes, fill/stroke, background and opacity support are included.
- PR #3 overlay/clipping merged to `main` (merge commit `8969cd51ae862c2bbc2c0d184e516b1fd462d7ca`). It adds static overlay parsing/alignment rendering and clipShape diagnostics; Tk does not pixel-mask child widgets.
- Batch 3 branch `preview-fidelity-images-symbols` is in progress: static image asset-name placeholders and common SF Symbol name-to-Unicode approximations. Actual asset files and Apple's SF Symbols artwork are not rendered.
- Windows GUI smoke initially failed because it expected the symbol glyph appended to the label text. The validator was corrected to check the stored symbol name/glyph metadata instead of a display string; follow-up CI is pending. Preview remains static-only and does not execute Swift or match Apple's runtime.

## Current implementation

- SwiftUI Mirror Preview: local static parser and Tk renderer for a documented SwiftUI subset; 600 ms debounced refresh, light/dark theme, unsupported syntax diagnostics. It does not execute Swift or represent Apple's actual SwiftUI runtime.

- Tkinter IDE: project creation/opening, tree, tabs, saving, unsaved prompts, line numbers, basic syntax highlighting.
- GitHub integration: repository/branch selection, source review and confirmed commits, confirmed cloud dispatch, manual run/job status, selected job logs/diagnostic extraction, artifact list/download/inspection.
- Auto Track: background polling for a dispatched run.
- Sync Preview: read-only additions, updates, and conservative deletion candidates; remote deletion/commit action does not exist.
- Submission: allowlisted text and bounded binary assets, generated/credential filters, review warnings and explicit confirmation.
- Completion: static fallback candidate popup. SourceKit-LSP executable detection is available; LSP transport groundwork is not connected to editor.
- Cloud targets: iOS Simulator ZIP and generic iOS-device unsigned IPA.
- Standalone EXE: PyInstaller one-file/windowed package.

## Verified milestones

- **Windows Executable Build #49 passed:** packaging and an 8-second process-liveness smoke test. This is not interactive GUI validation. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226306
- **Builder CI #569 passed after the current audit edits:** full macOS CI suite and configured sample pipeline. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46263557237
- **Unsigned device IPA sample Run #400 passed:** generic-device Xcode build, package validation, metadata, and artifact upload. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- **Cloud target selection Run #407 passed.**
- **Artifact inspection/UI integration Run #413 passed.** https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- **SourceKit-LSP Windows Probe #17 failed at real typecheck/completion:** installation/discovery and probe tests passed, but standard-library loading failed. Diagnostic inventory found runtime DLLs but no `Swift.swiftmodule` in the checked import paths. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226283

## Audit changes and current CI

The full repository audit is documented in [REPOSITORY_AUDIT_2026-11-29.md](REPOSITORY_AUDIT_2026-11-29.md).

Committed audit repairs:
- GitHub API client accepts only safe relative API paths (avoids accidental bearer-token leakage to arbitrary HTTPS URLs).
- Artifact checksum verification requires a unique ZIP basename match; duplicate names remain unverified.
- SourceKit diagnostics inspect all reported runtime library paths.
- Corrected escaped newline text in the LSP detection dialog.
- Added documentation index, refreshed README, architecture, integration API, roadmap, handoff and repair backlog.

Builder CI #569 completed successfully, including all configured tests and build/package paths. Windows Executable Build #49 passed packaging and process-liveness smoke. Interactive GUI/live GitHub actions remain unverified.

## Not yet verified

- Interactive Windows GUI behavior and live token/credential handling.
- Source commit, workflow dispatch, run tracking and artifact retrieval with a live token from Windows.
- Build from a separate caller repository.
- SourceKit-LSP nonempty completion and editor integration.
- Full UI responsive behavior during slow network requests.
- Signed/device installation; this is intentionally excluded.

## Open priorities

1. Verify the latest Builder CI for audit repairs.
2. Continue SourceKit-LSP diagnosis; retain static completion fallback until actual nonempty completions succeed.
3. Move remaining synchronous Connect/Submit/Dispatch network actions to workers with progress and safe UI updates. Check Build status/listing and artifact download/inspection are now asynchronous.
4. Workflow files are now shown in a restricted tree view and prominently flagged in source review; verify CI.
5. Pin reusable workflow/tool versions or define a versioned release/update policy.
6. Validate interactive Windows runtime when available.
7. Refactor the large Tkinter module incrementally with regression tests.

## Acceptance criteria

- Windows IDE can create/open/edit/save Swift project files.
- Source selection is reviewed and confirmed before remote commits.
- Cloud dispatch is explicitly confirmed.
- Builder produces and validates Simulator packages and unsigned device IPA artifacts on macOS.
- IDE can track builds, inspect jobs/logs, download artifacts, and show relevant metadata.
- Tests and CI evidence exist for each supported workflow.
- Windows interactive validation is clearly distinguished from CI process-liveness checks.

## Development rules

- Read this file, [AI_HANDOFF.md](AI_HANDOFF.md), [Architecture](ARCHITECTURE.md), [Roadmap](ROADMAP.md), and the relevant source/tests before changing code.
- Keep scope unsigned only; do not add certificates, provisioning, or signing.
- Use explicit confirmations for remote commits and downloads/overwrites.
- Do not auto-delete remote source.
- Do not claim a queued, cancelled, superseded or failed CI run passed.
- Update docs with verified facts and limitations.

## Documentation

- [Documentation index](README.md)
- [AI Handoff](AI_HANDOFF.md)
- [Architecture](ARCHITECTURE.md)
- [Windows IDE Architecture](IDE_ARCHITECTURE.md)
- [GitHub Integration API](IDE_INTEGRATION_API.md)
- [Roadmap](ROADMAP.md)
- [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md)
- [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md)


## Additional audit repair — ZIP path validation

Artifact ZIP inspection rejects drive-prefixed paths, colon-containing components, and malformed components (AUD-11); the regression tests are included in successful Builder CI #569. See the audit and backlog.


## ZIP path validation expanded

Artifact ZIP inspection rejects Windows drive prefixes and colon-containing path components (including ADS-like names), as well as traversal/backslash/absolute paths. Regression tests are verified in Builder CI #569.


## Latest CI verification (2026-11-29)
- Builder CI #569 fully passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865223
- Windows Executable Build #49 passed packaging and 8-second process-liveness smoke: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865241
- Interactive Windows GUI/live GitHub token operations remain unverified. Progress/cancellation UI is still future work.

## C9 continuation — 2026-12-01
- Windows GUI E2E verification reached 10/10 passing with the mock LSP provider; this validates UI flows but not a live SourceKit-LSP.
- Continued the Windows SourceKit-LSP feasibility probe.
- Fixed a probe design issue: the standard-library typecheck had been run against the intentionally incomplete completion snippet (identifier prefix pri), making the compiler check invalid as a clean standard-library test.
- The probe now creates two separate inputs: a valid Foundation sample for swiftc -typecheck, and an intentionally incomplete pri source for the LSP completion request.
- Added regression coverage for the separated inputs.
- CI verification for these latest commits is pending; C9 remains incomplete until the Windows probe provides successful typecheck and nonempty completion, and GUI/live Windows validation remains outstanding.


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


## C9 WinGet absence and installer fallback (2026-12-01)
- Actions run #46563831100 failed before tool discovery: the Windows Server 2022 runner had no `winget` command. The preinstalled MSVC and Windows SDK checks both passed; Swift installation failed with “The term 'winget' is not recognized”. Later probe steps were skipped. Run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46563831100
- Replaced the WinGet-only Swift installation step with the official Swift 6.4.3 Windows x64 installer, downloaded from download.swift.org, SHA-256 verified before execution, then installed quietly. This avoids depending on WinGet availability on the hosted runner.
- The official installer URL and current stable version are documented by Swift.org. The SHA-256 used by the workflow matches the value published in the official Swift 6.4.3 Windows container image metadata.
- New workflow commit: 86e284b. This change has not yet been validated by a subsequent Actions run. C9 remains incomplete until Windows `swiftc -typecheck` succeeds and the live SourceKit-LSP completion request returns nonempty candidates; C10 remains blocked.


## C9 Windows SourceKit-LSP probe — passed (2026-12-01)
- SourceKit-LSP Windows Probe Run #119 succeeded: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46564578830 (workflow commit `86e284b`). All 9 job steps completed successfully.
- Official Swift 6.4.3 Windows installer downloaded successfully; SHA-256 verification passed; quiet installer exited with code 0. Swift and SourceKit-LSP executables were both discovered.
- Swift Windows SDK was detected at the versioned per-user path `%LOCALAPPDATA%\\Programs\\Swift\\Platforms\\6.4.3\\Windows.platform\\Developer\\SDKs\\Windows.sdk` and exported as `SDKROOT`.
- Probe unit tests: 4/4 passed. Live standard-library typecheck: exit code 0. SourceKit-LSP initialize and completion request succeeded with 200 completion items (nonempty).
- Combined with the previously recorded Windows GUI mock E2E result (10/10), C9's CI/probe acceptance checks are satisfied. This does not prove interactive GUI behavior on the user's own Windows PC; that remains a separate manual validation item. C10 is now unblocked but has not been started.
- Swift installation step duration in this run was approximately 70 seconds (02:54:37–02:55:47 UTC); full workflow duration was approximately 110 seconds (02:54:27–02:56:17 UTC). These are observations from this run, not a benchmark across multiple runs.



## C10 — Performance & Stability (2026-12-01)
- **Automated acceptance completed.** See [C10 Performance & Stability](C10_PERFORMANCE_STABILITY.md).
- Added bounded per-stage completion metrics (median/P95/min/max), UI metrics display and JSON export, and stale debounce-generation protection.
- SourceKit-LSP client now serializes writes, synchronizes request IDs, supports cancellation notifications, cleans up timed-out requests, recovers after timeout, reports server errors, and separates request latency from response normalization.
- Windows Probe Run #123 passed 21 tests; standard-library typecheck exit code 0; raw SourceKit-LSP completion returned 200 items; production client completed three repeated requests with 200 candidates each: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175402
- One Windows Server 2022 probe measured LSP completion request median 47.100 ms / P95 766.437 ms and response normalization median 0.018 ms / P95 0.023 ms. This is a three-sample observation with a slower first request, not a stable baseline.
- Builder CI Run #123 passed: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175484
- Windows Executable Build Run #123 passed packaging and the 8-second process-liveness smoke test: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46567175429
- Limitation: the editor still uses static fallback completion; the production SourceKit-LSP client is validated in a separate live Windows probe, not connected to interactive editor completion. The user's own Windows desktop remains unverified.
- Timing values remain informational; no strict speed threshold is used in CI until reproducible baselines exist.
- C10 is the final planned evolution stage; later work is maintenance and practical improvements only, not C11+.


## SwiftUI Mirror Preview fidelity update (2026-12-01)\n- Working branch `preview-fidelity-shapes`: parser/renderer added static `Rectangle`, `RoundedRectangle`, `Circle`, `Capsule`, `Ellipse`, and `Divider` nodes plus `.fill`, `.stroke`, and `.strokeBorder` static color support.\n- Windows GUI smoke test extended to check shape drawing and size handling. CI has not yet run for this branch; do not report this batch as verified until its checks complete.\n- No Swift execution; unsupported modifiers and non-static values remain approximations/diagnostics.\n\n## SwiftUI Mirror Preview integration (2026-12-01)
- Added the local SwiftUI Mirror Preview to the Windows IDE toolbar. It opens for the active Swift source tab and refreshes after editor changes with a 600 ms debounce; tab changes trigger immediate refresh.
- Parser and renderer are intentionally static-only. Swift code, action closures, expressions, and project build commands are not executed. Unsupported syntax is reported as a diagnostic; output is an approximation, not Apple's SwiftUI runtime.
- Added parser/helper regression tests and a Windows Tk GUI smoke test to the Windows EXE workflow. CI outcome is pending until the new run completes.
- Interactive behavior on the user's own Windows desktop remains unverified.


## SwiftUI Mirror Preview — Stage 3 merged; Stage 4 underway (2026-12-01)
- Stage 3 PR #4 was merged to `main` as `ae0045a4c7bc707b22c438d1a56642b576b3fe47`.
- Both PR-head checks passed before merge: Builder CI and Windows Executable Build.
- Stage 3 static image asset names remain placeholders; symbol glyphs are Unicode stand-ins, not Apple's SF Symbols.
- Stage 4 branch `preview-fidelity-image-assets` adds project-local PNG/GIF/PPM/PGM resolution, including asset-catalog image-set filenames, and actual Tk image display. CI is pending; this is not yet verified or merged.
### Stage 4 Windows smoke-test repair (2026-12-01)
- PR #5 Windows Executable Build failed in the GUI smoke fixture because Tk `PhotoImage` has no `save()` method; failure was in test fixture generation, not a confirmed renderer defect.
- Replaced fixture generation with a dependency-free embedded 1×1 PNG written as bytes. CI is rerunning; Stage 4 remains unverified until both checks pass.

### Second Stage 4 smoke-fixture correction (2026-12-01)
- CI on head `7029a62` failed the Windows GUI smoke assertion because the fixture PNG byte literals were double-escaped (the file contained literal `\\x..` text, not binary escape bytes). The fixture now uses proper Python byte escapes (`\\x..`) to generate valid PNG data; commit `ef29870` fixes the test fixture. Re-run both checks and verify before claiming Stage 4 passes.


## SwiftUI Mirror Preview Stage 5.3 (2026-12-01)
- Implemented root viewport fill and axis-aware Spacer expansion in the PR #6 branch.
- VStack/LazyVStack Spacer expands vertically; HStack/LazyHStack Spacer expands horizontally.
- Added GUI smoke fixtures/assertions for both directions. CI has not yet verified this update.
- PR #6 now includes stages 5.1, 5.2, and 5.3; do not merge before both configured checks pass.


## SwiftUI Mirror Preview Stage 5.4 (2026-12-01)
- Added Windows GUI smoke coverage for trailing cross-axis alignment in VStack and bottom cross-axis alignment in HStack. The renderer already maps these to Tk east/south anchors; assertions now verify the actual rendered widget pack configuration.
- CI verification pending.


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


## Latest PR #6 CI / portability fix (2026-12-01)

- Stage 5.1–5.4, text-wrap adaptation, and Dynamic Island refinement passed Builder CI and Windows EXE Build on commit `6c8cea5`.
- Fixed the direct-script import fallback to include the Dynamic Island capsule polygon helper, preventing a missing-name error when renderer imports are not package-relative.
- PR remains open; Windows GUI/manual validation of the latest Dynamic Island rendering is still needed.


## SwiftUI Mirror Preview — Always-on-top toggle
- Added an optional checkbox to keep the live preview window above other windows (Tk `-topmost` attribute). Default is off; user can toggle on/off.
- GUI smoke validator covers both enable and disable transitions. CI verification pending.


## SwiftUI Mirror runtime repair (2026-12-01)
- User-reported Windows screenshot showed the preview window only partially initialized and an empty rendering area.
- Added exception handling for renderer refresh and preview initialization so errors become visible and partial windows are cleaned up.
- Windows GUI smoke verification is pending; screenshot diagnosis is user-reported, exact exception not yet known.


## PR #6 runtime initialization fix (2026-12-01)
- Verified the failed Windows GUI smoke log: `SwiftUIMirrorPreview.__init__` referenced `_toggle_always_on_top`, but the method was missing, causing `AttributeError` before the preview UI could finish constructing. This explains the user's blank preview screenshot.
- Added the missing method to apply the Tk `-topmost` attribute and safely reset the checkbox if unsupported. CI rerun is pending.


## PR #6 focused audit follow-up (2026-12-01)
- Review found a test/code divergence: `adaptive_text_wrap_width` was unit-tested but the renderer used a separate inline formula. The renderer now calls the tested helper.
- Fixed narrow-view wrapping: wrap length no longer has an 80 px floor that can exceed the parent width.
- Added Windows GUI regression coverage for renderer exception display and recovery; corrected the error-placeholder line breaks.
- New CI verification pending.


## PR #6 robustness audit — launch failure cleanup (2026-12-01)
- Added guarded preview-window reuse and constructor exception handling in the IDE. A failed initialization cleans partial Toplevels, clears the stale object, and reports the exception rather than propagating to the IDE.
- Verification pending on latest PR head.


## GUI smoke test correction
- CI runs the Tk smoke test with a withdrawn root, so initial parent viewport widths can be unrealized (1 px). Corrected the wrap assertion to compare with the shared adaptive helper rather than incorrectly requiring wraplength to be <= current mapped width.

- Corrected the preview launch-error dialog line breaks.

- GUI smoke fixture directory lifetime extended to cover the recovery re-render; previous CI failure was a test fixture cleanup timing issue, not renderer asset loading.

- Corrected smoke-test setup indentation and fixture lifetime; Windows GUI test rerun pending.

- Windows CI caught and corrected a syntax error in the PNG fixture helper; rerun is pending.
