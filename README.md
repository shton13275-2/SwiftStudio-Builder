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

This output is an **unsigned Simulator app package**, not a device-installable IPA. Device signing, provisioning, IPA export/install validation, and the Windows IDE are not implemented.

## v0.6 completed — Reusable integration interface

Implemented:
- Versioned JSON Schema for build requests and results
- Request validator and unit tests; supported targets are `inspect` and `simulator`
- Workspace-relative POSIX path checks (rejects absolute paths, Windows separators, and traversal segments)
- Common structured result helper
- Reusable GitHub Actions workflow `.github/workflows/builder-integration.yml`, which checks out the caller project and Builder tools, validates the request, executes inspection, and uploads request/result/inspection JSON
- CI invokes the reusable workflow with a sample request

**Current supported request target:** `inspect`. The reusable workflow validates the request, inspects the caller's project directory, creates structured result JSON with a SHA-256 for the inspection report, and uploads request/result/inspection JSON. [Run #94](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46223108792) completed successfully. The `simulator` target remains defined in the request schema but is not yet executable by the request runner.

## Docs (read before changes)

1. [AI_HANDOFF.md](docs/AI_HANDOFF.md) — project context and contributor instructions
2. [ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture and technical boundaries
3. [ROADMAP.md](docs/ROADMAP.md) — milestone checklist

## Repository layout

- `.github/workflows/builder-ci.yml` — Builder CI pipeline
- `.github/workflows/builder-integration.yml` — reusable contract-validation workflow
- `builder/` — Builder scripts, configuration, samples and tests
- `builder/integration/` — versioned request/result contracts, validator and result helper
- `docs/` — project handoff, architecture and roadmap

## Current workflow

- Trigger: push to `main` or manual dispatch
- Runner: GitHub-hosted macOS
- Checks: Python tests, integration request validation, reusable contract check, repository inspection, Swift compile/smoke run, unsigned Simulator build, app/package validation
- Artifacts: verified Simulator ZIP, app bundle, reports; reusable workflow uploads request/result/inspection JSON
- Job summary: reports run outcome

## Next milestone

Implement the reusable `simulator` target for caller projects and verify the build artifact handoff. This remains groundwork for Windows IDE integration, separate from signing/IPA research.
