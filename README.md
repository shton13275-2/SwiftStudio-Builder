# SwiftStudio Builder

A GitHub Actions-based cloud build engine for the planned SwiftStudio Windows IDE.

## Vision

SwiftStudio is planned as a Windows-based IDE for creating Swift/iOS apps. Because Apple's build tools and SDKs require an Apple-supported environment, the project uses GitHub-hosted macOS runners for cloud builds rather than attempting to recreate Xcode or Apple's toolchain on Windows.

The intended future flow is: Windows IDE edits project → pushes source to GitHub → workflow runs Builder on macOS → build/test/validation → artifacts uploaded → IDE receives status, logs, and artifact information.

## Current status

**v0.3 Swift compile experiment completed and CI verified.** Builder detects project formats and compiles plus smoke-runs a controlled Swift sample on the macOS runner. It captures compiler/runtime diagnostics and validation in JSON; unit tests and CI succeeded in [Run #22](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555). It does **not** yet build iOS apps or create/sign/install IPA files.

Latest confirmed successful GitHub Actions run: [Run #14](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220053045).

## Documentation (read in this order when starting work)

1. **[AI_HANDOFF.md](docs/AI_HANDOFF.md)** — project vision, user constraints, current status, engineering rules, AI handoff procedure, and immediate task.
2. [ARCHITECTURE.md](docs/ARCHITECTURE.md) — system architecture, stages, boundaries, and safety.
3. [ROADMAP.md](docs/ROADMAP.md) — milestone checklist and current progress.

## Repository layout

- `.github/workflows/builder-ci.yml` — CI workflow and inspection artifact upload
- `builder/config.json` — Builder configuration
- `builder/run_builder.py` — project inspection entry point
- `builder/tests/` — tests
- `docs/AI_HANDOFF.md` — comprehensive context and working instructions for AI contributors
- `docs/ARCHITECTURE.md` — architecture and technical principles
- `docs/ROADMAP.md` — milestone checklist

## Current CI

- Trigger: push to `main`, or manual run (`workflow_dispatch`)
- Runner: GitHub-hosted macOS
- Checks: toolchain information, unit tests, project inspection
- Artifact: JSON inspection report
- Summary: GitHub Actions job summary

## Next milestone

**v0.3:** compile a small Swift sample on the macOS runner, capture diagnostics, and validate CI. Swift compilation, iOS compilation, IPA export, signing, provisioning, and installation are separate milestones and must not be described as already available.
