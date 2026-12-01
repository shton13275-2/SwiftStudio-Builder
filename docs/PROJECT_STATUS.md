# Project Status and Goal

Last updated: 2026-12-01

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

## Current implementation

- Tkinter IDE: project creation/opening, tree, tabs, saving, unsaved prompts, line numbers, basic syntax highlighting.
- GitHub integration: repository/branch selection, source review and confirmed commits, confirmed cloud dispatch, manual run/job status, selected job logs/diagnostic extraction, artifact list/download/inspection.
- Auto Track: background polling for a dispatched run.
- Sync Preview: read-only additions, updates, and conservative deletion candidates; remote deletion/commit action does not exist.
- Submission: allowlisted text and bounded binary assets, generated/credential filters, review warnings and explicit confirmation.
- Completion: SourceKit-LSP async integration, static fallback, candidate normalization/ranking and popup UX. C0–C8 verified; C9 Live Windows Editor E2E validation partial (10 Windows GUI runner checks passed; real SourceKit-LSP unavailable). Live Windows desktop interaction remains unverified.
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
- SourceKit-LSP completion has verified nonempty project-local results in Probe #92; editor integration remains unverified/not implemented.
- Full UI responsive behavior during slow network requests.
- Signed/device installation; this is intentionally excluded.

## Swift completion C6 — verified
- Windows SourceKit-LSP Probe #107 passed the 15-context synthetic corpus. Builder CI #823 and Windows Executable Build #251 passed on commit `29818bb9`.
- SwiftUI module completion is not in this Windows corpus; these fixture results do not establish general real-project semantic accuracy or live desktop validation.

## Accelerated development workflow

- Added [Accelerated Development](ACCELERATED_DEVELOPMENT.md) policy: batch coherent changes, use tiered verification, parallelize independent work, and prioritize release scope.
- Builder CI now skips docs-only push changes and runs Python unit tests in a separate parallel job; full build/package job has a 45-minute timeout. Manual dispatch remains available. These workflow changes are pending CI validation.

## Open priorities

1. Verify latest Builder CI for accelerated-development changes and the current SwiftUI Mirror batch.
2. Verify latest Windows EXE build and flexible-frame GUI smoke.
3. Swift completion: C6 is verified; C7 context-aware ranking is implemented and CI validation is in progress. The Windows probe checks a synthetic package; live desktop LSP completion remains unverified.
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


## SwiftUI Mirror live preview (feature branch)
- Branch `feature/swiftui-mirror-preview` now contains parser, Tk renderer/window, toolbar integration, and 600 ms debounced editor refresh.
- Expanded parser tests (Lazy stacks, Form/Group, ScrollView axis, text alignment/lineLimit) and full Builder CI #640 passed, including unsigned Simulator app and generic-device IPA build/package/upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46322326404.
- Windows EXE Build #77 passed GUI smoke, PyInstaller build, executable liveness smoke, and artifact upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46322326347.
- Mirror supports VStack/HStack alignment, ZStack alignment with approximate overlay geometry, Lazy stacks, axis-aware ScrollView with Tk Canvas scrollbars, Form/Group, static Button label closures, semantic fonts, frame width/height and frame alignment, spacing, basic colors, Color.clear fallback and text alignment parsing.
- Windows EXE Build #109 passed alignment GUI smoke, standalone packaging, process launch smoke and artifact upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46324643895.
- Builder CI #678 passed unit tests, generated IDE template, integration contract checks, Swift sample, Simulator build/package, unsigned generic-device IPA build/package and uploads: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46324643932.
- Alignment smoke checks cover VStack leading, HStack bottom, ZStack top-leading and frame trailing. Earlier smoke failures were corrected and the final run passed.
- Remaining limitations: no true SwiftUI runtime, no Swift code/actions execution, dynamic/custom views unsupported, lineLimit not rendered as actual truncation, ZStack sizes remain Tk approximations.
- Preview is approximate, not Apple SwiftUI runtime. No Swift code/actions/closures are executed. Remote Simulator validation remains separate and is not run on every edit.


## SwiftUI Mirror batch update (2026-11-30)
- Parser recognizes static fontWeight.
- Preview renderer approximates flexible frame expansion for maxWidth/maxHeight: .infinity and edge-specific padding.
- GUI smoke includes flexible-width text and font weight.
- CI runs for this code batch are pending; no pass is claimed until the results are inspected.


## Accelerated batch verification — 2026-11-30
- Python unit-test job for code SHA c1cb6d2e passed (Builder CI #695).
- Windows GUI smoke test passed, including flexible width and bold fontWeight; standalone EXE build, 8-second launch smoke, and artifact upload passed (Windows Build #124).
- Builder full experiments and reusable Simulator integration were still in progress at documentation update time. Do not claim full Builder CI success yet.


## SourceKit-LSP probe update (2026-11-30)
- SourceKit-LSP Windows Probe #18 successfully installed and located Swift 6.4.3 tools, and probe unit tests passed.
- Actual standard-library typecheck and completion failed: Windows target standard-library module could not be loaded. Diagnostics showed runtime DLLs, but no standard-library `Swift.swiftmodule` at checked import paths. LSP initialize advertised capabilities successfully, but completion returned error `Loading the standard library failed`.
- Keep editor completion on the static fallback. Do not integrate LSP results as a reliable completion source until toolchain packaging/import-path issue is resolved and nonempty completion results are verified.
- LSP transport client now protects request ID allocation and stdin writes against concurrent requests and has a 40-request concurrency regression test. Windows EXE Build #126 and Builder CI #697 passed at code SHA 332d8fbd.
- SwiftUI Mirror static RGB color helper and regression tests were added after #697; the latest verification runs are pending and not yet claimed.

- Follow-up: Builder CI #701 exposed an RGB parser ordering bug: named-color substring matching intercepted `red` inside `Color(red:...)`. The RGB parser was moved before named-color lookup at SHA d5682dfb; Builder CI #702 and Windows EXE Build #131 are pending.

- Builder CI #702 also found that negative RGB component values were not accepted by the parser. The regex now supports signed numeric components and clamps values to 0–255 at SHA 8c404b57; Builder CI #703 / Windows EXE Build #132 are pending.


## Verification and static completion batch — 2026-11-30
- Builder CI #703 passed at SHA 8c404b57, including unit tests, Simulator app build/package, unsigned device IPA build/package, reusable request integration and artifact upload.
- Windows EXE Build #132 passed at SHA 8c404b57: Mirror GUI smoke, PyInstaller build, executable launch smoke, and artifact upload.
- Static SwiftUI member completion list was expanded with common modifiers and call syntax such as `padding()`, `frame()`, `foregroundStyle()`, `fontWeight()`, `cornerRadius()`, `onAppear()`, and `sheet()`. Tests are queued in the next CI batch; no pass claimed yet.
- SourceKit-LSP remains blocked on Windows standard-library module loading. Static completion remains fallback and still does not perform type-aware analysis.

- Latest completion batch: Python unit tests in Builder CI #706 passed (178 tests). Windows EXE Build #135 passed GUI smoke, EXE packaging, process launch smoke, and artifact upload. Full Builder CI #706 remains in progress at this note. A popup-width fix for long modifier labels is included at SHA de7b9c5f.
- SourceKit-LSP Windows Probe #19 is still running its WinGet toolchain installation; no new probe result yet.


## Static completion verification and Mirror backgrounds — 2026-11-30
- Builder CI #706 fully passed at SHA de7b9c5f: all 178 Python unit tests, reusable build request integration, Simulator app build/package, unsigned generic-device IPA build/package, and artifact uploads.
- Windows EXE Build #135 passed at SHA de7b9c5f: GUI smoke, standalone package, process-liveness smoke, and EXE upload.
- SourceKit-LSP Windows Probe #19 failed on the real compiler typecheck/completion. `swiftc -print-target-info` reports resource path `usr/lib/swift` and import paths under `usr/lib/swift/windows`, but these target module locations are absent. Inventory found only Package Manifest/Plugin API module files and `swiftCore.dll`; no standard-library Swift module for `x86_64-unknown-windows-msvc`. `swiftc -print-resource-dir` is unsupported by this installer. Probe artifact/logs: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328766686 .
- Mirror container background parsing/rendering and RGB GUI smoke coverage were added in the latest batch (SHA db211a3e). Windows EXE Build #139 passed GUI smoke, packaging, process-liveness smoke, and artifact upload. Builder CI #710 unit tests passed (179 tests) and reusable integration is complete; full Xcode/device build validation is still in progress.

- SwiftUI Mirror container sizing/padding approximation added at the latest batch (renderer, GUI smoke, parser test). CI validation is pending; no pass claim yet.

- Windows EXE Build #141 failed GUI smoke after container sizing/padding was added: ZStack branch did not initialize `pack_anchor` before the shared pack call. Fixed by assigning the ZStack alignment anchor to `pack_anchor` at SHA 410e6286; verification is pending.

- Windows GUI smoke #143 reached the container sizing checks and failed because Tk reports uniform `padx` as scalar `10`, while the test expected `(10, 10)`. The renderer padding value itself was correct; test assertion is corrected to scalar 10 in the next commit.

- Corrected padding assertion (#144): Windows GUI smoke passed, validating container backgrounds, dimensions, flexible width, and padding. Builder CI #715 Python unit tests passed (180 tests); the full Apple build pipeline is still in progress. Windows EXE packaging/liveness/artifact steps remain in progress.


## Container frame/padding batch verified — 2026-11-30
- Builder CI #715 fully passed at SHA b36b5d7f: 180 Python tests, reusable request integration, Swift sample, Simulator app build/package, unsigned generic-device IPA build/package, and uploads.
- Windows EXE Build #144 passed at SHA b36b5d7f: GUI smoke verifies static RGB container backgrounds, explicit stack dimensions, flexible width, and horizontal padding; PyInstaller, executable launch smoke, and artifact upload passed.
- Container foreground inheritance and ScrollView background tint are now being added as the next Mirror batch; CI is pending.


## Foreground and ScrollView batch verified — 2026-11-30
- Builder CI #716 fully passed at SHA 0447b152: 180 Python tests, reusable integration, sample compile, Simulator app/package, unsigned generic-device IPA/package and uploads.
- Windows EXE Build #145 passed at SHA 0447b152: GUI smoke checks container foreground inheritance, ScrollView background tint, container frame/padding, then standalone EXE, launch smoke and upload.
- Container font and fontWeight inheritance are now the next Mirror batch; CI pending.


## Container font inheritance verified — 2026-11-30
- Builder CI #717 fully passed at SHA 6ac6b7b1: 180 unit tests, reusable integration, Swift sample, Simulator build/package, unsigned generic-device IPA build/package, uploads.
- Windows EXE Build #146 fully passed at SHA 6ac6b7b1: GUI smoke verifies inherited container font/fontWeight, container foreground, ScrollView background, frame dimensions/flex/padding, followed by EXE packaging, launch smoke, artifact upload.
- Next Mirror improvement: static opacity rendering approximation; implementation not yet started.

- Opacity batch initial CI #718 failed due a missing colon in a newly added test; Windows #147 also failed because the smoke script imported that test module. The syntax was corrected at SHA 01df2bde. A follow-up fix corrected expected 50% RGB blend rounding (`#ECA5A5`) and the fallback import list at SHA 16435223. Builder CI #720 / Windows Build #149 are pending.

- Opacity batch correction at SHA 16435223: Builder CI #720 Python tests passed (182 tests); Windows EXE Build #149 passed GUI smoke, standalone EXE build, launch smoke, and upload. Full Builder CI Apple build pipeline remains in progress.


## Static Color views — 2026-11-30
- Opacity blending helper and rendering approximation verified by Builder CI #720 and Windows Build #149. Builder CI #720 passed 182 tests and complete unsigned Apple build pipeline; Windows #149 passed GUI smoke, EXE package, launch and upload.
- Named and RGB Color views are now added to Mirror parser/renderer, with tests and GUI smoke pending CI.

- Color-view batch at SHA 1d080509: Builder CI #721 Python tests passed (184 tests); Windows GUI smoke passed named Color.blue and RGB Color view rendering. Windows EXE packaging/liveness/artifact steps and full Apple build pipeline are still in progress.


## Static Color view verification / text truncation batch — 2026-11-30
- Builder CI #721 fully passed at SHA 1d080509: 184 Python tests, reusable request integration, sample compile, Simulator build/package, unsigned device IPA build/package and upload.
- Windows EXE Build #150 fully passed at SHA 1d080509: GUI smoke verifies named and RGB Color views; standalone EXE, launch liveness, and artifact upload passed.
- Static lineLimit approximation is being added; test and GUI validation pending.

- Builder CI #722 initial unit-test job failed because the new lineLimit helper test omitted a colon and checked escaped backslash-n instead of a newline. Corrected at SHA ca69b99c; Builder CI #723 / Windows Build #152 are pending.

- Corrected lineLimit batch at SHA ca69b99c: Builder CI #723 Python tests passed (186 tests); Windows EXE Build #152 passed GUI smoke, PyInstaller, launch smoke, and upload. Builder CI #723 Apple Simulator/device pipeline remains in progress.


## LineLimit and Image placeholder batch — 2026-11-30
- Builder CI #723 fully passed at SHA ca69b99c: 186 tests, reusable request integration, sample compile, Simulator build/package, unsigned device IPA build/package/upload.
- Windows EXE Build #152 fully passed at SHA ca69b99c: GUI lineLimit smoke, EXE package, launch smoke, upload.
- Static Image symbol-name placeholder display is added in the next batch; CI pending.

- Image symbol-name placeholder batch at SHA f6bf9ac4: Builder CI #724 Python tests passed (186 tests); Windows EXE Build #153 passed GUI smoke, PyInstaller build, launch smoke, and artifact upload. Builder CI #724 Simulator/device pipeline is still in progress.


## Property-wrapper completion batch — 2026-11-30
- Static SwiftUI Color view and Text lineLimit batches verified by Builder CI #721/#723 and Windows Build #150/#152.
- Property-wrapper completion candidates (@State, @Binding, @StateObject, @ObservedObject, @Environment, @FocusState, @AppStorage, @Published, @ViewBuilder, etc.) and automatic @ trigger added; CI pending.

- Property-wrapper completion batch at SHA 21c3ca99: Builder CI #725 fully passed (187 unit tests, reusable integration, Swift sample, Simulator build/package, unsigned device IPA build/package/upload); Windows EXE Build #154 fully passed (GUI smoke, packaging, launch, upload). SourceKit-LSP Probe #20 is still installing Swift toolchain and has no result yet.

- SourceKit-LSP Windows Probe #20 failed again: WinGet toolchain installed, probe tests passed, LSP initialize succeeded, but Swift stdlib typecheck failed (`unable to load standard library for target x86_64-unknown-windows-msvc`), completion failed with `Loading the standard library failed`, and returned 0 items. Inventory still found only PackageDescription/CompilerPluginSupport/PackagePlugin modules and swiftCore runtime DLLs; no standard-library module interface for the Windows target. Diagnostic artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46331951304/artifacts/15338262548 .


## SourceKit-LSP remediation experiment (2026-11-30)
- Latest Probe #20 confirmed Swift 6.4.3 installs and LSP initialize succeeds, but compiler typecheck fails because the Windows standard-library module cannot be loaded. Resource inventory showed no standard-library module interface; completion produced 0 items.
- The probe incorrectly called unsupported `swiftc -print-resource-dir`; replaced it with `swiftc -help` and added a flag-support diagnostic. The probe now reports explicit standard-library module candidates.
- CI now provisions/updates the documented Visual Studio 2022 MSVC x64 tools and Windows SDK prerequisites before installing Swift. This is an experiment to eliminate missing prerequisite environment as a cause; it is not yet proven to fix LSP.
- Increased the probe job timeout to allow dependency provisioning. Validation pending.


- Prerequisite setup attempt #21 failed before Swift install: the Visual Studio 2022 winget bootstrapper returned exit code 87. Adjusted the command to match the official Swift.org winget form (component additions only in `--custom`, with `--force`); rerun pending.


## SourceKit-LSP probe #22 — 2026-11-30
- Visual Studio prerequisite installation, Swift 6.4.3 installation, tool discovery, and probe unit tests all passed. Actual compiler typecheck and LSP completion still failed: the diagnostic report showed no Windows Swift standard-library module interface in compiler resource/import paths, typecheck exit code 1, and 0 completion items.
- Probe #22 artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46333352391/artifacts/15338698787
- Official Windows Swift installation guidance lists Windows SDK 10.0.22621, MSVC x64/x86, and ARM64 components. The workflow's prerequisite list is being aligned with that guidance.
- The diagnostic inventory is being expanded to check versioned Windows platform SDK paths in addition to compiler/runtime paths. This is a verification step, not an assumption that SDK placement fixes the compiler.
- SourceKit-LSP remains disabled in editor completion. Static completion stays as fallback until a real, nonempty LSP completion response is confirmed.


## SourceKit-LSP Probe #24 — confirmed SDK discovery gap and correction (2026-11-30)
- Probe #24 completed: VS prerequisites, Swift 6.4.3 install, SourceKit-LSP initialize and unit tests passed; Swift standard-library typecheck and completion still failed.
- Verified installer packaging source for Swift 6.4.3: Windows Swift SDK modules are packaged under `Platforms/Windows.platform/Developer/SDKs/Windows.sdk/usr/lib/swift/windows`, including architecture-specific `Swift.swiftmodule` files. The SDK install location is distinct from the toolchain. Official toolchain layout documentation also describes the platform SDK under `Platforms/Windows.platform`.
- The probe's SDK root discovery had been limited to `Swift/Platforms`, missing the sibling `Programs/Platforms` layout used by per-user installs. Probe now checks both platform root locations, discovers versioned and unversioned Windows.platform SDKs, inventories SDK Swift modules, sets `SDKROOT`, and passes `-sdk` to compiler typecheck when discovered. SourceKit-LSP receives the same SDKROOT environment.
- Added a regression test for SDK discovery in the sibling Platforms directory. New probe validation pending; do not declare LSP fixed until typecheck passes and completion returns nonempty items.
- Probe #24 diagnostics: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46334467891


## SourceKit-LSP probe correction batch (2026-11-30; CI pending)
- Probe now type-checks a clean `print("hi")` source file separately from the incomplete `pri` completion file, eliminating the known false typecheck failure.
- A small Swift Package workspace (`Package.swift`, `Sources/App/main.swift`) is generated for LSP root context; `swift build` is recorded as a separate diagnostic.
- SDK discovery selects an SDK matching the installed toolchain version when possible; otherwise selection is deterministic by numeric version. The selected SDK is recorded and supplied as `-sdk`, `SDKROOT`, and workspace SwiftPM `sdk` configuration; target triple is explicitly configured.
- SourceKit-LSP debug stderr and server log notifications are retained in the diagnostic report. Initialize failures now also produce diagnostics.
- Probe unit tests and client logging tests were added. These code changes are committed but CI and real Windows probe rerun have not yet been verified.
- LSP transport remains unconnected to editor completion; static fallback remains active.


## SourceKit-LSP remediation verification update (2026-11-30)
- Builder CI #744 passed: 198 Python tests and the configured macOS sample, Simulator, generic-device unsigned IPA and reusable build checks: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46338388925
- Builder CI #738 previously failed due a test assertion incorrectly treating `pri` as absent from `print`; the assertion was corrected and #744 passed.
- Windows Executable Build #173 and SourceKit-LSP Windows Probe #41 are still pending/in progress. The Windows probe is currently at prerequisite installation; actual typecheck/build/completion outcome is not yet known.


## SourceKit-LSP Probe #41 diagnosis and correction (2026-11-30)
- Probe #41 completed and failed. Its diagnostics artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46338388869/artifacts/15340324088
- Exact LSP launch failure: SourceKit-LSP 6.4.3 rejected `--log-level debug` as an unknown option. The probe and LSP client now launch without this CLI argument; debug logging is configured through an isolated home `.sourcekit-lsp/config.json` in the probe, following the official configuration approach.
- `swiftc -sdk <detected Windows.sdk> -typecheck TypecheckProbe.swift` returned exit code 0. Standard-library typecheck is therefore successful for the tested source. Module inventory did not find Swift.swiftmodule in the currently inspected paths; further inventory/layout inspection is needed rather than assuming standard library failure.
- `swift build` failed during manifest evaluation (“Missing or empty JSON output from manifest compilation”). The generated package now includes an explicit executable product. Re-run status remains pending.
- Current code correction commits include removal of the unsupported LSP flag and isolated logging configuration. CI verification is pending; editor completion is still not integrated.


## SourceKit-LSP manifest investigation — 2026-11-30
- Probe #54 at SHA a88693c2: standard-library typecheck succeeded; LSP initialize succeeded and completion returned 71 items, but SwiftPM build/dump-package and all three manifest variants failed.
- Verbose manifest compile output showed library search paths for Visual Studio 18 Enterprise and the Windows SDK, but did not reveal a clear underlying linker diagnostic in the artifact. Root cause is still unconfirmed.
- Follow-up workflow commit b024daef initializes MSVC environment with VsDevCmd.bat, exports compiler environment variables, and logs linker/tool/library checks. CI validation is pending.


## Probe #56 — MSVC environment confirmed; manifest diagnostics need deeper capture (2026-11-30)
- Probe #56 at commit `780e5c9f`: Visual Studio 18 Enterprise was detected and `VsDevCmd.bat` initialized; Swift 6.4.3 installed; unit tests passed; compiler typecheck and LSP initialize succeeded; completion returned 71 items.
- SwiftPM `dump-package`, `build`, and all three minimal manifest variants still report `Missing or empty JSON output from manifest compilation`. MSVC environment is now present, but the underlying manifest executable/link/runtime failure is not yet exposed clearly enough to identify root cause.
- Next probe update retains longer subprocess output and extracts concise failure lines from compiler/linker output. Completion items are not yet quality-validated or integrated.


## SourceKit Windows runtime PATH diagnosis (2026-11-30)
- Manual Windows diagnosis run #46355991939 completed successfully and uploaded artifact `swift-manifest-diagnose`: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46355991939
- Confirmed: Swift `hello.exe` compiles, but default-PATH execution exits `0xC0000135`; adding Swift Runtimes/XCTest/Testing bin directories to PATH makes it execute and print `hi`.
- Confirmed: `swift package dump-package` fails under default PATH and with TEMP/TMP or HOME/USERPROFILE changes alone. It succeeds when the Swift runtime and developer library bin directories are added to PATH (B1 and B4).
- Diagnosed blocker: missing Swift runtime/developer DLL search paths in the Windows job environment. SourceKit-LSP completion returned 71 items in the earlier probe, but end-to-end package/typecheck quality remains unverified; do not treat this as editor completion readiness.
- Fix committed to `feature/swiftui-mirror-preview`: the SourceKit-LSP Windows workflow exports discovered Swift Runtimes and Windows platform XCTest/Testing bin directories to PATH for subsequent probe steps. CI verification pending.


## SourceKit-LSP Windows probe update (2026-11-30)
- SourceKit-LSP Windows Probe #60 completed successfully on commit `134eaad97310ea2a82447948c81ea5b127994c99`: Swift 6.4.3 typecheck, SwiftPM build and manifest dump succeeded; LSP initialize succeeded and completion returned 71 items. Run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46356366940
- The diagnostic artifact also records the SourceKit-LSP indexing preparation build ending with exit code 2. This is distinct from the successful standalone SwiftPM build and successful completion request; indexing/project-context completion remains unresolved.
- Completion items were standard-library-oriented (including `print` overloads). Added a probe quality gate requiring an expected `print(` label so empty or unrelated completion results cannot count as a passing completion check.
- Next validation: run SourceKit-LSP Probe and Builder CI on the quality-gate change, then investigate the indexing preparation exit code and add project-local symbol completion coverage before editor integration.


## Code completion capability level (2026-11-30)

**Current assessment: Level 2/5 — completion engine/probe foundations verified; project-aware completion is not yet validated.** This level is a project progress rubric, not a benchmark against commercial IDEs.

Verified evidence:
- Windows SourceKit-LSP Probe #60: Swift 6.4.3 typecheck, SwiftPM build and dump-package, LSP initialize, and completion request succeeded; completion returned 71 candidates. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46356366940
- A quality gate was added requiring a standard-library `print(` completion label and rejecting empty/unrelated completion results. Probe unit tests cover passing, missing expected labels, and empty lists.
- Builder CI #706 passed 178 Python tests plus the reusable integration, Simulator build/package and unsigned-device IPA build/package/upload. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328766686
- Windows EXE Build #135 passed GUI smoke, packaging, process-liveness smoke and artifact upload. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46328766686

Not yet verified / not editor-integrated:
- Completion for project-defined types, functions and members.
- Type-aware filtering, ranking, argument-label quality, and completion in incomplete/error-containing source.
- Interactive typing-time completion UI integration.
- SourceKit-LSP indexing/project-context preparation: diagnostic report records exit code 2 despite standalone SwiftPM build and completion request succeeding.

Current editor behavior remains the static fallback. Do not present the LSP probe as production-ready or Xcode-equivalent. Next milestone is project-local symbol/member completion verification, then resolve indexing preparation, and only after that evaluate integration.

Suggested rubric: Level 1 = static candidate popup; Level 2 = LSP connection and basic candidate retrieval with automated quality gate; Level 3 = verified project-local symbols and member completion; Level 4 = editor-integrated responsive/type-aware completion with error recovery; Level 5 = mature IDE-level breadth and quality, supported by systematic benchmarks. Levels 3–5 are goals, not current capabilities.


## Named AI-executable completion stages (2026-11-30)
- Added [SWIFT_COMPLETION_STAGES.md](SWIFT_COMPLETION_STAGES.md), defining named stages C0–C10, exact invocation phrases, scope/prerequisites, acceptance criteria, verification and stop-at-stage rules.
- Current pointer: **C0 baseline complete/reference; next C1 Project Symbol Completion Verification**. The stage plan itself is documentation; C1 work has not yet started.


## Completion Stage C1 — Project-symbol verification (in progress, 2026-11-30)
- Added a deterministic SwiftPM target fixture with a project-defined type, function, property, and method.
- Completion queries are positioned within valid in-package source tokens; the fixture itself remains valid Swift so the package build gate is preserved.
- Probe report now records standard-library and four project-symbol completion cases with exact normalized label checks.
- Unit tests cover fixture contents/cursor positions, exact expected labels, empty candidate lists, missing symbols, and substring false-positive rejection.
- Verification: latest Windows SourceKit-LSP Probe #73 and Builder CI after commit 93e3d290 are pending; Builder CI #773 and #774 found a stale assertion in an existing workspace test; it was corrected and the redundant old fixture check removed in commit 8ffd2cae. Final code commit 8ffd2cae: Python unit tests in Builder CI #775 passed (204 tests); Windows EXE Build #203 passed GUI smoke, packaging, launch smoke, and upload. Builder CI build/integration jobs and SourceKit-LSP Windows Probe #74 remain in progress; no C1 pass is claimed until the real probe report/artifact is reviewed.


## C1 Probe #74 findings and fixture fix — follow-up pending (2026-11-30)
- Actual report from Probe #74: project function, property, and method exact-label checks passed; type check returned no candidates. Standard-library completion passed with 71 items. SwiftPM build failed because the generated type fixture was invalid Swift: a bare type used as a value (`let probeType = SwiftStudioProbeWidget`). This is a fixture flaw, not evidence that type completion is unsupported.
- Corrected fixture to a valid type annotation and value initialization (`let probeType: SwiftStudioProbeWidget = SwiftStudioProbeWidget()`), with cursor positioned in the type annotation; updated test expectation. Commits: probe `392bde83`, test `0115b228`. Probe #75, Builder CI #776, Windows EXE Build #204 pending. C1 remains incomplete until run #75 artifact and CI are inspected.


## C1 follow-up verification — test offset correction (2026-11-30)
- Builder CI #777 Python test job failed on one assertion: expected type-completion cursor offset 33, actual 32. The fixture change shortened the prefix by one character; this is a stale test expectation, not a runtime completion failure. Other CI jobs (Builder experiments and reusable Simulator build check) passed.
- Corrected expected offset to derive from the updated valid source prefix. Commit `4943af7e`. New runs are pending/in progress; C1 still not complete pending Windows Probe report.


## Completion fixture correction — 2026-11-30
- The probe's completion fixture moved outside SwiftPM's `Sources/App` compilation inputs and now contains intentionally incomplete source prefixes. This separates compiler/build validation from editor completion requests, avoiding a fixture that invalidates the package build merely to request completion.
- Regression tests verify the incomplete fixture content and cursor positions. Latest validation runs are triggered by the code changes; no results claimed until inspected.


## Completion insertion correction — 2026-11-30
- Static completion insertion previously deleted only the prefix before the cursor; text after the cursor within the same identifier could remain, duplicating characters. It now detects and replaces the full identifier token around the cursor. Added unit tests for suffix extraction and `@`-prefixed tokens. Validation is pending.


## Probe #83 diagnostic and fix — 2026-11-30
- SourceKit-LSP initialization succeeded and advertised completion support; standard completion passed (69 items and `print` labels). The project-symbol checks failed because the probe fixture was at the workspace root, outside SwiftPM's target/indexed source set. Reported unresolved project symbols confirm the fixture wasn't indexed as part of the target.
- Moved the fixture into `Sources/App/CompletionProbe.swift` with complete valid source lines, positioning each completion cursor inside the expected identifier prefix. This preserves compilation/indexing while exercising prefix completion. Regression test expectations updated. CI is pending.


## Probe #85 result — type completion context (2026-11-30)
- Probe #85: function, property, and method project completions passed; standard completion passed; type completion returned no items. Unlike #83, the fixture is now in `Sources/App` and indexed, so the remaining failure is isolated to the type query context used by the probe (type annotation prefix).
- Updated the type fixture to query `SwiftStudioProbeW` in expression context (`let probeType = ...`) and updated test cursor-offset expectation. Probe commit `a9a08150`; test commit `ff859ca5`. New CI validation pending. C1 is still not complete.


## SourceKit-LSP C1 verification (2026-11-30)

- Probe #92 passed on commit `2098301ff9e0c28958623bfa758599e7f43a9426`.
- Report confirms `completionDocumentReady=true`, no wait error, and all 8 completion quality checks passed: project type expression, annotation, metatype, cast, function, property, method, and standard-library `print`.
- Windows probe unit tests and real SourceKit-LSP workflow completed successfully. Artifact/report: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46419573702
- Builder CI #795 and Windows Executable Build #223 also passed for commit `2098301f`.
- The readiness wait is verified to work in this run, but does not prove the earlier empty result was exclusively caused by a timing race. Editor completion remains static fallback; LSP integration has not yet been implemented.


## Completion Stage C2 — indexing preparation diagnosis (2026-11-30)
- Re-inspected SourceKit-LSP Probe #60: the indexing-preparation build reported exit code 2, but notifications captured only initial build setup and no compiler/linker error. The cause of that historical failure remains unconfirmed.
- Probe #92 shows the same `--experimental-prepare-for-indexing` target build succeeded (exit code 0; 3.516 seconds), and subsequent indexing command completed (exit 0). Standalone package build, readiness notification and all project completion cases also passed.
- Added probe-report extraction of indexing-preparation command/exit code/duration and a strict pass gate requiring a captured command and zero exit. Added regression tests for success, failure and missing data. Code commit: `2fe77761`; tests commit: `aa0964e2`.
- New validation is queued: SourceKit-LSP Probe #93, Builder CI #796, Windows EXE Build #224. C2 remains in progress pending these results and artifact review.


### C2 diagnostic parser correction (2026-11-30)
- Builder CI #797 found the new exit-code regex was over-escaped and parsed `exitCode` as null; this was a test failure in the newly added diagnostic helper, not the Windows LSP run.
- Corrected the regex in commit `5e6057a5`. Runs SourceKit-LSP Probe #95, Builder CI #798 and Windows EXE Build #226 are pending. C2 remains open until they finish and the probe report is inspected.


## Swift completion stage checkpoint — 2026-11-30 (latest)
- **C0 baseline, C1 project-symbol verification, and C2 indexing/context diagnosis are complete. Next: C3 editor LSP completion integration.**
- Probe #95 succeeded and its diagnostics artifact was inspected: indexing-preparation command captured, exit code 0, duration about 0.815 seconds, status success.
- Builder CI #798 passed (Python unit tests, reusable Simulator build check, Builder experiments). Windows EXE Build #226 passed.
- Verified commit: `5e6057a55142debf8e44e4bd4329ec7876fcc2f5`.
- Evidence links: Probe #95 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421472888 ; Builder CI #798 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421473526 ; Windows EXE #226 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421473178 .
- Historical Probe #60 exit-2 cause is still not proven; C2 acceptance is based on current successful execution and validated diagnostics. Editor completion is still static fallback; SourceKit-LSP has not been connected to the editor.


## C3 incremental implementation — 2026-11-30
Async SourceKit-LSP completion adapter integrated into Tk editor; static fallback retained. New unit tests are not yet run. C3 remains incomplete pending CI and Windows GUI/liveness verification.


## C3 callback failure diagnosis and correction — 2026-11-30
- Builder CI #799 failed `test_mapping_and_callback`. Source inspection confirmed `_valid()` required the stored generation to equal the request generation, but `request()` incremented the generation only in a local variable and never stored it. For a new key, the stored value remained absent, so every first request was rejected as stale before the callback could be delivered.
- Fixed by storing the new generation under the adapter lock before starting the worker thread. Added a regression assertion that the request generation is registered. This addresses the verified root cause; revalidation is pending.


## Completion C3 verification and C4 checkpoint — 2026-12-01
- Commit `b22dcf64b570e3b2a47edecdc2f371856b76aadc`: Builder CI #800 passed (Python tests, reusable Simulator request check, and Builder experiments including Simulator/unsigned IPA package validations); Windows EXE Build #228 passed (GUI smoke, packaging, process launch smoke and artifact upload). The regression test confirms the request generation is registered before worker dispatch.
- C3's asynchronous editor wiring is present in the inspected source: debounced requests, immediate static candidates, async LSP update, stale snapshot guard, cancellation, and Tk polling. CI GUI smoke verifies code paths/GUI startup, but does not establish interactive completion on a desktop with the Windows Swift toolchain; C3 live LSP UI remains an explicit limitation.
- C4 first improvement completed: candidate normalization (blank-label removal, stable case-insensitive deduplication, label fallback for missing insertText, 50-item cap). Builder CI #801 Attempt 3 passed all three jobs (Python tests, reusable Simulator build check, Builder experiments); Windows EXE Build #229 passed GUI smoke, package, liveness smoke, upload. CI links: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46529746751 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46529746763.\n- C4 second improvement underway: stable prefix relevance ranking for LSP candidates; exact-case prefix matches rank before case-insensitive prefix, substring and remaining items. Unit tests cover ranking tiers and stable order.


## Swift completion C4.2 — final verification (2026-12-01)
- C4.1 normalization verified: Builder CI #801 Attempt 3 and Windows EXE Build #229 both passed.
- C4.2 prefix ranking (exact-case prefix, case-insensitive prefix, substring, then other) verified on corrected commit `1033f729cffe993fc3779e4b3e0cf8474c9ca259`; order stable inside tiers and limit 50.
- Builder CI #803 and Windows EXE Build #231 passed.
- Evidence: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46533970750 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46533970751.


## C4.3 — insertion text and snippet handling (2026-12-01)
- LSP `textEdit.newText` is preferred over `insertText`; otherwise the label is the safe fallback.
- Snippet-form insertions are converted to plain text for the Tk editor: default placeholder text is retained, choices use their first choice, and tab stops/variables without defaults are removed. Interactive tab-stop navigation is not supported.
- Regression tests cover textEdit precedence and snippet defaults/choices/escaping. Validation pending.


## Swift completion C4.4 checkpoint (2026-12-01)
- Implemented wrap-around Up/Down selection and screen-aware popup placement (below caret where possible, otherwise above; coordinates clamped to screen edges).
- Added deterministic placement-helper tests. Builder CI and Windows EXE validation pending. Interactive Windows desktop behavior remains unverified.


## Swift completion reliability update (2026-12-01; validation pending)
- C4.4 verified: Builder CI #807 and Windows EXE Build #235 passed at `e81755cb`.
- C4.5 implemented transient SourceKit-LSP session reset on startup/request errors, clearing cached document state so subsequent completion requests can retry. The editor logs LSP failures while retaining static fallback candidates.
- Recovery regression test covers startup failure followed by a fresh successful session. CI validation pending.
- Current completion stage: C4.5; C5 benchmark/reliability gate remains planned.


## Swift completion C5 — benchmark implementation (2026-12-01; verification pending)
- Added synthetic correctness cases for ranking, candidate deduplication, insertion fallback, and snippet text.
- Fixture gates require 5/5 top-rank expected labels, 5/5 top-five presence, and 5/5 insertion expectations. One known duplicate must be removed.
- 1,000-iteration mapping/ranking timing is report-only and explicitly not an LSP round-trip benchmark.
- CI pending; stage C5 not yet marked complete.


## C5 first CI failure diagnosis — 2026-12-01
- Builder CI #810 failed only the synthetic snippet fixture: test input had an unnecessary backslash before the snippet placeholder, so the expected snippet expansion was not exercised. The benchmark timing test completed and reported about 0.053 ms per fixture-set iteration on that runner (report-only; not a production/LSP latency measurement).
- Correct the fixture string and rerun CI; C5 remains pending.


## C5 duplicate-count assertion correction — 2026-12-01
- Two duplicate pairs are intentionally represented (LoadProfile/loadProfile and Apple/apple), so normalization should remove 2 duplicate entries. The previous benchmark assertion incorrectly expected one; CI caught the fixture-accounting error. This is not a production completion regression. Rerun pending.


## C5 syntax fix — 2026-12-01
- CI #812 exposed a missing closing parenthesis in the corrected duplicate-count assertion, causing benchmark test module import failure (SyntaxError). Fixed assertion syntax and clarified fixture comment. CI rerun pending.

## Completion C5 verification — 2026-12-01
- Commit `8c25bbf9e211ab3088362ec21209b9344f82a535` passed Builder CI #813 and Windows Executable Build #241.
- Builder CI: Python unit tests, reusable simulator request/build checks, Builder experiments, Swift sample compile/smoke, Simulator packaging, unsigned device IPA packaging and artifact upload all passed.
- Windows workflow: GUI smoke, standalone EXE packaging, launch smoke and artifact upload passed.
- C5 synthetic completion benchmark passed fixture gates. Timing is report-only and does not measure live LSP round-trip or real-world semantic completion quality.
- Links: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46542573026 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46542572929.
- **Next planned stage: C7 — Context-aware Candidate Filtering & Ranking.** C6 has been verified.


## Completion C6 verification — 2026-12-01
- C6 corpus extended to 15 synthetic Swift completion contexts; the Windows SourceKit-LSP Probe #107 passed.
- Builder CI #823 and Windows Executable Build #251 also passed on commit `29818bb9`.
- The test corpus confirms its selected contexts, not general semantic accuracy across arbitrary Swift projects.
- Next planned stage: **C7 — Context-aware Candidate Filtering & Ranking**.
- Evidence: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46546986649 ; https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46546986280 ; https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46546986220


## Swift completion C7 — implementation in progress (2026-12-01)
- Added syntax-only member-access context detection (cursor preceded by a dot) and a conservative LSP-kind tie-break ranking for member-access context only. Prefix tiers remain primary; unknown candidate kinds are retained; expression context preserves server order within prefix tiers. This does not perform type inference or remove candidates.
- Added regression tests for context detection, metadata-based ranking, prefix priority, stable expression ordering, and request-path context propagation.
- C7 validation pending CI. C6 verified by Builder CI #823, Windows Probe #107, Windows Build #251 at `29818bb9`.


## Swift completion C7 — verified (2026-12-01)
- C7 implemented syntax-only member-access detection (cursor before dot) and weak LSP-kind ranking tie-breaks for member-access contexts. Prefix tiers stay primary; unknown kinds are retained. Expression context preserves server order within prefix tiers. No candidate filtering or type inference is performed.
- Regression tests cover context detection, member-kind order, unknown kinds, expression stability and request-path context propagation.
- Builder CI #824 passed (Python tests, Builder experiments, reusable Simulator build checks); Windows Executable Build #252 passed GUI smoke, packaging, executable launch smoke and upload.
- Verified code commit: `706e0c04ddfe40d664e08613d8833c720a54725e`. Documentation status refresh commit follows separately.
- Evidence: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46548823415 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46548823395
- Next stage: **C8 — Completion Editing UX & Snippet Navigation**.


## Swift completion C8 — verified
- Snippet parser returns expanded text, placeholder ranges and explicit final cursor. Completion accepts snippets with first-placeholder selection, Tab forward, Shift+Tab backward and final-cursor navigation. Plain completions move cursor to end.
- Unit tests passed (225 tests) in Builder CI #831. Windows Executable Build #260 passed SwiftUI Mirror GUI smoke, completion-snippet GUI smoke (prefix replacement, placeholder selection/navigation and $0 cursor), standalone EXE packaging, process-liveness smoke and upload. Builder CI #832 fully passed, including Python tests, Builder experiments, reusable Simulator check, Simulator and unsigned device IPA build/package, validation and uploads.
- C8 is verified within editor parser and scripted Windows GUI scope; manual Windows desktop validation and real semantic SourceKit-LSP completion remain unverified. C9 is next.


## Swift completion C9 — partial, scripted Windows GUI checks passed
- Added a Windows Tk GUI E2E harness that opens a test project/file, checks static fallback popup, simulates an LSP startup failure, verifies recovery through a deterministic mock LSP and local-symbol candidates, and exercises Up/Down/Return popup interactions.
- Windows Executable Build #262 passed all 10 scripted checks (project open, file open, static popup, injected LSP failure, mock local symbols/recovery, Up/Down, acceptance, client recreation, fallback preservation). Report artifact confirms real_sourcekit_lsp=null on runner. Run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46555517120
- Builder CI #834 passed (Python unit tests, Builder experiments, reusable Simulator build check).
- Real SourceKit-LSP completion and manual Windows desktop interaction are not covered by the scripted mock harness; C9 remains partial/blocked for those items.
