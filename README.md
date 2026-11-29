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

This output is an **unsigned Simulator app package**, not a device-installable IPA. Device signing, provisioning, IPA export/install validation, reusable workflow integration, and the Windows IDE are not implemented yet.

## v0.6 progress — Integration contracts

Added versioned JSON Schema files for build requests and results, a Python request validator, a sample request, and unit tests. CI now runs the request validator as part of the workflow. The validator currently accepts only the `inspect` and `simulator` targets and rejects unexpected fields and workspace-escaping paths.

The integration contract is in `builder/integration/`. CI validation for this new work is currently pending; do not treat v0.6 as complete yet.

## Docs (read before changes)

1. [AI_HANDOFF.md](docs/AI_HANDOFF.md) — project context and contributor instructions
2. [ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture and technical boundaries
3. [ROADMAP.md](docs/ROADMAP.md) — milestone checklist

## Repository layout

- `.github/workflows/builder-ci.yml` — CI pipeline
- `builder/` — Builder scripts, configuration, samples and tests
- `builder/integration/` — versioned request/result contracts and validator
- `docs/` — project handoff, architecture and roadmap

## Current workflow

- Trigger: push to `main` or manual dispatch
- Runner: GitHub-hosted macOS
- Checks: Python tests, integration request validation, repository inspection, Swift compile/smoke run, unsigned Simulator build, app/package validation
- Artifacts: verified Simulator ZIP, app bundle, and reports (per workflow upload configuration)
- Job summary: reports run outcome

## Next milestone

Finish v0.6 by implementing and testing the common result-generation/reporting layer, then design and verify a reusable workflow interface. This remains groundwork for Windows IDE integration, separate from signing/IPA research.
