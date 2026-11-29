# SwiftStudio Builder

A GitHub Actions-based cloud build engine for the planned SwiftStudio Windows IDE.

## Status

**v0.1 scaffold created.** The current workflow validates configuration and reports the runner toolchain. It does not yet compile iOS apps or produce IPA files.

## Planned IDE-to-build flow

1. Create and edit an app project in the future SwiftStudio IDE.
2. IDE pushes project sources to the app's GitHub repository.
3. A push triggers the repository workflow / reusable Builder workflow.
4. Builder runs on GitHub-hosted macOS with Xcode.
5. Build status, logs, and artifacts are returned to the IDE.

## Repository layout

- `.github/workflows/builder-ci.yml` — current scaffold workflow
- `builder/config.json` — Builder configuration
- `builder/run_builder.py` — configuration validation entry point
- `docs/ARCHITECTURE.md` — design overview
- `docs/ROADMAP.md` — planned milestones

## Current workflow

- Trigger: push to `main`, or manual run (`workflow_dispatch`)
- Runner: `macos-latest`
- Checks: Python, Swift, Xcode version reporting; configuration validation
- Summary: writes a job summary

See the roadmap for planned Swift compilation, iOS build experiments, packaging, and artifact handling.
