# Roadmap

See [AI_HANDOFF.md](AI_HANDOFF.md) for project rules and current context.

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
- [x] Add confirmed workflow-dispatch UI to the Windows prototype (live dispatch remains pending)
- [ ] Dispatch template from a separate caller repository (live test remains pending)
- [x] Implement Python GitHub API client for multi-file commits, dispatch, run status, and artifact APIs
- [x] Add submit_and_dispatch orchestration and mocked unit tests
- [x] Add GitHub repository/branch selection to the connection dialog (branch list retrieved via API)\n- [x] Connect source submission preview and confirmed GitHub source commit to the Windows IDE (workflow dispatch remains pending)
- [ ] Show run progress, diagnostics, and build results in the IDE
- [ ] Retrieve build artifacts from the IDE
- [ ] Verify permissions and credential handling end-to-end

## Windows SwiftStudio IDE — prototype

- [x] Initial Tkinter window and toolbar
- [x] Create starter SwiftUI project locally
- [x] Open project and browse nested file tree
- [x] Open multiple files in separate tabs
- [x] Save active editor tab
- [x] Add Save All
- [x] Show unsaved-change markers on tabs
- [x] Close active tab with save/discard/cancel prompt
- [x] Confirm unsaved changes before switching projects or closing the app
- [x] Distinguish same-named files by showing project-relative paths in tabs
- [x] Destroy old tab frames when replacing the open project
- [x] Add line numbers, synchronized scrolling, basic Swift highlighting, and cursor position
- [x] Add CI checks for Python syntax and editor action structure
- [ ] Run and visually validate the Tkinter app on Windows
- [x] Add GitHub repository connection dialog and repository-access verification
- [x] Store tokens only through the verified Windows Credential Manager backend
- [ ] Validate the connection flow on an actual Windows desktop
- [x] Implement safe text-source file selection module with size/file limits and exclusions
- [x] Add source submission preview, destination/file-count/size display, commit message, and explicit upload confirmation\n- [x] Submit project source with explicit confirmation (dispatch and cloud build still pending)
- [ ] Show cloud build progress, diagnostics, and results
- [ ] Retrieve artifacts

## Later — IPA/signing research

- [ ] Research supported Xcode archive/export flow and runner capabilities
- [ ] Identify signing and provisioning requirements
- [ ] Validate IPA archive structure and metadata if export is supported
- [ ] Confirm installation only in a supported, authorized environment
- [ ] Clearly distinguish unsigned output, signed output, and installability

## Completion rule

A milestone is complete only after implementation, tests, documentation, and CI/validation evidence are complete. A green CI run only proves the steps actually included.
