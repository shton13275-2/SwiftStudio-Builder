# SwiftStudio Builder

A GitHub Actions-based cloud build engine for the planned SwiftStudio Windows IDE.

## Status

**v0.2 project-inspection prototype.** Builder scans the workspace for Swift source files, Swift Package manifests, Xcode project containers, and Xcode workspace containers. It writes a JSON inspection report and has unit tests. If the Builder repository itself has no Swift project inputs, the inspection completes with a warning and a report (this keeps Builder CI self-testable). It does not yet compile iOS apps or produce IPA files.

## Planned IDE-to-build flow

1. Create and edit an app project in the future SwiftStudio IDE.
2. IDE pushes project sources to the app's GitHub repository.
3. A push triggers the repository workflow / reusable Builder workflow.
4. Builder runs on GitHub-hosted macOS with Xcode.
5. Build status, logs, and artifacts are returned to the IDE.

## Repository layout

- `.github/workflows/builder-ci.yml` — CI workflow and inspection artifact upload
- `builder/config.json` — Builder configuration
- `builder/run_builder.py` — project inspection entry point
- `builder/tests/` — unit tests for project detection
- `docs/ARCHITECTURE.md` — design overview
- `docs/ROADMAP.md` — planned milestones

## Current workflow

- Trigger: push to `main`, or manual run (`workflow_dispatch`)
- Runner: `macos-latest`
- Checks: Python, Swift, Xcode versions; unit tests; project inspection
- Artifact: `swiftstudio-project-inspection` containing JSON report
- Summary: writes a job summary

The next milestone is compiling a small Swift sample on the runner. iOS compilation, IPA generation, and installability validation remain future work.
