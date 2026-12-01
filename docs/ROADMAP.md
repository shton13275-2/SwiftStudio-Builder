# Roadmap

Read [PROJECT_STATUS.md](PROJECT_STATUS.md) and [AI_HANDOFF.md](AI_HANDOFF.md) for current context. This roadmap is historical milestone status plus current open work.

## v0.1 — Actions scaffold (completed)
- [x] Repository, project direction, README, macOS Actions workflow, Builder entry point, config validation, reporting.

## v0.2 — Swift project inspection (completed)
- [x] Detect Swift files/packages/Xcode containers, JSON report, tests and CI.

## v0.3 — Swift compile experiment (completed)
- [x] Compile controlled Swift sample on macOS, capture diagnostics and structured report, tests/CI.

## v0.4 — iOS Simulator build prototype (completed)
- [x] Build minimal SwiftUI sample for generic iOS Simulator with signing disabled, validate app bundle, CI.

## v0.5 — Packaging and artifacts (completed)
- [x] Simulator app ZIP, safe paths, manifest/SHA-256, upload and CI verification.

## v0.6 — Reusable Builder request/result interface (completed)
- [x] Versioned request/result schemas, path validation, structured result, reusable workflow and CI.

## v0.7 — Caller-project Simulator builds (completed)
- [x] Workspace/project discovery, scheme selection, generic Simulator build, app validation, ZIP/manifest/report/log upload.

## v0.8 — Cloud build trigger and IDE handoff (implemented; live caller validation pending)
- [x] Caller workflow template, request ID/project path/scheme/target inputs.
- [x] GitHub client: repository/branch, source commit, dispatch, run/job/artifact APIs, logs and download.
- [x] Windows UI: connect repository/branch, review and confirm source commit, confirm dispatch.
- [x] Manual status, jobs/steps, logs/diagnostics, artifact selection/download/inspection.
- [x] Auto Track background polling.
- [ ] Live dispatch/build against a separate caller repository with a real token.
- [ ] Full interactive Windows runtime validation.

## SwiftUI Mirror Preview fidelity

### Batch 1 — Static shapes (merged 2026-12-01)
- [x] Parse common static shapes and Divider.
- [x] Draw shapes using Tk Canvas and preserve explicit dimensions.
- [x] Static fill/stroke, background color, and opacity blending.
- [x] Parser tests and Windows GUI smoke assertions.
- [x] PR #2 merged to main: https://github.com/shton13275-2/SwiftStudio-Builder/pull/2
- [x] Builder CI and Windows EXE build passed for commit f47e75b before merge.

### Batch 2 — Overlay and clipping (merged 2026-12-01)
- [x] Parse static overlay closures and common alignment values.
- [x] Render overlay widgets as aligned layers in the Tk approximation.
- [x] Parse basic clipShape shape expressions and report the pixel-clipping limitation explicitly.
- [x] Add parser and Windows GUI smoke assertions.
- [x] Builder CI #46574237175 passed (unit tests, sample builds, reusable Simulator build, unsigned IPA validation).
- [x] Windows Executable Build #46574237193 passed, including the overlay GUI smoke, EXE packaging, and startup smoke.
- [x] PR #3 merged into main (merge commit `8969cd51ae862c2bbc2c0d184e516b1fd462d7ca`).

### Batch 3 — Images and system-symbol stand-ins (merged 2026-12-01)
- [x] Parse static `Image("asset-name")` and `Image(systemName: "...")` requests.
- [x] Render common symbol names with portable Unicode approximations and generic fallback glyph.
- [x] Keep asset images as named placeholders; do not load files in this batch.
- [x] Add parser/helper regression tests.
- [x] Verify Builder CI and Windows GUI smoke before merge (both passed on PR #4 head).

### Remaining fidelity priorities
- [ ] Actual asset loading and image sizing.
- [ ] Preview device dimensions and Safe Area.
- [ ] Spacer/layout behavior and alignment refinement.
- [ ] Keep approximation boundaries and unsupported-syntax diagnostics explicit.

## Windows IDE prototype and standalone EXE (implemented; interactive validation pending)
- [x] Tkinter editor, starter project, tree, tabs, save/dirty prompts, line numbers, basic highlighting.
- [x] GitHub workflow integration and artifact UI.
- [x] Standalone PyInstaller EXE; Windows Actions process-liveness smoke test.
- [x] Read-only Sync Preview (adds/updates/deletion candidates; async remote tree).
- [x] Bounded binary source submission with explicit preview/confirmation.
- [x] Static fallback completion popup.
- [ ] Validate interactive GUI and GitHub operations on a real Windows desktop.
- [ ] GitHub Connect verification/branch listing, source commit, dispatch, Check Build status/job/artifact listing, and artifact download/inspection are now worker-based. Detailed progress and cancellation UI remain future work.
- [x] Restricted `.github/workflows` tree visibility and prominent workflow-config warnings in submission review (CI verified in #569).
- [ ] Gradually refactor large `main.py` into maintainable modules.

## v0.9 — Unsigned generic-device IPA (completed for bundled sample; caller projects pending)
- [x] Request target, generic iOS-device Xcode build with signing disabled.
- [x] Package app into `Payload/<App>.app`, validate ZIP paths/integrity/metadata and SHA-256.
- [x] CI sample build and upload of IPA, manifest, validation report, and build log (Run #400).
- [x] UI target selection for Simulator vs unsigned Device IPA (Run #407).
- [x] Artifact ZIP inspection and metadata/checksum display tests (Run #413).
- [ ] Live caller-repository build validation.
- Signing, provisioning, physical-device installation and signed export are out of scope.

## Source synchronization (preview only)
- [x] Remote Git tree listing with truncated-tree fail-closed behavior.
- [x] Addition/update/deletion-candidate helper and tests.
- [x] GUI preview with separate tabs, asynchronous tree retrieval, local-excluded-file protection.
- [ ] Implement remote deletions only as a separate reviewed/confirmed commit operation.
- [ ] Live repository validation.

## Swift editor intelligence
- [x] Static local fallback candidates and prefix filtering.
- [x] Popup manual/automatic trigger, keyboard selection, insertion and dismissal.
- [x] SourceKit-LSP discovery button.
- [x] JSON-RPC client transport groundwork and unit tests.
- [ ] Successful Windows standard-library typecheck and nonempty LSP completion.
- [ ] Thread-safe client lifecycle tests and asynchronous Tk integration after feasibility passes.
- [ ] Verify generated Xcode/SwiftUI context support; keep static fallback.
- [ ] Interactive Windows validation.

## Reproducibility and maintenance
- [ ] Pin reusable workflow/tool revisions or define a release-based update policy.
- [ ] Add explicit workflow job timeouts and review runner strategy.
- [ ] Centralize Builder version metadata.
- [ ] Add tests for UI orchestration and network-worker state.
- [ ] Review/resolve audit items in [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md).

## Completion rule

A milestone is complete only after implementation, tests, documentation, and relevant CI/runtime evidence. A green run proves only the steps actually executed; queued, cancelled or superseded runs are not passes.

## Audit documents

- [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md)
- [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md)
- [Documentation index](README.md)

## Completion stage tracking (2026-12-01)
- C9 automated acceptance: completed. Windows GUI mock E2E 10/10 and the live Windows SourceKit-LSP probe passed. Interactive validation on the user's own Windows desktop remains separate.
- C10 automated acceptance: completed. See [C10 Performance & Stability](C10_PERFORMANCE_STABILITY.md) for the implementation, metrics, CI evidence, and limitations.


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


## C9 Windows runner installer fallback (2026-12-01)
- Run #46563831100 verified the preinstalled MSVC and Windows SDK checks but failed because `winget` was not available; Swift installation and all probe steps after it were skipped.
- Commit `86e284b` changes the workflow to download the official Swift 6.4.3 x64 Windows installer, verify its SHA-256, and run it quietly without relying on WinGet.
- The fallback awaits a new Actions run. C9 remains in progress until successful standard-library typecheck and nonempty live SourceKit-LSP completion are recorded. C10 remains blocked.


## C9 completion evidence (2026-12-01)
- **Passed:** SourceKit-LSP Windows Probe Run #119: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46564578830
- Official Swift 6.4.3 installer SHA-256 verified and installed successfully; Swift and SourceKit-LSP found; Swift Windows SDK detected and exported as SDKROOT.
- Probe unit tests 4/4 passed; Windows standard-library `swiftc -typecheck` exit code 0; live SourceKit-LSP completion request succeeded with 200 items.
- Previously recorded Windows GUI mock E2E: 10/10 passed. C9 automated acceptance criteria are met. Interactive GUI validation on a real Windows desktop remains outstanding as a separate limitation.
- C10 is unblocked; it has not been started.



## C10 — Performance & Stability (2026-12-01)
- **Automated acceptance completed.** Detailed evidence and limitations: [C10 Performance & Stability](C10_PERFORMANCE_STABILITY.md).
- Added bounded per-stage latency metrics with median/P95/min/max, a Completion Metrics view and JSON export, and a generation gate to reject stale scheduled completion callbacks.
- Hardened SourceKit-LSP transport with serialized writes, synchronized request IDs, cancellation notification, timeout cleanup/recovery, server-error handling, and separate request/normalization timing.
- Windows Probe Run #123 passed 21 tests, standard-library typecheck, raw SourceKit-LSP completion (200 items), and three consecutive production-client completion requests (200 candidates each).
- Client timing from that single Windows Server 2022 run: completion request median 47.100 ms / P95 766.437 ms; response normalization median 0.018 ms / P95 0.023 ms. The small sample and cold first request mean these are observations, not a stable baseline.
- Builder CI Run #123 and Windows Executable Build Run #123 passed. The EXE result is an 8-second process-liveness smoke test, not interactive GUI validation.
- The editor still uses static fallback completion; SourceKit-LSP transport is exercised by a separate live Windows probe and is not connected to interactive editor completion. Real desktop validation remains outstanding.
- No strict timing CI threshold until comparable repeated measurements establish reproducible baselines.
- C10 is the final planned evolution stage. After C10, maintenance and practical improvements only; no C11+ stage is planned.


## SwiftUI Mirror Preview fidelity follow-up
- [x] Static shape node parsing for Rectangle, RoundedRectangle, Circle, Capsule, Ellipse and Divider.
- [x] Static fill/stroke color capture and Tk Canvas drawing.
- [x] Windows GUI smoke test coverage added.
- [ ] Validate branch CI before merging.
- [ ] Interactive Windows desktop validation remains pending.

## SwiftUI Mirror Preview (2026-12-01)
- [x] Static parser/model and regression tests for the supported SwiftUI subset.
- [x] Tkinter renderer, light/dark theme toggle, diagnostics and approximate device canvas.
- [x] IDE toolbar integration for the active Swift tab, 600 ms debounced editor refresh and tab-switch refresh.
- [x] Windows GUI smoke test added to the Windows executable workflow (CI verification pending).
- [ ] Verify the new Builder CI and Windows GUI smoke run on the integration branch.
- [ ] Interactive validation on the user's Windows desktop when available.
- Scope: no Swift execution; unsupported/dynamic syntax is not rendered faithfully. This is a local approximation, not Apple's SwiftUI runtime.


### Batch 4 — Local image asset loading (in progress)
- [x] Resolve named image files in the Swift source directory and common resource directories, plus `.xcassets` image-set `Contents.json` entries.
- [x] Load supported local PNG/GIF/PPM/PGM images into Tk preview widgets; keep named placeholder for missing/unsupported assets.
- [x] Bound large image display using integer subsampling; do not upscale.
- [x] Reject path-like asset names and ensure resolved image paths stay within project directory.
- [x] Add helper tests and Windows GUI smoke fixture that verifies actual PNG loading.
- [ ] Run Builder CI and Windows Executable Build; review failures and merge only after both pass.
- Limitations: no JPEG/WebP in this batch, no precise SwiftUI image resizing/aspect mode, and no dynamic image expression execution.

### Batch 4 CI fixture correction
- The first Windows GUI smoke attempt failed because the test fixture incorrectly called `PhotoImage.save()`. Fixture generation now writes a small valid PNG byte payload directly. CI verification is pending; keep the merge gate requiring both Builder CI and Windows Executable Build to pass.

### Second Stage 4 smoke-fixture correction (2026-12-01)
- The previous correction did not replace the fixture lines; CI log confirmed `PhotoImage.save()` was still called. This has now been corrected directly: the GUI smoke test builds a valid 1×1 RGBA PNG using standard-library `struct` and `zlib`, then writes it as bytes. Verify the new CI run before claiming Stage 4 passes.


### Stage 4 smoke-test follow-up (2026-12-01)
- Latest Windows GUI smoke run failed because PNG fixture byte literals were double-escaped and wrote text instead of binary PNG bytes. Corrected the fixture source to use normal Python byte escapes in commit `ef29870`; rerun CI before declaring Stage 4 verified.


### Stage 5.3 — Spacer and layout-axis behavior (implemented; CI pending)
- [x] Preview root fills the selected device content viewport.
- [x] Static Spacer expands on its parent stack's main axis (VStack vertical; HStack horizontal).
- [x] Windows GUI smoke assertions for both axis directions.
- [ ] Verify Builder CI and Windows EXE GUI smoke on PR head.
- Limitations: Tk pack expansion is an approximation; SwiftUI's proposal/response layout algorithm is not replicated.


### Stage 5.4 — Stack alignment verification (implemented; CI pending)
- [x] GUI fixture verifies VStack trailing alignment.
- [x] GUI fixture verifies HStack bottom alignment.
- [ ] CI confirms GUI assertions on Windows.
- Limitation: alignment guides and custom alignment IDs are not modeled.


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


## SwiftUI Mirror Preview follow-up (PR #6)
- Stage 5.1–5.4, adaptive text wrapping, and Dynamic Island silhouette refinement are implemented; automated CI passed on `6c8cea5`.
- Fixed direct-import fallback helper import after reviewing portability path.
- Manual Windows visual confirmation remains; next practical fidelity candidate is frame sizing/constraints, not a new C-stage milestone.


### PR #6 follow-up quality audit (2026-12-01)
- [x] Unify renderer adaptive wrapping with the tested helper
- [x] Avoid wraplength exceeding narrow container width
- [x] GUI smoke covers render exception placeholder and recovery
- [ ] Verify latest CI and manual Windows behavior
