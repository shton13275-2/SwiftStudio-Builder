# SwiftStudio Builder — AI Handoff & Project Rules

Read this file, then `README.md`, `docs/ARCHITECTURE.md`, and `docs/ROADMAP.md` before making repository changes.

## 1. Project identity

- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Default branch: `main`
- Product vision: cloud build backend for a future Xcode-like SwiftStudio IDE on Windows.
- This repository currently develops Builder, not the Windows IDE itself.
- User has Windows and no Mac; GitHub Actions macOS runners are the Apple-toolchain environment.
- User is a beginner coder; implement directly when possible and explain in plain language. Avoid requiring local command-line work.

## 2. Intended future workflow

Windows IDE edits Swift/iOS project → submits source to GitHub → starts cloud workflow → macOS runner uses Apple tools → build/tests/diagnostics → validates and uploads outputs → IDE receives status/log/artifact metadata.

IPA is a long-term goal, not current functionality. IPA generation alone does not establish signing, provisioning, compatibility, or installability.

## 3. Current verified stage

**v0.5 — Simulator package validation and artifact upload: completed.**

Verified Actions:
- [Run #22 — Swift compile and smoke run](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555)
- [Run #37 — iOS Simulator build and app bundle validation](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220695328)
- [Run #46 — v0.5 package validation and artifact upload](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220821562)

Run #46 completed successfully. All job steps succeeded, including tests, inspection, Swift compile/smoke run, Simulator build, package validation, and artifact upload. Uploaded artifact: `swiftstudio-builder-v0.5-package` (33,768 bytes at verification). It is a verified unsigned Simulator app package with reports/manifest/checksum, not a device IPA.

## 4. Current verified state (v0.7 completed)

v0.6 request/result contracts and validation are implemented.

v0.7 reusable caller-project Simulator builds are implemented and verified in [Run #135](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46224285553). The workflow:
- Checks out caller project and Builder tools with credential persistence disabled
- Validates the request, including optional scheme
- Detects a single Xcode workspace/project and shared scheme
- Builds unsigned for generic iOS Simulator
- Validates app bundle metadata/executable
- Packages ZIP, manifest, checksum and validation report
- Emits structured Build Result JSON with Xcode/Swift versions and artifact metadata
- Uploads request/result and build outputs

The CI caller sample build was successful. The uploaded request artifact was 31,217 bytes; the app ZIP was 21,487 bytes. The output is for iOS Simulator only, not a physical-device IPA.

Latest follow-up commits add structured exception handling and artifact upload even when builds fail. CI verification for those refinements is pending.

## 5a. v0.8 initial implementation (in progress)

- `templates/swiftstudio-cloud-build.yml` is a caller-repository workflow-dispatch template with request ID, project path, and optional scheme inputs. It calls the reusable Simulator workflow.
- Request validation accepts `project_path: "."` for the repository root.
- Static tests validate template call/input presence and root-path request validation.
- Separate caller-repository dispatch has not yet been verified. The Windows IDE now includes source-file preview and confirmed upload/commit. API dispatch, run status/log retrieval, and artifact download remain future work. The Windows GitHub connection dialog now retrieves and presents repository branches and stores the selected branch in session state; the actual Tkinter runtime is not yet tested on Windows.

Next: add workflow dispatch confirmation, dispatch from the Windows IDE, poll run status, show diagnostics, and download artifacts. The source-submit UI previews the selected file list, destination branch, count and total size; upload requires explicit confirmation. The Cloud Build UI collects workflow filename, repository project path, optional scheme and request ID, then dispatches only after a separate confirmation. Branch chooser is available after repository verification. Windows runtime testing is pending.
## 5. Implemented components

- `.github/workflows/builder-ci.yml`: push/manual workflow, macOS runner, tests, contract check, inspection, Swift compile/smoke, unsigned Simulator build, package validation/upload, job summary.
- `.github/workflows/builder-integration.yml`: callable workflow for validated caller-project Simulator builds and result/artifact upload.
- `templates/swiftstudio-cloud-build.yml`: workflow-dispatch template for caller repositories.
- `builder/run_builder.py`: inspect Swift files and common Swift/Xcode project inputs, JSON report, workspace safeguards.
- `builder/compile_swift.py`: compile controlled sample and smoke-run; record toolchain, outputs and exit status.
- `builder/build_ios_sample.py`: build committed SwiftUI sample for generic iOS Simulator without signing; validate app bundle.
- `builder/package_simulator_app.py`: validate app bundle, ZIP, archive contents/path safety, manifest/checksum/report.
- `builder/integration/`: versioned contracts, validator, inspection runner, Simulator build runner, result helper and sample.
- `builder/tests/`: automated tests, including mocked GitHub API client coverage.\n- `builder/integration/github_actions_client.py`: GitHub REST client for source commits, workflow dispatch, run/artifact APIs.\n- `docs/IDE_INTEGRATION_API.md`: REST API and credential/permission contract for planned IDE integration.

## 6. Implemented API client and remaining work

`builder/integration/github_actions_client.py` now includes multi-file source commit, `submit_and_dispatch()` orchestration, workflow dispatch, run lookup, artifact listing, and artifact download. Unit tests mock API calls; they validate payloads and ordering but do not prove live API permissions or a separate-repository dispatch.

Still not implemented or verified:
- Actual Windows desktop runtime test for the Tkinter UI and GitHub connection/upload flow
- Live dispatch from a separate caller repository and end-to-end status/artifact retrieval
- Windows token storage/authentication validated on the user's machine
- IPA export
- device signing/provisioning
- physical iPhone installation validation

Do not describe the Simulator ZIP as an IPA or device-installable app.

## 7. Working rules

1. Read project documentation and inspect current repo/Actions state before changes.
2. Use confirmed facts and current CI logs; avoid speculation.
3. Implement one small milestone at a time.
4. Add/update tests.
5. Update README, architecture, handoff, and roadmap when status changes.
6. Use native Apple tools on macOS runners.
7. Keep permissions least-privilege, validate paths/inputs, avoid exposing secrets.
8. Check Actions to completion, inspect logs on failure, and only then mark milestones complete.
9. Report commit, changed files, validation evidence, and limitations clearly.

## 8. Handoff expectations

When continuing this repository:
- Confirm latest Actions status from GitHub.
- Read README, architecture, and roadmap.
- Work on current milestone.
- Keep this document synchronized with actual implementation and verified results.


## Latest progress — v0.8 integration client and IDE planning

- The GitHub API client implements multi-file source commits, workflow dispatch, run status, artifact listing/download, and `submit_and_dispatch()`; its mocked unit tests are covered by CI.
- The latest six CI runs covering the recent integration-client and documentation commits were checked on 2026-11-29; both the Builder experiments job and reusable Simulator caller-build check completed successfully for each.
- These CI runs validate the internal sample caller and reusable workflow. They do **not** prove that a dispatch from a separate caller repository or a real API source submission works end-to-end.
- Added `docs/IDE_ARCHITECTURE.md` as a draft describing the proposed Windows IDE workflow, UI layout, security boundaries, and first prototype scope. No Windows IDE UI is implemented yet.
- The next meaningful validation needs a separate repository with a real Xcode project and appropriately scoped GitHub permissions. Do not create a repository, push user files, or use credentials without explicit authorization.
- Current build artifact remains an unsigned iOS Simulator app ZIP, not a device-installable IPA.


## Windows IDE prototype progress (2026-11-29)

- Added a first Tkinter UI scaffold under `builder/windows_ide/`.
- The prototype supports creating a local SwiftUI starter project, opening a project folder, showing a basic file tree, editing text, and saving the selected file.
- Starter templates are isolated in `project_templates.py`; unit tests cover template output and project-name validation.
- Cloud Build dialog is wired to GitHub workflow dispatch. It requires an open project and connected repository/branch, previews workflow filename, project path, optional scheme and request ID, and requires explicit confirmation. Run tracking/artifact UI is not implemented.
- Run locally on Windows with Python/Tkinter: `python builder/windows_ide/main.py`.
- This is an early prototype; Windows runtime validation, workflow polling, run diagnostics, and artifact download remain unimplemented.


## Latest progress — buildable project template

- Project generation now creates two SwiftUI source files, a minimal Xcode project file, and a shared scheme.
- Added the Windows IDE template validation script; CI runs it on macOS and compiles the generated starter with Xcode for iOS Simulator, with code signing disabled.
- Added unit assertions for the project and scheme structure.
- Generated starter project xcodebuild validation succeeded in Run #188 (the overall run was still completing other jobs when checked). Do not claim Windows desktop runtime testing has been completed; the UI has not been validated on Windows.
- Simulator output remains unsigned and is not a device-installable IPA.


## Latest correction — Windows IDE Python syntax

- Fixed an invalid escaped-newline block in the New Project dialog's project-name validation.
- Added a unit test that compiles the Windows IDE main module source to catch syntax errors without launching a graphical window.
- The test and generated-template Xcode build steps passed in the latest observed CI run (#194); remaining workflow jobs were still running when checked.


## Latest Windows editor milestone

- Enhanced Tkinter editor with a line-number gutter, synchronized vertical scrolling, horizontal scrollbar, basic regex-based Swift highlighting (keywords/common types/numbers/strings/comments), and cursor line/column indicator.
- Added pure helper tests for line-number text and token detection, plus main-module syntax compilation.
- This remains an early editor, not a full IDE: no multi-file tabs, language server, completion, diagnostics, or debugger. Regex highlighting is approximate.
- Windows UI runtime has not yet been tested on a Windows machine. Cloud Build remains a placeholder button in the UI.


## Latest Windows editor milestone — multi-file tabs, safe saves, and nested tree

- The Tkinter editor supports multiple tabs, nested project tree navigation, per-tab line numbers, basic regex Swift highlighting, and cursor position.
- Added modified-state tracking; modified tabs show an asterisk. Tab titles use project-relative paths to distinguish files with identical basenames.
- Added Save All and a close-active-tab action with save/discard/cancel confirmation.
- Switching projects or closing the application prompts before discarding unsaved changes.
- Replacing a project cancels pending highlight callbacks and destroys old tab frames.
- Added AST-based CI checks for editor syntax and the presence of save/close/dirty-confirmation actions.
- Latest CI should be checked before claiming this milestone is validated. CI does not run the Tkinter UI on a Windows desktop; actual Windows visual/runtime testing remains pending.


## Latest progress — GitHub connection prototype

- Added a **Connect GitHub** dialog to the Windows Tkinter UI. It accepts a repository in `owner/name` format and a masked fine-grained personal access token.
- The UI verifies repository access through `GET /repos/{owner}/{repo}` before accepting the connection.
- Added `builder/windows_ide/credential_store.py`; it uses Python keyring only when the active backend is Windows Credential Manager and rejects other platforms/backends.
- Added `requirements-windows.txt` for the optional keyring dependency.
- Added tests for repository validation and credential-store backend restrictions.
- Source submission is wired to the Windows UI: Save All runs, a preview lists selected paths and destination branch plus count/size, the user sets a commit message, and an explicit confirmation is required before GitHub commit. Preview warns that remote paths may be overwritten and automatic secret filtering is not perfect. The UI branch chooser loads branches after repository verification. Actual Windows runtime/token testing is still pending. The helper filters likely secrets, hidden/generated folders, symlinks, binaries and oversized files; tests are in `builder/tests/test_source_submission.py`.
- Do not request or paste the user's token into chat. The token should be created by the user in GitHub and entered only in the local masked UI field.


## Latest UI cloud-dispatch addition (2026-11-29)

- The Cloud Build toolbar opens a preparation dialog when a project and GitHub repository/branch are connected.
- It collects workflow filename, repository-relative project path, optional scheme, and a generated request ID. It validates path traversal and requires explicit confirmation before dispatching `workflow_dispatch`.
- The selected branch must already contain the workflow file (default filename `swiftstudio-cloud-build.yml`); copy the caller template to `.github/workflows/` and commit it before dispatching.
- Dispatch acceptance is shown, but the UI does not yet identify/poll the resulting run or retrieve artifacts. Real dispatch and Windows GUI runtime have not been tested. The latest commit's combined status endpoint returned no statuses, so CI is not confirmed for this change.
