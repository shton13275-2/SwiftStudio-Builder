# Roadmap

## v0.1 — Actions scaffold
- [x] Repository created and direction agreed
- [x] Initial README exists
- [x] macOS Actions workflow
- [x] Python Builder entry point
- [x] Configuration validation
- [x] Workflow summary/logging

## v0.2 — Swift project inspection
- [x] Detect Swift source files and package manifests
- [x] Detect Xcode project/workspace containers
- [x] Report recognized project formats
- [x] Export inspection report as JSON
- [x] Add unit tests for detection
- [ ] Confirm CI workflow succeeds on GitHub Actions

## v0.3 — Swift build experiments
- Compile small Swift command-line samples on runner.
- Capture diagnostics and structured logs.
- Add test fixtures.

## v0.4 — iOS build prototype
- Investigate the Xcode and iOS SDK available on selected runner.
- Define supported project input format.
- Build a sample iOS app using available Xcode tooling.
- Validate app bundle output.

## v0.5 — Packaging and artifacts
- Package verified outputs.
- Validate package structure.
- Upload artifacts for retrieval.

## Later
- Reusable workflow/API integration for future IDE.
- IDE automatic push, build triggering, status/log/artifact retrieval.
- Research IPA generation and installation requirements; do not assume that packaging alone creates an installable app.
