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

- [x] Verify request/result/inspection JSON artifact handoff for `inspect` (Run #94)
- [x] CI success for v0.6 integration interface (Run #94)

## v0.7 — Caller-project Simulator builds (completed)
- [x] Execute `simulator` target through reusable workflow
- [x] Detect one Xcode workspace/project; prefer workspace if present
- [x] Discover schemes; auto-select a sole scheme or accept explicit scheme
- [x] Build caller project for generic iOS Simulator without signing
- [x] Validate app bundle metadata and executable
- [x] Package ZIP, manifest, package report, and SHA-256
- [x] Generate structured result with toolchain/artifact metadata
- [x] Upload request/result/build outputs, including log
- [x] CI verification confirmed (Run #135)

## v0.8 — Cloud build trigger and IDE handoff (in progress)
- [x] Add workflow-dispatch template for caller repositories (`templates/swiftstudio-cloud-build.yml`)
- [x] Inputs: request ID, project path (supports repository root `.`), optional scheme
- [x] Template calls reusable Builder Simulator workflow
- [x] Add static template tests
- [x] Verify external reusable workflow reference and root project path in CI (Run #146)
- [x] Document dispatch/status/artifact API contract (`docs/IDE_INTEGRATION_API.md`)
- [ ] Dispatch template from a separate caller repository (live test remains pending; current CI verifies the reusable workflow using an internal sample caller)
- [x] Implement reusable Python GitHub API client: multi-file source commits, workflow dispatch, run-status/artifact listing/download
- [x] Add `submit_and_dispatch()` orchestration method and mocked unit tests
- [ ] Implement source submission from Windows IDE to GitHub
- [x] Implement workflow-dispatch API helper and test payload
- [ ] Trigger workflow via GitHub API from IDE
- [x] Implement run-status API lookup helper
- [ ] Track workflow run ID/status and retrieve diagnostics in IDE
- [x] Implement artifact list/download API helpers
- [ ] Retrieve artifact metadata and download package from IDE
- [ ] Verify permissions and credential handling end-to-end
- [x] Draft Windows IDE architecture and workflow (`docs/IDE_ARCHITECTURE.md`)

## Next — External caller validation
- [ ] Run the caller workflow from a separate repository containing a real Xcode project
- [ ] Verify request submission, workflow run ID/status, artifact listing, and artifact download end-to-end
- [ ] Confirm minimal repository permissions and safe token handling for a real integration

## Windows SwiftStudio IDE — prototype started
- [x] Initial Tkinter window and toolbar
- [x] Create starter SwiftUI project locally
- [x] Basic project file tree and text editor
- [x] Save selected source file
- [x] Verify Windows IDE main module syntax in unit tests
- [x] Generate a minimal Xcode project and shared scheme from the template
- [x] Add macOS CI xcodebuild validation for the generated template
- [x] Confirm generated project xcodebuild step succeeded (Run #188)
- [x] Add editor line numbers and vertical-scroll synchronization
- [x] Add basic regex-based Swift syntax highlighting
- [x] Show cursor line and column
- [x] Add multi-file tabs\n- [x] Add nested folder/file tree\n- [ ] Add tab close/save prompts, dirty state, and safer file handling
- [ ] Connect GitHub authentication securely
- [ ] Submit source and trigger cloud build
- [ ] Show progress, diagnostics, and build results
- [ ] Retrieve artifacts

## Later — Windows SwiftStudio IDE
- [ ] Connect project to GitHub
- [ ] Submit source and trigger cloud build
- [ ] Show progress, diagnostics, and build results
- [ ] Retrieve artifacts

## Later — IPA/signing research
- [ ] Research supported Xcode archive/export flow and runner capabilities
- [ ] Identify signing and provisioning requirements
- [ ] Validate IPA archive structure and metadata if export is supported
- [ ] Confirm installation only in a supported, authorized environment
- [ ] Clearly distinguish unsigned output, signed output, and installability

## Completion rule

A milestone is complete only after implementation, tests, documentation, and CI/validation evidence are complete. A green CI run only proves the steps actually included.
