# SwiftStudio Builder

A GitHub Actions-based cloud build engine for the planned SwiftStudio Windows IDE.

## Vision

SwiftStudio is planned as a Windows-based IDE for creating Swift/iOS apps. Apple's build tools and SDKs run on macOS, so this project uses GitHub-hosted macOS runners rather than recreating Xcode or Apple's toolchain on Windows.

Future flow: Windows IDE edits project → pushes source to GitHub → macOS workflow builds/tests → validates and uploads artifacts → IDE receives status, logs, and artifact information.

## Verified status

**v0.5 completed and verified in GitHub Actions.** The pipeline runs tests, inspects the repository, compiles and smoke-runs a Swift sample, builds a minimal unsigned iOS Simulator sample, validates its app bundle, packages it as a ZIP with a manifest/checksum, and uploads the package and reports.

- [Run #46 — v0.5 successful](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220821562)
- Uploaded artifact: `swiftstudio-builder-v0.5-package`
- Package size: 33,768 bytes (about 33 KB)
- The package includes verification metadata and SHA-256.
- [Run #37 — iOS Simulator build verified](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220695328)
- [Run #22 — Swift compile and smoke-run verified](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555)

The v0.5 stage specifically produces an **unsigned Simulator app package**. A separate later CI stage now builds a generic iOS-device target and packages an **unsigned IPA**; that IPA is not directly installable on a normal iPhone/iPad. Device signing, provisioning, and install validation remain out of scope. The Windows GUI is still a prototype and interactive Windows testing is pending. A standalone `SwiftStudio.exe` has been built and startup-smoke-tested on Windows Actions (latest verified EXE run #49); download the artifact from the [Windows Executable Build run](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865241). The 8-second process-liveness smoke test is not a full interactive GUI test.

## Windows standalone executable (first verified build)

- Workflow: `.github/workflows/windows-exe.yml`
- Packaging: PyInstaller one-file, windowed GUI
- Windows runner startup smoke test: passed (process stayed alive for 8 seconds)
- Artifact: `SwiftStudio-Windows-Executable` (`SwiftStudio.exe`)
- [Run #1 — Windows executable build succeeded](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46255774476)
- This is a basic launch test only; interactive GUI behavior and GitHub operations remain unverified on a real Windows desktop.

## v0.6 completed — Reusable integration interface

Implemented versioned build request/result JSON contracts, input/output validation, structured reporting, and a callable GitHub Actions workflow. The request path is workspace-relative and rejects traversal/absolute paths. The optional `scheme` field supports choosing an Xcode scheme when a project exposes multiple schemes.

## v0.7 completed — Caller-project Simulator builds

The reusable workflow now supports the `simulator` target:

- Detect a single Xcode workspace or project (workspace preferred when one is present)
- Discover shared schemes; auto-select a sole scheme or require an explicit `scheme` for multiple schemes
- Build for generic iOS Simulator with signing disabled
- Validate the built app's Info.plist, bundle ID, and executable
- Package the app ZIP, manifest, package report, and SHA-256 metadata
- Generate structured Build Result JSON with Xcode/Swift toolchain versions and artifact metadata
- Upload request, result, package, manifest, validation report, and Xcode build log
- Caller checkout uses read-only permissions and disables credential persistence

**CI verification:** [Run #135](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46224285553) passed both the Builder test/prototype job and the reusable caller-project Simulator build. The uploaded request artifact was 31,217 bytes; the app ZIP recorded by the result was 21,487 bytes. This is an unsigned Simulator package, not an IPA.

The reusable workflow has structured handling for unexpected runner errors and artifact upload on failure. Historical run #135 verifies the caller build; the newest repository-audit repair set is still awaiting a complete CI result.

## Repository audit and current repair status (2026-11-29)

A full source/test/docs review found and repaired the CI-breaking Tkinter dialog syntax, corrected a pagination test to model a full 100-item page, made generated-folder exclusions case-insensitive, and hardened project-path/schema validation. The audit added regression tests confirming normal named Xcode project containers (for example, Demo.xcodeproj) are included in the project tree and source submission. A prior diagnosis that these folders were hidden was incorrect; their names do not begin with a dot. Additional checks prune generated folders and symlinks from the tree/inspection, harden result validation and app-bundle metadata, normalize generated bundle identifiers, validate source commits before creating blobs, skip files exceeding the remaining submission byte budget, and request workflow-dispatch run details. Superseded same-ref CI runs are now cancelled to avoid queueing redundant full builds. Builder CI #569 completed successfully across tests, template build, validation, repository inspection, Swift sample compile/smoke, Simulator build/package, unsigned IPA build/package, artifact upload, and reusable caller Simulator build. Windows Executable Build #49 passed packaging and the 8-second process-liveness smoke. Interactive Windows GUI and live GitHub token operations remain unverified. The Windows runtime and live dispatch remain unverified.
## Docs (read before changes)

1. [Documentation index](docs/README.md) — documentation navigation
2. [AI_HANDOFF.md](docs/AI_HANDOFF.md) — project context and contributor instructions
3. [ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture and technical boundaries
4. [ROADMAP.md](docs/ROADMAP.md) — milestone checklist
5. [Repository audit](docs/REPOSITORY_AUDIT_2026-11-29.md) — audit findings

## Repository layout

- `.github/workflows/builder-ci.yml` — Builder CI pipeline
- `.github/workflows/builder-integration.yml` — reusable request/build workflow
- `builder/` — Builder scripts, configuration, samples and tests
- `builder/integration/` — request/result contracts, validators, inspect runner, and Simulator build runner
- `templates/swiftstudio-cloud-build.yml` — caller-repository workflow-dispatch template
- `docs/` — project handoff, architecture, roadmap, and IDE API contract

## Current workflow

- Trigger: push to `main` or manual dispatch
- Runner: GitHub-hosted macOS
- Checks: Python tests, integration request validation, reusable contract check, repository inspection, Swift compile/smoke run, unsigned Simulator build, app/package validation
- Artifacts: sample Simulator package/reports and unsigned device IPA/manifest/validation report/build log; reusable workflow uploads request/result and the selected target's build outputs
- Job summary: reports run outcome

## v0.8 implemented — Cloud build trigger and IDE handoff (live validation pending)

Added `templates/swiftstudio-cloud-build.yml`, a workflow-dispatch template that callers can copy into their own repository. It exposes request ID, project path (including `.` for the repository root), and optional scheme, then calls the reusable Builder for the selected Simulator or unsigned device-IPA target. Static template tests passed in [Run #143](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46224531117). The public reusable workflow reference and repository-root project path were also exercised successfully in [Run #146](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46224669410).


Added `docs/IDE_INTEGRATION_API.md` and `builder/integration/github_actions_client.py`. The Python helper supports committing multiple UTF-8 project files, triggering the caller workflow, requesting workflow-run details, reading run status and artifact metadata, downloading artifacts, and a `submit_and_dispatch()` convenience method. Unit tests use mocked GitHub API calls; they do not perform real repository writes or dispatch. A live dispatch from a separate caller repository remains unverified. The Windows IDE prototype now includes GitHub repository/branch connection, source-submission review and confirmed commits, confirmed cloud dispatch, run status and job-step inspection, job-log viewing, artifact listing/download, and artifact ZIP metadata/checksum inspection. Auto Track and read-only Sync Preview are also implemented. These UI interactions are source-reviewed and covered by tests where possible, but full interactive Windows runtime validation is still pending. The unsigned device IPA target is implemented; signing and installation remain out of scope.


## Windows IDE prototype

An early local UI prototype is available (Python/Tkinter):

```powershell
python builder/windows_ide/main.py
```

It creates starter SwiftUI projects and supports project editing, GitHub repository/branch connection, source preview and confirmed commits, confirmed cloud dispatch (Simulator or unsigned Device IPA), run/job status, selected job logs/diagnostic extraction, artifact download/ZIP inspection, Auto Track, and read-only Sync Preview. Static fallback completion is implemented. The Windows GUI remains unverified interactively; EXE CI only checks process liveness for eight seconds. GitHub network operations are worker-based; detailed progress and cancellation UI remain outstanding. See [IDE architecture](docs/IDE_ARCHITECTURE.md), [integration API](docs/IDE_INTEGRATION_API.md), and [prototype README](builder/windows_ide/README.md).

## Unsigned device IPA verification (new CI stage)

Builder CI now includes `builder/verify_device_ipa_sample.py`, which runs a real generic iOS-device Xcode build for the bundled `HelloIOS` sample with signing disabled, packages the result as an IPA, and verifies ZIP integrity, required `Payload/HelloIOS.app` entries, safe paths, manifest metadata, and SHA-256 consistency. The workflow uploads the IPA, manifest, validation report, and device build log as `swiftstudio-builder-device-ipa`. **This verification stage is CI-verified in Run #400 (linked below).** The output is unsigned and is not directly installable on a normal iPhone/iPad.


## Verified unsigned device IPA CI (2026-11-29)
- Run #400 completed successfully: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46249936336
- Confirmed generic iOS-device Xcode build with signing disabled, IPA validation, and artifact upload.
- Artifact: `swiftstudio-builder-device-ipa` (IPA, manifest, validation report, device build log).
- The IPA is unsigned and not directly installable on an ordinary iPhone/iPad.
- The Windows Cloud Build dialog now offers **Device IPA (unsigned)** and **iOS Simulator** targets (commits 606616f and 8e510b7). Cloud target selection is verified by CI Run #569; Windows interactive UI remains untested.


## Latest verified IDE update (2026-11-29)
- Cloud Build target selection (unsigned Device IPA / iOS Simulator) is CI-verified in Run #407: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250336440
- Downloaded artifact ZIPs are now inspected without extraction; manifests, bundle ID, build target, signing state, artifact size, SHA-256, and checksum/size verification status are displayed.
- Artifact-inspection helper tests and UI integration tests passed in Run #413: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46250680125
- Read-only Sync Preview (additions, updates, conservative deletion candidates) is implemented; no delete/commit action exists. Bounded binary source assets are implemented. Next priorities are UI responsiveness, workflow-file review visibility, LSP diagnosis, and gradual UI modularization. Windows runtime remains unverified.


## Swift code completion (prototype)

- Local fallback suggestions include Swift keywords/types and a starter set of SwiftUI APIs.
- Completion popup can be opened with Ctrl+Space, filtered as you type, and selected with Up/Down then Tab or Enter. Escape closes it.
- A **Check Swift LSP** button checks whether SourceKit-LSP is discoverable on the Windows machine. This is detection only: the language server is not yet connected to editor completion.
- SourceKit-LSP completion for this project's generated Xcode project/SwiftUI source remains unverified. The local fallback is not type-aware.
- CI Run #462 passed Builder tests and workflows; Windows executable Run #7 passed build/startup smoke check: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46257472251 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46257472250.


## SourceKit-LSP Windows feasibility check

Swift.org lists Windows support for SourceKit-LSP and documents Swift Toolchain installation via WinGet. This is a toolchain support statement, not yet a verified guarantee for SwiftUI/iOS Xcode project completion in SwiftStudio. A dedicated Windows Actions workflow installs the toolchain, performs JSON-RPC initialization, opens a Swift source file and requests completion. Probe #17 installed/discovered the tool and passed probe unit tests, but actual typecheck/completion failed with standard-library loading. The LSP client is not connected to the editor; static fallback remains active.


## Latest verified CI (2026-11-29)
- Builder CI #569 full success: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865223
- Windows Executable Build #49 success (packaging + 8-second process smoke only): https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46265865241


## SourceKit-LSP diagnostic remediation (2026-11-30; CI pending)
The Windows probe now uses a clean `print("hi")` typecheck file separate from the incomplete `pri` completion snippet, generates a minimal Swift Package workspace, and records `swift build` separately. SDK selection prefers a version matching the installed toolchain and otherwise uses a deterministic numeric-version fallback. The selected SDK is configured via compiler `-sdk`, `SDKROOT`, and workspace SwiftPM settings. LSP debug stderr and server notifications are retained, including initialization failure diagnostics. Client stderr is no longer discarded. Tests and docs have been updated; CI and the next real Windows Probe outcome are not yet verified. LSP remains disconnected from editor completion, with static fallback active.


## Remediation batch verification (2026-11-30)
- Builder CI #744 passed, including **198 Python unit tests** and the configured macOS sample/unsigned build checks: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46338388925
- The earlier Builder CI #738 exposed a test-only assertion mistake (`pri` is also a substring of `print`); corrected the test to assert the exact clean package source, and #744 passed.
- Windows Executable Build #173 and SourceKit-LSP Windows Probe #41 remain in progress/queued; do not claim their outcomes yet. LSP remains disconnected from editor completion.


## SourceKit-LSP Probe #41 result and follow-up (2026-11-30)
- Probe #41 failed before LSP initialization: the installed SourceKit-LSP 6.4.3 rejects the CLI flag `--log-level`. The tool's supported configuration mechanism is its config file, so the probe/client launch commands have been changed to invoke `sourcekit-lsp` without that unsupported flag. The probe writes debug logging to an isolated home config rather than altering the runner's persistent user config.
- Windows Swift 6.4.3 `swiftc -typecheck` with the discovered SDK succeeded (`exitCode=0`), confirming this clean source typecheck can resolve implicit Swift standard library use. The diagnostic module inventory did not locate Swift.swiftmodule using the currently tested paths, so that inventory is incomplete or modules are supplied through another toolchain mechanism; no missing-stdlib conclusion is drawn.
- Probe #41 `swift build` failed during Package manifest evaluation with “Missing or empty JSON output from manifest compilation”. The generated package now declares its executable product explicitly; the next Probe run will re-test this independently.
- The correction batch is in CI now; successful LSP initialize/completion has not yet been verified.


## Swift completion C8 (verification pending)
Snippet placeholder parsing retains editable ranges and cursor position. Completion acceptance selects placeholder 1; Tab advances and Shift-Tab returns. Parser tests cover nested placeholders, choices, Unicode and multiline offsets. Builder CI and Windows GUI smoke verification are pending.


## Swift completion C8 verified
Snippet placeholders now retain offsets and final cursor, with Tab/Shift+Tab navigation. Unit tests passed (225 tests); Windows GUI smoke covers replacement, placeholder selection, navigation and cursor placement. Windows Executable Build #260 passed. Builder CI #832 fully passed, including experiments, reusable Simulator build, unsigned Simulator/device IPA package validation and uploads. C9 live editor validation is next.


## Swift completion C9 — partial (CI pending)
Added a Windows Tk GUI E2E harness for project/file open, static fallback popup, simulated LSP failure/recovery, mock local-symbol candidates, popup navigation and acceptance. Windows Executable Build #262 passed all 10 scripted checks and uploaded scenario JSON. The report says no SourceKit-LSP executable was detected on the runner. Real SourceKit-LSP completion and manual desktop interaction remain unverified. Builder CI #834 passed (tests, experiments, reusable Simulator check).
