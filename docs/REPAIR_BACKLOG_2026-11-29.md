# Repair Backlog — Audit Follow-up (2026-11-29)

See [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md) for source-reviewed findings.

## Current verification update

- **P0-1 completed/verified:** Source selection includes eligible `.github/workflows/*.yml|yaml` files while excluding hidden files elsewhere and generated/credential paths. Tests cover inclusion/exclusion.
- **P0-2 completed/verified:** Suspicious filenames such as `TokenManager.swift` are included with a review warning; known credential files are excluded. Tests cover this.
- **P0-3 implemented/verified by code review and unit test:** Log/artifact downloads use an HTTPS-only redirect handler that strips Authorization on redirect. Live-network behavior remains unverified.
- **P0-4 implemented/CI verified:** Unsigned `device_ipa` request, Xcode device build, IPA packaging/validation, metadata and upload are implemented. Actual caller-repository builds and device installation are unverified; unsigned IPA is not installable on a normal device.
- **P0-5 pending:** Windows GUI/runtime validation requires a real Windows desktop session; the EXE CI smoke test only checks process liveness.
- **P1-2 completed/CI verified:** Bounded binary asset submission and Base64 blob upload are implemented and tested (historical CI #428).
- **P1-3 completed/CI verified:** Artifact download streams in 1 MiB chunks, enforces a 500 MB default limit, writes to a temporary file and atomically moves on completion.
- **P1-4 completed/CI verified:** UI prompts before replacing an existing artifact file; client refuses existing destination by default.
- **Sync preview implemented, read-only:** additions, updates and conservative deletion candidates are displayed. No deletion commit or remote deletion action exists.
- **Audit repairs in verification:** safe relative API endpoint validation, ambiguous ZIP basename rejection, additional Swift runtime-path inventory, and LSP status dialog newline fix. Windows Probe #17's unit-test step passed; Windows EXE Build #49 passed packaging smoke. Builder CI #569 completed successfully and verifies the full repair set.

## Priority 0 — Security and core submission/build path

- [x] **P0-1: Hidden workflow files in source submission.** Required workflow files are included safely while generated/secret paths remain excluded.
- [x] **P0-2: Sensitive-looking filenames silently omitted.** False positives are handled through review warnings; known credential files remain excluded.
- [x] **P0-3: Redirect/authentication handling during downloads.** HTTPS-only redirects and Authorization stripping; unit test covers behavior.
- [x] **P0-4: Unsigned device IPA target.** Request contract, generic device build, packaging, path validation, checksum, metadata and upload.
- [ ] **P0-5: Windows runtime is unverified.** Validate GUI/editor, credentials, source submission, dispatch, polling, logs and artifacts in a real Windows desktop environment.
- [x] **P0-6 (audit): GitHub API bearer token must never be sent to caller-provided arbitrary URLs.** Client now restricts API requests to safe relative paths; regression tests are committed. Builder CI #569 fully passed.

## Priority 1 — Source synchronization and UI responsiveness

- [ ] **P1-1: Deletion sync is not implemented.** Read-only preview is implemented. Add a separate deletion commit path only after preview, complete candidate review, explicit confirmation, and path protections; never auto-delete.
- [x] **P1-2: Binary assets are submitted.** Bounded allowlisted binary assets are supported (1 MB per file / 10 MB total default) with tests and explicit preview labels.
- [x] **P1-3: Artifact download size and memory handling.** Stream, size cap, temporary file, atomic replacement; regression tests.
- [x] **P1-4: Same-named artifact downloads can overwrite.** Explicit overwrite confirmation and refusal by default.
- [ ] **P1-5 (audit): GitHub network operations block Tkinter.** Connect/submit/dispatch/status/artifact/download/inspection are worker-based. Remaining: detailed progress, cancellation and stale-callback safeguards.

## Priority 2 — Reproducibility, reviewability, maintenance, and quality

- [ ] **P2-1: Builder workflow references latest main.** Pin reusable workflow/tool versions or define a release/update policy.
- [ ] **P2-2: Runner and job timeout policy.** Review runner selection and add/document reasonable timeout values.
- [ ] **P2-3: Large monolithic `main.py`.** Refactor gradually into UI and orchestration modules, preserving behavior with tests.
- [ ] **P2-4: Build request execution duplicates logic.** Consolidate inspect/simulator/device request flow after contract review.
- [ ] **P2-5: Builder version string duplicated.** Establish one version source.
- [ ] **P2-6: UI paths have limited test coverage.** Add UI orchestration/helper tests; manual Windows GUI checks remain necessary.
- [x] **P2-7 (audit): Workflow-file review visibility.** The project tree now exposes only `.github/workflows` and direct YAML workflow files; submission review labels them `WORKFLOW CONFIG` and warns that they control Actions execution. Regression tests cover tree filtering and warnings; CI verified in Builder CI #569.
- [x] **P2-8: LSP client concurrency robustness.** Request-ID allocation and stdin writes are serialized; reader error delivery is nonblocking; a 40-concurrent-request uniqueness regression test was added. Builder CI #697 passed these tests. Subprocess lifecycle and async IDE integration remain pending.
- [ ] **P2-9: Artifact ZIP manifest matching ambiguity.** Fixed by requiring a unique basename match; duplicate matches are unverified with warning. CI tests passed in Builder CI #536's unit-test step; full run was cancelled during later build stages.
- [x] **P2-10: Documentation entry point.** Added `docs/README.md`; status drift updates underway.

## Suggested implementation sequence

1. Verify latest audit-repair CI and EXE build.
2. Continue SourceKit-LSP diagnosis with the complete runtime path inventory; keep local fallback.
3. Address P1 UI responsiveness with worker-thread orchestration.
4. Improve workflow-file review visibility.
5. Add versioned/pinned reusable workflow strategy.
6. Perform practical Windows GUI validation when available.
7. Refactor UI and request runner incrementally after behavior is covered by tests.
8. Keep docs updated with commits, CI URLs/conclusions, and runtime limitations.

## Out of scope

- Signing, Apple Developer certificates, provisioning profiles, signed export, or enabling physical-device installation.
- Replacing Apple's Xcode/Swift toolchain.
- Claiming direct installability of an unsigned IPA.

## Completion evidence

For each repair, record the implementation commit, relevant tests/results, CI run URL/conclusion, and runtime verification status/limitations. Do not mark queued, cancelled, or superseded CI as passing.


## Latest SourceKit-LSP evidence

Probe #17: installation/tool discovery and probe tests passed; actual typecheck and completion still failed with standard-library loading. Runtime inventory found `swiftCore.dll` but no `Swift.swiftmodule` in checked import locations. See the run and diagnostic artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46264226283 . This is a confirmed failure of the current installed toolchain configuration, not proof about every possible Swift Windows distribution.

- [x] **P2-11: Artifact ZIP drive-letter path handling.** Inspector now rejects drive-prefixed paths, colon-containing path components (Windows ADS-like names), and malformed components; regression tests added. CI pending.


## Verified follow-up (2026-11-30)
- Builder CI #703 passed: Python tests, sample compile, Simulator build/package, unsigned generic-device IPA build/package, reusable integration, and uploads. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328163902
- Windows Executable Build #132 passed: Mirror GUI smoke, PyInstaller package, process-liveness smoke, and EXE artifact upload. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328163874
- SourceKit-LSP Windows Probe #18 did not solve standard-library loading; the Windows toolchain layout remains a blocker for actual LSP completions. Probe #19 is underway.
- SwiftUI Mirror RGB parsing/clamping fix is verified by Builder CI #703. Expanded static member completion passed Python unit tests in Builder CI #706 (178 total); Windows EXE Build #135 passed the GUI smoke and package/liveness/artifact steps. Full Builder CI #706 remains in progress.


## Latest verified state — 2026-11-30
- Builder CI #706 fully passed (178 unit tests, reusable integration, Simulator and unsigned device build/package/upload): https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328836767
- Windows EXE Build #135 fully passed: GUI smoke, packaging, launch liveness, upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328836738
- SourceKit-LSP Probe #19 failed with missing/undiscoverable Windows target standard-library modules; report uploaded: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328766686
- Container background rendering added at SHA db211a3e; Windows Build #139 fully passed, Builder CI #710's 179 unit tests and reusable integration passed, and the full Apple build pipeline is still running.

- Container frame/padding implementation batch added after #710; CI validation pending.

- Windows EXE Build #141 failed GUI smoke after container sizing/padding was added: ZStack branch did not initialize `pack_anchor` before the shared pack call. Fixed by assigning the ZStack alignment anchor to `pack_anchor` at SHA 410e6286; verification is pending.

- Windows GUI smoke #143 reached the container sizing checks and failed because Tk reports uniform `padx` as scalar `10`, while the test expected `(10, 10)`. The renderer padding value itself was correct; test assertion is corrected to scalar 10 in the next commit.

- Corrected padding assertion (#144): Windows GUI smoke passed, validating container backgrounds, dimensions, flexible width, and padding. Builder CI #715 Python unit tests passed (180 tests); the full Apple build pipeline is still in progress. Windows EXE packaging/liveness/artifact steps remain in progress.

- Container frame dimensions, flexible width, and padding verified in Builder CI #715 and Windows EXE Build #144.
- Container foreground inheritance and ScrollView background tint are the next implementation batch; pending validation.

- Container foreground inheritance and ScrollView background tint verified in Builder CI #716 / Windows Build #145.
- Container font/fontWeight inheritance added; pending validation.

- Container font/fontWeight inheritance verified by Builder CI #717 and Windows Build #146.
- Static opacity blending is the next planned Mirror improvement; not yet implemented.

- Opacity batch initial CI #718 failed due a missing colon in a newly added test; Windows #147 also failed because the smoke script imported that test module. The syntax was corrected at SHA 01df2bde. A follow-up fix corrected expected 50% RGB blend rounding (`#ECA5A5`) and the fallback import list at SHA 16435223. Builder CI #720 / Windows Build #149 are pending.

- Opacity batch correction at SHA 16435223: Builder CI #720 Python tests passed (182 tests); Windows EXE Build #149 passed GUI smoke, standalone EXE build, launch smoke, and upload. Full Builder CI Apple build pipeline remains in progress.

- Static opacity blend verified by Builder CI #720 and Windows Build #149.
- Named and RGB Color views added; pending tests/GUI validation.

- Color-view batch at SHA 1d080509: Builder CI #721 Python tests passed (184 tests); Windows GUI smoke passed named Color.blue and RGB Color view rendering. Windows EXE packaging/liveness/artifact steps and full Apple build pipeline are still in progress.

- Static Color view support verified in Builder CI #721 and Windows Build #150.
- Text lineLimit truncation approximation added; pending CI and GUI smoke.

- Builder CI #722 initial unit-test job failed because the new lineLimit helper test omitted a colon and checked escaped backslash-n instead of a newline. Corrected at SHA ca69b99c; Builder CI #723 / Windows Build #152 are pending.

- Corrected lineLimit batch at SHA ca69b99c: Builder CI #723 Python tests passed (186 tests); Windows EXE Build #152 passed GUI smoke, PyInstaller, launch smoke, and upload. Builder CI #723 Apple Simulator/device pipeline remains in progress.

- Text lineLimit approximation verified by Builder CI #723 and Windows Build #152.
- Image symbol-name placeholder labels added; pending validation.

- Image symbol-name placeholder batch at SHA f6bf9ac4: Builder CI #724 Python tests passed (186 tests); Windows EXE Build #153 passed GUI smoke, PyInstaller build, launch smoke, and artifact upload. Builder CI #724 Simulator/device pipeline is still in progress.

- Static Image symbol placeholders verified by Builder CI #724 tests and Windows Build #153.
- Property-wrapper completion candidates and @ trigger added; pending validation.

- Property-wrapper completion batch at SHA 21c3ca99: Builder CI #725 fully passed (187 unit tests, reusable integration, Swift sample, Simulator build/package, unsigned device IPA build/package/upload); Windows EXE Build #154 fully passed (GUI smoke, packaging, launch, upload). SourceKit-LSP Probe #20 is still installing Swift toolchain and has no result yet.

- SourceKit-LSP Windows Probe #20 failed again: WinGet toolchain installed, probe tests passed, LSP initialize succeeded, but Swift stdlib typecheck failed (`unable to load standard library for target x86_64-unknown-windows-msvc`), completion failed with `Loading the standard library failed`, and returned 0 items. Inventory still found only PackageDescription/CompilerPluginSupport/PackagePlugin modules and swiftCore runtime DLLs; no standard-library module interface for the Windows target. Diagnostic artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46331951304/artifacts/15338262548 .


## SourceKit-LSP environment remediation attempt (2026-11-30)
- [ ] Install/verify official Windows prerequisites in Probe workflow (VS 2022 MSVC x64 and Windows SDK); verify if missing prerequisite setup changes standard-library load result.
- [x] Probe diagnostics: replace unsupported `swiftc -print-resource-dir` with help output and explicit standard-library candidate paths.
- [ ] Re-run Probe and inspect typecheck + completion; if module files remain absent after prerequisites, treat as Swift toolchain packaging issue and investigate an alternate toolchain build rather than adding guessed paths.


- Probe #21 prerequisite installation failed with VS installer exit code 87. The winget command has been corrected to the official Swift.org form; validate next run.


## SourceKit-LSP probe #22 — 2026-11-30
- Visual Studio prerequisite installation, Swift 6.4.3 installation, tool discovery, and probe unit tests all passed. Actual compiler typecheck and LSP completion still failed: the diagnostic report showed no Windows Swift standard-library module interface in compiler resource/import paths, typecheck exit code 1, and 0 completion items.
- Probe #22 artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46333352391/artifacts/15338698787
- Official Windows Swift installation guidance lists Windows SDK 10.0.22621, MSVC x64/x86, and ARM64 components. The workflow's prerequisite list is being aligned with that guidance.
- The diagnostic inventory is being expanded to check versioned Windows platform SDK paths in addition to compiler/runtime paths. This is a verification step, not an assumption that SDK placement fixes the compiler.
- SourceKit-LSP remains disabled in editor completion. Static completion stays as fallback until a real, nonempty LSP completion response is confirmed.


### SourceKit-LSP probe false-failure and diagnostic repair (2026-11-30; pending CI)
- [x] Separate clean Swift typecheck file from incomplete completion snippet so the deliberate `pri` prefix does not invalidate typecheck.
- [x] Add Swift Package workspace and independent package-build diagnostic.
- [x] Prefer SDK version matching installed Toolchain; add deterministic version fallback and report selected SDK.
- [x] Pass SDK through compiler argument, environment, and SwiftPM workspace configuration.
- [x] Capture LSP stderr and server notifications; preserve diagnostics when initialization fails.
- [x] Add regression tests for package/workspace and SDK selection, and notification retention.
- [ ] Inspect CI and Windows Probe rerun before marking remediation verified.
- [ ] Keep LSP disconnected from IDE completion until nonempty useful Swift completions are verified.


### Remediation verification checkpoint (2026-11-30)
- [x] Builder CI #744 passed: 198 unit tests and configured macOS build/package checks. Link: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46338388925
- [x] Correct the false-failure assertion in test_package_workspace_has_separate_valid_build_and_completion_files; the test must compare exact clean-source text, not search for `pri` within `print`.
- [ ] Windows EXE Build #173 completion.
- [ ] SourceKit-LSP Probe #41 prerequisite install, toolchain install, typecheck/package-build/completion results, and diagnostics artifact review.


### SourceKit-LSP Probe #41 follow-up (2026-11-30)
- [x] Inspect completed Probe #41 diagnostic artifact; confirm `--log-level debug` rejected by installed SourceKit-LSP.
- [x] Remove unsupported CLI flag from probe and client process launch.
- [x] Configure probe debug logging via isolated home config, preserving runner/user profile.
- [x] Confirm clean `swiftc` typecheck with selected Windows SDK exits 0.
- [x] Add explicit executable product to generated probe package after manifest evaluation failed.
- [ ] Verify the corrected Probe on Windows: initialize and completion request.
- [ ] Investigate SwiftPM manifest evaluation error if it persists.
- [ ] Expand Swift module inventory paths if needed; do not conclude stdlib is missing because typecheck succeeded.


## 2026-11-30 confirmed Swift runtime PATH issue
- Manual diagnose run #46355991939 and artifact confirmed default PATH lacks Swift runtime DLL directories. Swift EXE compile succeeds; execution fails with `0xC0000135`, then succeeds when runtime/developer bin dirs are added.
- `swift package dump-package` succeeds with expanded PATH and fails when only TEMP/TMP or HOME/USERPROFILE are changed.
- SourceKit-LSP Windows workflow repair committed on `feature/swiftui-mirror-preview`: export discovered Swift Runtimes and Windows platform developer XCTest/Testing bin directories via GITHUB_PATH. CI verification pending.
