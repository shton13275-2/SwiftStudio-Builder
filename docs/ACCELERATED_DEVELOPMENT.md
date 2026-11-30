# Accelerated Development Mode

## Purpose
Reduce avoidable waits and repetitive work while preserving evidence-based quality. This policy applies on the active feature branch and does not authorize merging to `main`.

## Work batching
- Plan a coherent feature batch with explicit scope and acceptance checks before implementation.
- Implement related parser, renderer, UI, tests, and docs together where practical.
- Continue through independent tasks without asking the user to choose each next step.
- Pause only for a blocker, risky irreversible action, conflicting requirements, or a decision that genuinely needs user input.

## Verification tiers
1. **Fast checks during implementation:** focused unit tests and static checks for changed modules.
2. **Batch gate:** all relevant unit tests, GUI smoke checks where available, and code review for the change group.
3. **Full gate before release candidate:** Builder CI, Windows EXE build, package/artifact validation, and review of limitations.

Do not mark a check as passed unless its output or workflow conclusion was actually inspected. When a failure occurs, fix it and rerun the relevant gate before continuing.

## CI efficiency
- Builder CI push triggers are scoped to source, requirements, and CI workflow files; docs-only changes do not launch the full macOS build.
- Python unit tests run in a separate job in parallel with build/package checks.
- Windows EXE workflow retains source/workflow path filters.
- Concurrency cancellation is enabled for superseded runs on the same ref.
- Manual workflow dispatch remains available for deliberate full checks.

## Parallel work
- Parallelize only independent tasks.
- Assign overlapping files to a single task; avoid simultaneous edits to the same file.
- Integrate and inspect the combined diff before full validation.

## Prioritization
1. Release-blocking defects and security issues.
2. Required v1.0 functionality and stability.
3. Existing-feature completion and UX improvements.
4. Nice-to-have features, deferred unless they do not delay release.

## Release boundary
Avoid adding new scope during the release path. Features not required for the agreed Windows stable release go to post-v1.0 backlog. Never skip regression checks, documentation updates, CI review, or user-visible limitations to create a faster appearance of progress.
