# Repair Backlog — Audit Follow-up (2026-11-29)

This file records audit findings and repair evidence so work can be resumed without losing scope.

## Current verification update (2026-11-29)

- **P0-1 completed/verified:** Source selection includes eligible `.github/workflows/*.yml|yaml` files while excluding hidden files elsewhere and generated/credential paths. Tests cover inclusion/exclusion.
- **P0-2 completed/verified:** Suspicious filenames such as `TokenManager.swift` are included with a review warning; known credential files are excluded. Tests cover this.
- **P0-3 implemented/verified by code review and unit test:** Log/artifact downloads use an HTTPS-only redirect handler that strips Authorization on redirect. The unit test validates header stripping and rejection of HTTP redirects; live-network behavior remains unverified.
- **P0-4 implementation + unit CI verified:** unsigned `device_ipa` request, Xcode device build, IPA packaging/validation, metadata and upload are implemented. CI run #392 passed; actual Xcode device build in a real caller repository remains unverified.
- **P0-5 pending:** Windows GUI/runtime validation requires Windows access; not claimed.
- **P1-3 completed/CI verified:** Artifact download streams in 1 MiB chunks, enforces a 500 MB default limit, writes to a temporary file and atomically moves on completion. Regression tests passed in CI run #394.
- **P1-4 completed/CI verified:** UI prompts before replacing an existing artifact file; client refuses existing destination by default. Tests passed in CI run #394.
- **CI evidence:** [Run #394 — Builder CI](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46247504961) completed successfully. Run #393 was canceled/superseded; do not treat it as a failure or success.

## Verification status

Audit findings have been reviewed against the current code, tests, and CI where stated above. Remaining runtime limitations are explicitly identified. Historical user-reported test counts are not used as evidence.

## Priority 0 — Security and core submission/build path

- [x] **P0-1: Hidden workflow files in source submission.** Required workflow files are included safely while generated/secret paths remain excluded.
- [x] **P0-2: Sensitive-looking filenames silently omitted.** False positives are handled through review warnings; known credential files remain excluded.
- [x] **P0-3: Redirect/authentication handling during downloads.** HTTPS-only redirects and Authorization stripping; unit test covers behavior. Live-network tests remain pending.
- [x] **P0-4: Unsigned device IPA target.** Request contract and workflow support generic iOS device builds with signing disabled, IPA packaging/path validation, checksum, metadata and upload. Real caller-project Xcode build remains unverified.
- [ ] **P0-5: Windows runtime is unverified.** Run/record Windows validation for GUI, editor, credentials, source submission, dispatch, polling, logs, and artifacts when Windows runtime access is available.

## Priority 1 — Source synchronization and artifact handling

- [ ] **P1-1: Deleted local files may remain remotely.** Design and implement safe deletion synchronization with an explicit preview and confirmation; avoid destructive changes without user review.
- [ ] **P1-2: Binary assets are not submitted.** Audit reports images and other binary files are unsupported. Implement bounded binary support if safe and compatible with Git blob creation; add tests and clear size limits.
- [x] **P1-3: Artifact download size and memory handling.** Streaming in 1 MiB chunks, 500 MB default cap, temporary file, atomic replacement; regression tests passed CI #394.
- [x] **P1-4: Same-named artifact downloads can overwrite.** Client defaults to refusing existing destinations; UI explicitly asks before replacement; regression tests passed CI #394.

## Priority 2 — Reproducibility, maintenance, and quality

- [ ] **P2-1: Builder workflow references latest main.** Consider pinning reusable workflow/tool versions to a commit or release so caller builds are reproducible. Define an update process.
- [ ] **P2-2: Runner is not pinned and timeout may be absent.** Review runner selection and set a reasonable job timeout; document trade-offs.
- [ ] **P2-3: Large monolithic `main.py`.** Split UI and orchestration into maintainable modules gradually, preserving behavior with tests.
- [ ] **P2-4: Build request execution duplicates logic.** Consolidate duplicated inspect/simulator request handling only after tests and contracts are reviewed.
- [ ] **P2-5: Builder version string duplicated.** Define one source of truth for version and ensure metadata/docs use it.
- [ ] **P2-6: UI paths have limited test coverage.** Add tests for UI helpers and orchestration; GUI smoke tests may require Windows.
- [ ] **P2-7: Documentation inconsistencies.** Resolve discrepancies between README, ARCHITECTURE, PROJECT_STATUS, ROADMAP, and AI_HANDOFF about implemented status; remove duplicate handoff lines/numbering; repair literal escaped newlines; reconcile cited CI run IDs.

## Suggested implementation sequence

1. Recheck branch/head, source, tests, and latest CI.
2. Address source-submission usability and credential safety with regression tests.
3. Implement/test unsigned device IPA, keeping Simulator target distinct.
4. Complete Windows runtime validation when Windows access is available.
5. Handle safe source synchronization and binary support.
6. Address reproducibility, refactoring, tests, and documentation cleanup.
7. Update this checklist after each item with commit/CI evidence; don't mark complete from code review alone.

## Out of scope

- Signing, Apple Developer certificates, provisioning profiles, signed export, or device-installation enablement.
- Replacing Apple Xcode/Swift tooling.
- Claiming direct installability of an unsigned IPA.

## Completion evidence format

For each item, record implementation commit, relevant tests/results, CI run URL/conclusion, and runtime verification status/limitations.
