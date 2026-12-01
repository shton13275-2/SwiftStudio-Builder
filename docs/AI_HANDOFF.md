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
- SourceKit-LSP async integration with static fallback, normalization/ranking and popup UX; C0–C8 verified; C9 live Windows editor validation is in progress/partial.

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
2. Execute C6 real-project completion corpus/regression matrix, then C7–C10 bounded quality stages; live Windows desktop validation remains separate.
3. GitHub Connect verification/branch listing, source commit, dispatch, run/artifact checks, and download/inspection are now worker-based. Detailed progress/cancellation UI remains outstanding.
4. Workflow review visibility implemented: restricted `.github/workflows` tree view and `WORKFLOW CONFIG` warnings in source review; verify CI.
5. Pin reusable workflow/tool versions or establish a versioned release policy.
6. Validate interactive Windows runtime when available.
7. Refactor monolithic Tkinter UI gradually with regression tests.

## C6 probe corpus (in progress)
- Current Windows completion probe covers 15 contexts in a synthetic package. Probe #106: 15 candidate quality checks passed, but the package build/index check failed on Swift 6.4 concurrency-safety (`Sendable`) diagnostics. Fixture updated to use Sendable-safe declarations; rerun required. SwiftUI framework contexts are excluded until toolchain support is verified; the stage is pending CI/probe evidence.

## Accelerated development mode

Read [ACCELERATED_DEVELOPMENT.md](ACCELERATED_DEVELOPMENT.md). Batch related implementation/tests/docs, proceed across independent work without repeatedly waiting for user direction, parallelize non-overlapping tasks, use focused checks while coding and full CI at batch/release gates. CI is now path-filtered to skip docs-only Builder CI runs, and Python unit tests run in parallel with build/package jobs. Never report unverified checks as passed. Keep release scope focused; avoid merging to main without explicit request.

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


## SwiftUI Mirror live preview implementation
- User approved a Windows-local approximate preview that refreshes automatically after edits.
- Design/spec: [SWIFTUI_MIRROR_PREVIEW.md](SWIFTUI_MIRROR_PREVIEW.md), branch `feature/swiftui-mirror-preview`.
- Parser/model: `builder/windows_ide/swiftui_mirror_parser.py`; tests in `builder/tests/test_swiftui_mirror_parser.py`.
- Tk renderer/window: `builder/windows_ide/swiftui_mirror_renderer.py`. Pure helpers live in `swiftui_mirror_helpers.py` so macOS unit tests do not require Tkinter; tests in `builder/tests/test_swiftui_mirror_renderer.py`.
- Toolbar button `SwiftUI Mirror` opens preview for active Swift tab. Refresh is debounced at 600 ms; switching tabs updates the preview; light/dark toggle exists.
- Supported approximation subset: VStack/HStack with static alignment, ZStack with top/center/bottom and leading/center/trailing approximate overlay placement, LazyVStack/LazyHStack, ScrollView with axis-aware Tk Canvas scrollbars and dynamic scroll region, Form, Group, Button static text and label closures (actions ignored), static fonts, frame dimensions and alignment, spacing, basic named colors, Color.clear fallback, multiline text alignment and lineLimit parsing. Overlay sizes remain approximations; lineLimit does not truncate.
- Alignment mappings are implemented as a pure helper in `swiftui_mirror_helpers.py`; macOS unit tests do not import Tkinter.
- Windows GUI smoke script `builder/windows_ide/validate_swiftui_mirror_gui.py` runs in `windows-exe.yml`; Windows EXE Build #109 passed alignment smoke (VStack leading, HStack bottom, ZStack top-leading, frame trailing), packaging, launch smoke and upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46324643895.
- Builder CI #678 passed unit tests, generated IDE template, integration checks, Swift sample, Simulator app and unsigned device IPA build/package/upload: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46324643932.
- Safety: no Swift source/actions/closures are executed. Unsupported expressions are diagnosed and skipped as a unit. Dynamic/custom views and many SwiftUI semantics remain unsupported.


## Accelerated batch — SwiftUI Mirror (2026-11-30)
- New static modifier: fontWeight.
- Helpers: edge-specific padding and flexible frame detection.
- Renderer: flexible width/height fill approximation, edge-aware padding.
- Windows GUI smoke: includes flexible-width frame.
- Awaiting Builder CI and Windows EXE CI verification before considering the batch validated.


## Latest accelerated batch verification (2026-11-30)
- Code SHA: c1cb6d2e80cda86dd8b0172fe01fba873d87b5b5.
- Python unit tests: passed in Builder CI #695.
- Windows GUI smoke: passed in Windows EXE Build #124; flexible width and font weight checks passed.
- Windows EXE package, process-liveness smoke, and artifact upload: passed in #124.
- Full Builder CI #695 remains in progress (macOS integration/build jobs). No full CI success claim.


## SourceKit-LSP Windows probe findings (2026-11-30)
- Probe #18: toolchain install/discovery and probe unit tests succeeded, but real compiler typecheck and completion failed due to missing/undiscoverable Windows standard-library module (`Swift.swiftmodule`). The completion response reported `Loading the standard library failed`.
- Diagnostic artifact was uploaded by the workflow. Keep LSP disconnected from editor completion until standard-library resolution is fixed and real completion yields nonempty results. Static completion remains the supported fallback.
- Transport improvements: serialized stdin writes, synchronized request IDs, nonblocking reader error delivery, concurrent request ID test (40 requests). Windows Build #126 and Builder CI #697 passed at SHA 332d8fbd.
- Latest Mirror RGB helper/test batch is still pending CI; do not claim validation before checking the runs.

- RGB helper regression: Builder CI #701 failed one unit test because named-color substring matching ran before RGB syntax detection (`red` in the `Color(red:)` parameter). Fixed by prioritizing RGB parsing; SHA d5682dfb verification is pending in Builder CI #702 / Windows Build #131.

- Follow-up test failure #702: RGB parsing regex rejected negative component values, falling through to substring color-name matching. Fixed regex for signed decimal RGB components; pending CI #703 and Windows Build #132 at SHA 8c404b57.


## Latest verified CI + completion batch (2026-11-30)
- Builder CI #703 passed at SHA 8c404b57, all three jobs including Python tests and both unsigned Apple build/package paths.
- Windows EXE Build #132 passed at SHA 8c404b57 including GUI smoke, PyInstaller package, process launch smoke, and artifact upload.
- Next batch expands static SwiftUI member completion to insert common modifier calls with parentheses. Test results are pending. Do not overstate static completion as type-aware.

- Swift completion batch: Builder CI #706 Python tests passed (178 tests). Windows EXE Build #135 passed GUI smoke, packaging, process launch smoke, and artifact upload. Full Builder CI #706 remains pending. Popup width for longer completion labels adjusted at SHA de7b9c5f. Probe #19 installation is in progress; do not claim probe outcome.


## Latest verification / current background batch (2026-11-30)
- Builder CI #706 passed all jobs at SHA de7b9c5f; Python tests: 178, reusable integration, Simulator build/package and unsigned device IPA build/package/upload.
- Windows EXE Build #135 passed GUI smoke, EXE packaging, process-liveness smoke, and upload.
- SourceKit-LSP Probe #19 failed again: target Swift standard library modules are missing/undiscoverable from the installed Swift 6.4.3 WinGet package; inventory only found PackageDescription/CompilerPluginSupport/PackagePlugin modules plus runtime DLLs. Keep SourceKit-LSP out of the editor completion path.
- Latest Mirror background rendering changes are at SHA db211a3e. Windows EXE Build #139 passed all steps; Builder CI #710 has 179 unit tests passed and reusable request integration passed, while Xcode Simulator/device pipeline remains in progress.

- Mirror stack/container `.frame(width:height:)`, `.frame(maxWidth: .infinity)`, and container padding are now approximated by the renderer and covered by GUI smoke/parser tests; verification pending.

- Windows EXE Build #141 failed GUI smoke after container sizing/padding was added: ZStack branch did not initialize `pack_anchor` before the shared pack call. Fixed by assigning the ZStack alignment anchor to `pack_anchor` at SHA 410e6286; verification is pending.

- Windows GUI smoke #143 reached the container sizing checks and failed because Tk reports uniform `padx` as scalar `10`, while the test expected `(10, 10)`. The renderer padding value itself was correct; test assertion is corrected to scalar 10 in the next commit.

- Corrected padding assertion (#144): Windows GUI smoke passed, validating container backgrounds, dimensions, flexible width, and padding. Builder CI #715 Python unit tests passed (180 tests); the full Apple build pipeline is still in progress. Windows EXE packaging/liveness/artifact steps remain in progress.


## Latest Mirror verified batch / next batch (2026-11-30)
- Builder CI #715 fully passed (180 tests and complete Apple sample build/package pipeline) at SHA b36b5d7f. Windows EXE Build #144 fully passed including GUI smoke, EXE package, liveness, and artifact upload.
- Next Mirror batch adds static container foreground inheritance and ScrollView background tint; validation pending.


## Latest verified / next Mirror batch
- Builder CI #716 passed all jobs (180 tests and complete unsigned Apple build/package paths); Windows EXE Build #145 passed GUI, packaging, launch smoke and artifact upload.
- Container font/fontWeight inheritance is being added next; verification pending.


## Container font inheritance verified — 2026-11-30
- Builder CI #717 fully passed at SHA 6ac6b7b1: 180 unit tests, reusable integration, Swift sample, Simulator build/package, unsigned generic-device IPA build/package, uploads.
- Windows EXE Build #146 fully passed at SHA 6ac6b7b1: GUI smoke verifies inherited container font/fontWeight, container foreground, ScrollView background, frame dimensions/flex/padding, followed by EXE packaging, launch smoke, artifact upload.
- Next Mirror improvement: static opacity rendering approximation; implementation not yet started.

- Opacity batch initial CI #718 failed due a missing colon in a newly added test; Windows #147 also failed because the smoke script imported that test module. The syntax was corrected at SHA 01df2bde. A follow-up fix corrected expected 50% RGB blend rounding (`#ECA5A5`) and the fallback import list at SHA 16435223. Builder CI #720 / Windows Build #149 are pending.

- Opacity batch correction at SHA 16435223: Builder CI #720 Python tests passed (182 tests); Windows EXE Build #149 passed GUI smoke, standalone EXE build, launch smoke, and upload. Full Builder CI Apple build pipeline remains in progress.

- Mirror now supports static opacity blending (verified in #720/#149); the next batch parses and renders named/RGB Color views. Validation pending.

- Color-view batch at SHA 1d080509: Builder CI #721 Python tests passed (184 tests); Windows GUI smoke passed named Color.blue and RGB Color view rendering. Windows EXE packaging/liveness/artifact steps and full Apple build pipeline are still in progress.

- Static Color views (named/RGB) verified by Builder CI #721 and Windows Build #150. Next Mirror batch approximates Text lineLimit with wrap/truncation/ellipsis; validation pending.

- Builder CI #722 initial unit-test job failed because the new lineLimit helper test omitted a colon and checked escaped backslash-n instead of a newline. Corrected at SHA ca69b99c; Builder CI #723 / Windows Build #152 are pending.

- Corrected lineLimit batch at SHA ca69b99c: Builder CI #723 Python tests passed (186 tests); Windows EXE Build #152 passed GUI smoke, PyInstaller, launch smoke, and upload. Builder CI #723 Apple Simulator/device pipeline remains in progress.

- Static lineLimit approximation verified in Builder CI #723 / Windows #152. Next Image(systemName:) labels preserve and display the symbol name in the placeholder; pending validation.

- Image symbol-name placeholder batch at SHA f6bf9ac4: Builder CI #724 Python tests passed (186 tests); Windows EXE Build #153 passed GUI smoke, PyInstaller build, launch smoke, and artifact upload. Builder CI #724 Simulator/device pipeline is still in progress.

- Mirror Color views and lineLimit are verified (#721/#723, #150/#152). Static completion now supports property-wrapper candidates and auto-popup after @; pending validation. SourceKit-LSP remains blocked by Windows Swift standard-library modules.

- Property-wrapper completion batch at SHA 21c3ca99: Builder CI #725 fully passed (187 unit tests, reusable integration, Swift sample, Simulator build/package, unsigned device IPA build/package/upload); Windows EXE Build #154 fully passed (GUI smoke, packaging, launch, upload). SourceKit-LSP Probe #20 is still installing Swift toolchain and has no result yet.

- SourceKit-LSP Windows Probe #20 failed again: WinGet toolchain installed, probe tests passed, LSP initialize succeeded, but Swift stdlib typecheck failed (`unable to load standard library for target x86_64-unknown-windows-msvc`), completion failed with `Loading the standard library failed`, and returned 0 items. Inventory still found only PackageDescription/CompilerPluginSupport/PackagePlugin modules and swiftCore runtime DLLs; no standard-library module interface for the Windows target. Diagnostic artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46331951304/artifacts/15338262548 .


### SourceKit-LSP remediation in progress (2026-11-30)
- Probe #20 evidence: Swift 6.4.3 toolchain install and LSP initialize succeeded, but standard library typecheck failed; completion failed with 0 items. Swift module inventory did not contain the Windows standard-library module.
- Workflow remediation batch installs/updates the official Windows prerequisites (VS 2022 MSVC x64 + Windows SDK) before Swift and increases timeout. Probe diagnostic fixed an unsupported `swiftc -print-resource-dir` command, reports `-resource-dir` availability, and explicitly inventories Swift module candidates.
- This is a diagnostic/environment repair attempt. Keep static completion as the fallback until actual LSP completion returns nonempty results and tests/CI confirm it.


- Probe #21 failed during prerequisite setup before Swift installation: Visual Studio installer returned exit code 87. Updated the fallback winget command to match Swift.org's documented component-addition argument pattern; rerun is pending.


## SourceKit-LSP probe #22 — 2026-11-30
- Visual Studio prerequisite installation, Swift 6.4.3 installation, tool discovery, and probe unit tests all passed. Actual compiler typecheck and LSP completion still failed: the diagnostic report showed no Windows Swift standard-library module interface in compiler resource/import paths, typecheck exit code 1, and 0 completion items.
- Probe #22 artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46333352391/artifacts/15338698787
- Official Windows Swift installation guidance lists Windows SDK 10.0.22621, MSVC x64/x86, and ARM64 components. The workflow's prerequisite list is being aligned with that guidance.
- The diagnostic inventory is being expanded to check versioned Windows platform SDK paths in addition to compiler/runtime paths. This is a verification step, not an assumption that SDK placement fixes the compiler.
- SourceKit-LSP remains disabled in editor completion. Static completion stays as fallback until a real, nonempty LSP completion response is confirmed.


### SourceKit-LSP Probe #24 finding and next validation (2026-11-30)
- Probe #24 was fully inspected. Tool installation, LSP initialization and probe tests succeeded; typecheck and completion still failed. Reported module inventory showed only SwiftPM support modules plus runtime DLLs, not target Swift standard-library modules.
- Installer source review of Swift 6.4.3 confirms that the Windows SDK packages standard-library and other Swift modules under `Platforms/Windows.platform/Developer/SDKs/Windows.sdk/usr/lib/swift/windows`; SDK install root can be separate from the `Swift` toolchain folder. Probe SDK discovery previously only checked `Swift/Platforms`, so it missed the per-user sibling `Programs/Platforms` root.
- Fix committed pending validation: search both possible `Platforms` roots, support versioned `Windows.platform` subdirectories, report discovered SDK root(s), inventory SDK modules, pass `-sdk` for typecheck, and set `SDKROOT` for SourceKit-LSP. Static completion remains active until verified nonempty LSP completion.


### SourceKit-LSP probe correction batch — 2026-11-30 (verification pending)
- Fixed false-negative typecheck: `TypecheckProbe.swift` is valid and separate from incomplete `CompletionProbe.swift` (`pri` prefix used only for completion).
- Probe generates a minimal Swift Package and records `swift build` independently from compiler typecheck and LSP completion.
- SDK root selection prefers matching toolchain version; fallback is numeric version sorting. Report records SDK candidates and selected root.
- SDK is passed via compiler `-sdk`, environment `SDKROOT`, and `.sourcekit-lsp/config.json` SwiftPM `sdk`/target-triple settings.
- LSP process runs with `--log-level debug`, stderr is captured, and server `window/logMessage`/other notifications are included in diagnostics. Initialization failures are retained in the report rather than aborting before artifact generation.
- SourceKit-LSP client no longer discards stderr; it writes a diagnostic log and retains bounded server notifications.
- Regression tests were added for clean/incomplete source separation, Package workspace/config generation, SDK version selection, and client server-message retention. CI has not yet been inspected for these commits.
- No editor integration is enabled. Static completion remains the fallback until Windows probe demonstrates clean typecheck/package build and meaningful Swift completion.


### Remediation batch CI status update (2026-11-30)
- Builder CI #744 is fully successful, including 198 unit tests and configured macOS sample/build/package jobs. Run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46338388925
- Builder CI #738 had one test-only assertion failure (`pri` matched the substring in `print`); fixed to exact-source assertion. Latest #744 is green.
- Windows EXE Build #173 is pending and SourceKit-LSP Probe #41 remains in prerequisite installation. No claim of Windows EXE or real SourceKit completion success until these runs finish.


### SourceKit-LSP Probe #41 — confirmed diagnosis (2026-11-30)
- Probe #41 failed at LSP initialization because installed SourceKit-LSP rejected `--log-level debug` (unknown option). Probe and client launch no longer pass that flag. The probe writes debug logging config into an isolated HOME/USERPROFILE configuration folder, not the permanent runner profile.
- Clean `swiftc -sdk <Windows.sdk> -typecheck` succeeded (exit 0). That verifies the test's implicit standard library use resolves. The inventory scanner's Swift.swiftmodule paths did not find modules, but the successful compiler check prevents claiming stdlib is missing; inventory path assumptions need follow-up.
- `swift build` failed during manifest evaluation with “Missing or empty JSON output from manifest compilation.” The generated package now declares an executable product explicitly; the next Windows Probe reruns the independent check.
- Latest remediation CI has not yet completed; do not claim SourceKit-LSP initialize or useful Swift completion success.


### Probe #47 investigation checkpoint (2026-11-30)
- Confirmed: the clean Swift compiler typecheck exits 0; SourceKit-LSP initialize succeeds and completion returns 71 items. The package build remains failed, and the returned completion items have not been verified as meaningful app-code completions.
- SwiftPM reports manifest evaluation failure: “Missing or empty JSON output from manifest compilation.” Adding an explicit executable product did not remove the failure.
- Next diagnostic records a separate verbose `swift package dump-package` run to expose manifest compile/run details. Root cause is not yet confirmed.


### Probe manifest comparison diagnostics (2026-11-30)
- Added three isolated SwiftPM manifest evaluation diagnostics (minimal package, library target, executable product) using verbose `swift package dump-package`.
- These are diagnostic-only and do not change the probe's pass/fail criteria. They are intended to compare which manifest shapes fail and collect evidence before attempting a compatibility workaround.
- Unit test verifies each variant is generated in a separate directory and each diagnostic is invoked. CI result pending.


### SwiftPM diagnostic harness correction (2026-11-30)
- Probe #50 failed while evaluating the diagnostic variants themselves: a newline-escaping defect made the Swift tools-version directive consume the whole manifest. This was a harness error, not evidence about SwiftPM's original manifest failure.
- Corrected manifest line breaks and added source files for target variants; strengthened the unit test to assert the tools-version directive is a separate first line.
- Re-run CI before interpreting the comparison results.


### SwiftPM manifest failure — Developer environment experiment (2026-11-30)
- Probe #54 at SHA a88693c2: clean `swiftc -sdk Windows.sdk -typecheck` succeeded; SourceKit-LSP initialize succeeded and completion returned 71 items, but SwiftPM manifest evaluation failed for the main package and all three diagnostic manifest variants (minimal, library target, executable product).
- The verbose SwiftPM output showed the linker invocation using Visual Studio 18 Enterprise and Windows SDK library directories, but the report still did not expose a direct linker diagnostic. This does not prove the cause.
- Added a workflow step to initialize the MSVC developer environment through `VsDevCmd.bat` and export PATH/INCLUDE/LIB/LIBPATH into later steps; it also reports linker tools and checks common CRT library availability. Commit b024daef. Validation is pending.
- Continue to keep SourceKit-LSP out of editor completion until real, meaningful completion is verified.


### SourceKit-LSP Probe #56 update (2026-11-30)
- VS environment init fix verified: `vswhere` now works and `VsDevCmd` initialization succeeded. Swift 6.4.3 typecheck passed, LSP initialize passed, completion request returned 71 items.
- SwiftPM manifest evaluation still fails for minimal, library-target, and executable-product manifests. Root cause remains unconfirmed; the MSVC environment setup alone did not fix it.
- Next action: improve diagnostic capture to preserve longer SwiftPM/compiler/linker outputs and concise failure lines. Do not integrate LSP completions until the items are validated against normal Swift code.


## 2026-11-30 Swift Windows Runtime diagnosis
- Run #46355991939 completed with report artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46355991939
- A0 compile succeeded; A1 running hello.exe with default PATH failed with `0xC0000135`; A2 adding Runtimes/XCTest/Testing bin paths succeeded and printed `hi`.
- SwiftPM dump-package default env failed, PATH-expanded B1 succeeded, TEMP-only B2 failed, HOME-only B3 failed, and PATH+TEMP B4 succeeded. Missing runtime DLL search paths are the proven cause of this SwiftPM failure in the tested runner.
- SourceKit-LSP Windows workflow fix committed: export discovered Swift Runtimes and Windows platform developer XCTest/Testing bin directories via GITHUB_PATH before the probe. CI verification pending.


## SourceKit-LSP evidence update (2026-11-30)
- Probe #60 passed: Swift 6.4.3 typecheck, SwiftPM build/dump-package, LSP initialize, and a completion request returning 71 candidates. https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46356366940
- Uploaded diagnostics show SourceKit-LSP indexing-preparation build ended with exit code 2, even though standalone SwiftPM build succeeded and completion response was nonempty. Do not conflate these paths or claim project-context indexing verified.
- Probe now includes a completion-quality gate requiring an expected `print(` standard-library completion label. Unit test covers passing, missing expected label, and empty candidates. Verify latest probe and Builder CI before proceeding.
- Next: investigate indexing-preparation failure evidence, then expand probe workspace to check project-defined symbol completion; only then consider editor integration. Static completion remains fallback.


## Completion capability checkpoint — 2026-11-30

Current project rubric: **Level 2/5** (LSP foundation and standard-library candidate retrieval verified; not editor-integrated). Probe #60 evidence: Swift 6.4.3 typecheck and SwiftPM build/dump-package pass; LSP initialize succeeds; completion returns 71 items and passes the `print(` candidate quality gate. Run: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46356366940 .

Static completion remains the editor fallback. Project-defined type/function/member completion, type-aware ranking/filtering, argument labels, error-source recovery and interactive editor integration are not yet verified. Indexing-preparation build reports exit code 2 and must be investigated separately. Next task: add a probe workspace with project-local symbols and assert completion for them; verify before considering LSP integration.


## Named completion-stage execution protocol
- Before acting on a completion-stage request, read [SWIFT_COMPLETION_STAGES.md](SWIFT_COMPLETION_STAGES.md).
- Interpret requests like “補完 Stage C1 を実行して” as execute that named stage only. “C1からC3まで” means sequential execution with validation at each stage boundary. “確認して” means audit/evidence review without edits unless asked.
- Current pointer is C1 — Project Symbol Completion Verification. Do not skip prerequisites, assume tests passed, or advance beyond requested stage. Update docs with verified evidence and stop/report at the boundary.


## Completion Stage C1 execution (2026-11-30; verification pending)
- Probe workspace now contains `SwiftStudioProbeWidget` (property `probeValue`, method `probeMethod()`) and function `swiftStudioProbeFunction()`.
- Completion requests query standard-library `print`, project type, project function, property, and method. Fixture cursor positions are inside valid in-package Swift source identifiers.
- Quality gate uses normalized exact labels; empty, missing, and substring-only candidates are rejected by tests.
- Builder CI #773/#774 exposed a stale expected-main-source assertion in an existing test; it was corrected and the duplicate obsolete fixture check removed in commit 8ffd2cae. Builder CI #775 Python tests passed (204 tests); Windows EXE Build #203 passed GUI smoke/package/launch/upload. Builder build/integration jobs and SourceKit-LSP Windows Probe #74 remain pending; inspect the actual report/artifact before marking C1 complete.
- Editor integration is not part of C1. Keep static fallback active.


### C1 Probe #74 and fixture correction (verification pending)
- The downloaded diagnostic report showed exact project function/property/method completions passing; type completion returned empty candidates. Standard completion passed (71 items). SwiftPM build failed because fixture line `let probeType = SwiftStudioProbeWidget` used a type as a value, causing a compiler error.
- Fixture now uses a valid annotation and initialized expression, with completion cursor in the annotation. Tests updated. Probe commit `392bde83`, test commit `0115b228`; Probe #75, Builder CI #776, Windows EXE Build #204 are pending. C1 not complete until report is checked.


### C1 cursor-offset assertion correction
- Builder CI #777 Python test failure was only a stale expected cursor character (expected 33, actual 32) after changing the valid type annotation fixture. Corrected test expectation to `len("let probeType: SwiftStudioProbeW")` in commit `4943af7e`. Other #777 CI jobs succeeded. Re-check new CI and Probe run.


## Completion fixture separation — 2026-11-30
- When modifying SourceKit-LSP probe completion contexts, keep incomplete snippets in a separate root-level `CompletionProbe.swift`, not under `Sources/App`. `Package.swift` build/typecheck validation must use the independent valid `main.swift`.
- The C1 project symbol fixture now intentionally queries incomplete prefixes for type, function, property, and method completion; regression tests check exact fixture content and cursor offsets.
- CI/probe evidence is pending; do not claim C1 completion until reports and artifacts confirm all assertions.


## Completion insertion fix
- Completion popup insertion now replaces the complete identifier surrounding the cursor rather than only the prefix. This fixes duplication when the cursor is positioned mid-token. A helper and tests cover prefix/suffix token extraction. CI is pending; don't report verified until jobs finish.


## Probe #83 fix
- Diagnostic artifact shows SourceKit-LSP starts and standard completion succeeds, but project-symbol completion fails because the fixture file is outside the SwiftPM target. It was moved into `Sources/App` and changed to valid complete source with the cursor inside each identifier prefix. Unit-test fixture assertions were updated; CI validation pending.


### Probe #85 update — type completion context
- Probe #85 validates project function/property/method completion and standard completion; only type completion returned empty candidates. The fixture is in `Sources/App`, so the earlier out-of-target fixture issue is resolved.
- The type check was queried in a type annotation context; changed it to expression context (`let probeType = SwiftStudioProbeW...`) and adjusted its test offset. Probe commit `a9a08150`, test commit `ff859ca5`. Wait for CI and Windows Probe rerun; C1 must remain incomplete until every check passes.


## SourceKit-LSP C1 verification (2026-11-30)

Probe #92 passed on `2098301ff9e0c28958623bfa758599e7f43a9426`. Report shows completion document ready (no wait error), and all eight expected completion checks passed: type expression, annotation, metatype, cast, function, property, method, and `print`. Unit tests and Windows probe job passed; Builder CI #795 and Windows Executable Build #223 also passed. Run/artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46419573702. Readiness wait is successful in this run, but the original failure's root cause is not conclusively established as timing alone. LSP is still not wired into the editor.


## Completion Stage C2 handoff (2026-11-30)
C1 was verified by SourceKit-LSP Probe #92. C2 inspected Probe #60 and #92 artifacts: the older indexing-preparation run exited 2 without enough captured failure details to identify its cause; the latest #92 run's indexing-preparation command succeeded (exit 0, ~3.52s), followed by index action exit 0. Probe code now parses indexing-preparation command, terminal exit code and duration into a structured report and requires success for acceptance. Unit tests cover success/failure/missing diagnostics. Commits: `2fe77761` and `aa0964e2`. CI #93/#796/#224 pending. Continue by inspecting CI and the #93 artifact; if green, C2 may be completed based on repeatable success, while explicitly leaving the earlier exit-2 cause unproven. Next stage C3 must keep static fallback and add async integration only after C2 evidence is verified.


### C2 diagnostic parser correction (2026-11-30)
- Builder CI #797 found the new exit-code regex was over-escaped and parsed `exitCode` as null; this was a test failure in the newly added diagnostic helper, not the Windows LSP run.
- Corrected the regex in commit `5e6057a5`. Runs SourceKit-LSP Probe #95, Builder CI #798 and Windows EXE Build #226 are pending. C2 remains open until they finish and the probe report is inspected.


## Latest completion-stage handoff — 2026-11-30
- C0, C1, C2 complete; next stage is **C3 — Editor LSP Completion Integration**. Follow `docs/SWIFT_COMPLETION_STAGES.md` and execute C3 only unless requested otherwise.
- C2 final evidence on commit `5e6057a55142debf8e44e4bd4329ec7876fcc2f5`: Probe #95 success and inspected artifact reports indexing-preparation command captured, exit code 0, ~0.815 seconds, `success`; Builder CI #798 and Windows EXE #226 both passed.
- Run links: Probe #95 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421472888 ; Builder CI #798 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421473526 ; Windows EXE #226 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421473178 .
- Historical Probe #60 exit-2 cause remains unconfirmed. C2 acceptance is based on successful current-run execution plus validated diagnostic parser/gate, not a claim that the old failure was diagnosed.
- LSP project-local completion is verified by Probe #92, but editor integration is not implemented. Keep static completion fallback until C3 proves integration and fallback tests.


## C3 incremental checkpoint
Branch `feature/swiftui-mirror-preview`: async LSP completion integration added; static fallback retained. Tests added, not yet executed. Next run Builder CI, Windows EXE workflow and inspect results before claiming C3 complete.


## C3 callback failure diagnosis and correction — 2026-11-30
- Builder CI #799 failed `test_mapping_and_callback`. Source inspection confirmed `_valid()` required the stored generation to equal the request generation, but `request()` incremented the generation only in a local variable and never stored it. For a new key, the stored value remained absent, so every first request was rejected as stale before the callback could be delivered.
- Fixed by storing the new generation under the adapter lock before starting the worker thread. Added a regression assertion that the request generation is registered. This addresses the verified root cause; revalidation is pending.


## Completion C3 verification and C4 checkpoint — 2026-12-01
- Commit `b22dcf64b570e3b2a47edecdc2f371856b76aadc`: Builder CI #800 passed (Python tests, reusable Simulator request check, and Builder experiments including Simulator/unsigned IPA package validations); Windows EXE Build #228 passed (GUI smoke, packaging, process launch smoke and artifact upload). The regression test confirms the request generation is registered before worker dispatch.
- C3's asynchronous editor wiring is present in the inspected source: debounced requests, immediate static candidates, async LSP update, stale snapshot guard, cancellation, and Tk polling. CI GUI smoke verifies code paths/GUI startup, but does not establish interactive completion on a desktop with the Windows Swift toolchain; C3 live LSP UI remains an explicit limitation.
- C4 first improvement completed: candidate normalization (blank-label removal, stable case-insensitive deduplication, label fallback for missing insertText, 50-item cap). Builder CI #801 Attempt 3 passed all three jobs (Python tests, reusable Simulator build check, Builder experiments); Windows EXE Build #229 passed GUI smoke, package, liveness smoke, upload. CI links: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46529746751 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46529746763.\n- C4 second improvement underway: stable prefix relevance ranking for LSP candidates; exact-case prefix matches rank before case-insensitive prefix, substring and remaining items. Unit tests cover ranking tiers and stable order.


## C4.2 final verification — 2026-12-01
- C4.2 prefix ranking was implemented in commit `c83f74b` and the integration typo was corrected in `1033f729cffe993fc3779e4b3e0cf8474c9ca259`.
- Builder CI #803 and Windows Executable Build #231 succeeded on the corrected commit.
- Ranking tiers: exact-case prefix, case-insensitive prefix, substring, then other; source order is stable inside each tier. Semantic/type-aware ranking is not claimed.
- Evidence: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46533970750 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46533970751.

## Current stage — C4.3 insertion text and snippets
- Implemented on commit `8acabd10cd885643348927389de66b65130c742c`; CI #804, Windows EXE #232, and Probe #97 validation pending.


## C4.3 — insertion text and snippet handling (2026-12-01)
- LSP `textEdit.newText` is preferred over `insertText`; otherwise the label is the safe fallback.
- Snippet-form insertions are converted to plain text for the Tk editor: default placeholder text is retained, choices use their first choice, and tab stops/variables without defaults are removed. Interactive tab-stop navigation is not supported.
- Regression tests cover textEdit precedence and snippet defaults/choices/escaping. Validation pending.


## Current Swift completion work — C4.4
- The completion popup already had Enter/Tab acceptance, Escape dismissal, double-click acceptance, and basic Up/Down navigation. C4.4 improves navigation to wrap and popup placement to avoid off-screen coordinates.
- New helper and regression tests are committed pending CI; do not mark complete before green workflows. Real desktop interaction is unverified.


## Swift completion stages — latest handoff (2026-12-01)
- Latest branch commit before C4.5: `e81755cb8659333ba7e8c64f747d8efffe56ee41`.
- C4.4 is CI-verified: Builder CI #807 and Windows EXE Build #235 succeeded.
- C4.5 changes transient LSP failure recovery: failed session is discarded and cached document sync state cleared; a later request can recreate SourceKit-LSP. UI logs failures and keeps static completion fallback visible.
- Recovery test added for startup failure followed by successful retry. CI is pending.
- Continue on `feature/swiftui-mirror-preview`; do not switch to main. Next after C4.5 is verified: C5 quality/reliability benchmark.


## Swift completion handoff — C5 benchmark (2026-12-01; CI pending)
- C4.5 session-recovery implementation is on the branch; its CI verification was reported green at commit c79805cd (Builder CI #809 and Windows EXE #237).
- C5 adds a deterministic synthetic fixture benchmark for candidate mapping/ranking and insertion. It gates correctness but reports processing timing only; it does not benchmark live LSP latency or establish real-world semantic accuracy.
- Check CI on the latest commit and inspect job logs. If tests fail, diagnose/fix. Only after verification should C5 be marked complete. Continue using feature/swiftui-mirror-preview, not main.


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
- **Next planned stage: C7 — Context-aware Candidate Filtering & Ranking.** C6 is verified.


## Completion stage handoff — C6 verified (2026-12-01)
- C6 completed on commit `29818bb9`: 15 Windows SourceKit-LSP corpus assertions passed in Probe #107; Builder CI #823 and Windows Build #251 passed.
- The C6 corpus is synthetic and does not prove real-world semantic completion accuracy.
- Next requested stage is C7 Context-aware Candidate Filtering & Ranking. Continue on `feature/swiftui-mirror-preview` and execute only the requested stage.
- CI evidence: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46546986649 ; https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46546986280 ; https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46546986220


## Swift completion C7 — in progress (2026-12-01)
- Branch: `feature/swiftui-mirror-preview`; starting head `3e181136b1fec3b3123069231f6893a02a694528` (C6 docs completion commit).
- C6 verified: 15 synthetic Windows LSP completion assertions passed in Probe #107; Builder CI #823 and Windows EXE Build #251 passed at `29818bb9`.
- C7 adds syntax-only member-access context detection and weak LSP-kind ranking as tie-break after prefix ranking. No candidate filtering/type inference; unknown kinds remain, expression context keeps server ordering within prefix tiers.
- Regression tests cover context detection, rank tiers, unknown kinds, and request-flow context. Validate Python tests, Builder CI, Windows EXE CI and inspect results before declaring C7 complete.
- Next stage after C7 is C8; stop at C7 unless explicitly asked to continue.


## Swift completion C7 — verified (2026-12-01)
- C7 code commit: `706e0c04ddfe40d664e08613d8833c720a54725e` on `feature/swiftui-mirror-preview`.
- Added conservative member-access detection and LSP-kind tie-break ranking; prefix tiers remain primary. No candidates are filtered; unknown kinds stay in list; expression context preserves server order within prefix tiers; no semantic type inference.
- Builder CI #824 passed; Windows Executable Build #252 passed. Python regression tests and Windows EXE smoke/package checks passed.
- C7 is complete. Next: **C8 — Completion Editing UX & Snippet Navigation**. Stop after C8 when explicitly requested; do not proceed automatically.
- Evidence: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46548823415 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46548823395


### Swift completion C8 implementation (CI pending)
- CompletionItem carries snippet placeholder ranges and final cursor metadata. Snippet parsing expands defaults and first-choice alternatives while retaining navigation offsets.
- Acceptance selects placeholder 1, supports Tab/Shift-Tab navigation, and places the cursor at $0 when no selectable placeholder exists.
- Tests cover nested placeholders, choice alternatives, Unicode and multiline text. CI is pending; static fallback remains active while Windows SourceKit-LSP standard-library completion is blocked.


### Swift completion C8 — verified (2026-12-01)
- Snippet mapping now preserves placeholder offsets and $0 final cursor. Acceptance supports Tab and Shift+Tab navigation; plain text cursor placement is explicit.
- 225 Python tests passed in Builder CI #831. Windows Executable Build #260 passed the added snippet Tk GUI smoke (prefix replacement, placeholder selections, forward/reverse navigation, final cursor), Mirror GUI smoke, EXE packaging, launch liveness and artifact upload.
- Builder CI #832 fully passed, including the Builder experiments, reusable Simulator build check, unsigned Simulator and device IPA build/package validation and uploads. Scripted GUI validation is distinct from manual interactive Windows desktop validation. C9 is next.


### C9 — partial implementation (CI pending)
- Windows runner GUI harness opens project and Swift file, tests static fallback visibility, mock LSP failure/recovery, project-local completion labels and popup navigation/acceptance. The report is uploaded as workflow artifact.
- This is deterministic mock-backed editor integration. Real SourceKit-LSP process completion and manual desktop interaction are not established. C9 remains partial until CI evidence and remaining scenarios are recorded.
