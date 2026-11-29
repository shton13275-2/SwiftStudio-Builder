# Repair Backlog — Audit Follow-up (2026-11-29)

This file records the audit findings and the planned repair sequence so work can be resumed later without losing scope.

## Verification status

These findings were supplied in an audit report and have **not yet been independently verified against the current source code**. The report states that 99 unit tests passed; that result is user-reported and is not treated as independently confirmed here. Before implementation, inspect the current code, tests, and latest CI. Reclassify any finding that is disproved or already fixed.

## Priority 0 — Security and core submission/build path

- [ ] **P0-1: Hidden workflow files in source submission.** Audit reports that dot-prefixed paths (especially `.github/workflows`) are excluded from IDE submission, preventing the caller workflow from being committed through the IDE. Verify selection rules and ensure required workflow files are included safely. Do not broadly remove hidden-file safeguards without checking generated/secret paths.
- [ ] **P0-2: Sensitive-looking filenames silently omitted.** Audit reports filenames containing words such as `token`, `password`, or `secret` are silently filtered (example: `TokenManager.swift`). Review false positives. Prefer explicit warning/review UX and content checks over silently omitting ordinary source files. Never commit actual secrets.
- [ ] **P0-3: Redirect/authentication handling during downloads.** Audit reports a potential risk that GitHub API authorization headers could be forwarded across redirects for log/artifact downloads. Verify the exact HTTP client behavior and redirect policy. Prevent credentials from being sent to untrusted redirect destinations; use safe redirect handling and tests. Do not log tokens.
- [ ] **P0-4: Unsigned device IPA target absent.** Add the target to the request contract and workflow; build for generic iOS device with signing disabled, validate app output, package as `Payload/<App>.app` ZIP-based `.ipa`, validate paths/contents, checksum, upload, and IDE retrieval. Signing remains out of scope.
- [ ] **P0-5: Windows runtime is unverified.** Run/record a Windows validation checklist for GUI, editor, credentials, source submission, dispatch, polling, logs, and artifacts when Windows runtime access is available. Avoid claiming live behavior from unit tests alone.

## Priority 1 — Source synchronization and artifact handling

- [ ] **P1-1: Deleted local files may remain remotely.** Design and implement safe deletion synchronization with an explicit preview and confirmation; avoid destructive changes without user review.
- [ ] **P1-2: Binary assets are not submitted.** Audit reports images and other binary files are unsupported. Implement bounded binary support if safe and compatible with Git blob creation; add tests and clear size limits.
- [ ] **P1-3: Artifact downloads may be unbounded/in-memory.** Use size limits and streaming where practical; handle errors and cleanup.
- [ ] **P1-4: Same-named artifact downloads can overwrite.** Add collision-safe naming or explicit overwrite confirmation.

## Priority 2 — Reproducibility, maintenance, and quality

- [ ] **P2-1: Builder workflow references latest main.** Consider pinning reusable workflow/tool versions to a commit or release so caller builds are reproducible. Define an update process.
- [ ] **P2-2: Runner is not pinned and timeout may be absent.** Review runner selection and set a reasonable job timeout; document trade-offs.
- [ ] **P2-3: Large monolithic `main.py`.** Split UI and orchestration into maintainable modules gradually, preserving behavior with tests.
- [ ] **P2-4: Build request execution duplicates logic.** Consolidate duplicated inspect/simulator request handling only after tests and contracts are reviewed.
- [ ] **P2-5: Builder version string duplicated.** Define one source of truth for version and ensure metadata/docs use it.
- [ ] **P2-6: UI paths have limited test coverage.** Add tests for UI helpers and orchestration; GUI smoke tests may require Windows.
- [ ] **P2-7: Documentation inconsistencies.** Resolve discrepancies between README, ARCHITECTURE, PROJECT_STATUS, ROADMAP, and AI_HANDOFF about implemented status; remove duplicate handoff lines/numbering; repair literal escaped newlines; reconcile cited CI run IDs.

## Suggested implementation sequence

1. Recheck current branch/head, source, tests, and latest CI; confirm or dismiss each finding.
2. Address P0-1 through P0-3 (submission usability and credential safety) with regression tests.
3. Implement and test P0-4 (unsigned device IPA), keeping Simulator target distinct.
4. Complete P0-5 validation when Windows is available; record what was and was not tested.
5. Handle P1 source sync and artifact UX/limits.
6. Handle P2 reproducibility, refactoring, tests, and docs cleanup.
7. Update this checklist after every completed item with commit/CI evidence; don't mark items complete based solely on code review.

## Out of scope

- Signing, Apple Developer certificates, provisioning profiles, signed export, or device-installation enablement.
- Replacing Apple Xcode/Swift tooling.
- Claiming direct installability of an unsigned IPA.

## Completion evidence format

For each checked item, add or link:
- Implementation commit
- Relevant tests and their result
- CI run URL and conclusion (if applicable)
- Runtime verification status/limitations
