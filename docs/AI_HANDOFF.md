# SwiftStudio Builder — AI Handoff & Project Rules

Read this file, then `README.md`, `docs/ARCHITECTURE.md`, and `docs/ROADMAP.md` before making repository changes.

## 1. Project identity

- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Default branch: `main`
- Product vision: cloud build backend for a future Xcode-like SwiftStudio IDE on Windows.
- This repository currently develops Builder, not the Windows IDE itself.
- User has Windows and no Mac; GitHub Actions macOS runners are the Apple-toolchain environment.
- User is a beginner coder; implement directly when possible and explain in plain language. Avoid requiring local command-line work.

## 2. Intended future workflow

Windows IDE edits Swift/iOS project → submits source to GitHub → starts cloud workflow → macOS runner uses Apple tools → build/tests/diagnostics → validates and uploads outputs → IDE receives status/log/artifact metadata.

IPA is a long-term goal, not current functionality. IPA generation alone does not establish signing, provisioning, compatibility, or installability.

## 3. Current verified stage

**v0.5 — Simulator package validation and artifact upload: completed.**

Verified Actions:
- [Run #22 — Swift compile and smoke run](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555)
- [Run #37 — iOS Simulator build and app bundle validation](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220695328)
- [Run #46 — v0.5 package validation and artifact upload](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220821562)

Run #46 completed successfully. All job steps succeeded, including tests, inspection, Swift compile/smoke run, Simulator build, package validation, and artifact upload. Uploaded artifact: `swiftstudio-builder-v0.5-package` (33,768 bytes at verification). It is a verified unsigned Simulator app package with reports/manifest/checksum, not a device IPA.

## 4. v0.6 current state (completed)

Implemented:
- `builder/integration/build_request.schema.json` and `build_result.schema.json`
- Strict request validator, sample request, and validator tests
- CI validator step
- Structured result helper and unit tests
- Reusable workflow `.github/workflows/builder-integration.yml` for request validation/result JSON upload
- Main CI invokes reusable workflow with a sample request

The reusable workflow checks out both the caller project and Builder tools. It validates the request, executes the supported `inspect` target, emits structured result and inspection JSON, and uploads the files. [Run #94](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46223108792) passed the full CI pipeline and reusable inspection job. The `simulator` target is not executable through the request runner yet.\n\nNext milestone (v0.7): implement scheme discovery/selection and unsigned caller-project Simulator builds, then package/validate outputs and verify artifact handoff in CI.

## 5. Implemented components

- `.github/workflows/builder-ci.yml`: push/manual workflow, macOS runner, tests, contract check, inspection, Swift compile/smoke, unsigned Simulator build, package validation/upload, job summary.
- `.github/workflows/builder-integration.yml`: callable workflow for request validation, project inspection, structured result generation, and JSON artifact upload.
- `builder/run_builder.py`: inspect Swift files and common Swift/Xcode project inputs, JSON report, workspace safeguards.
- `builder/compile_swift.py`: compile controlled sample and smoke-run; record toolchain, outputs and exit status.
- `builder/build_ios_sample.py`: build committed SwiftUI sample for generic iOS Simulator without signing; validate app bundle.
- `builder/package_simulator_app.py`: validate app bundle, ZIP, archive contents/path safety, manifest/checksum/report.
- `builder/integration/`: versioned contracts, validator, request execution, structured result validation/helper and sample.
- `builder/tests/`: automated tests.

## 6. What is not implemented or verified

- Windows SwiftStudio IDE UI/editor
- IDE-to-GitHub source submission workflow
- IDE-triggered build and result retrieval
- Reusable workflow `simulator` target and caller-project compilation (v0.7)
- IPA export
- device signing/provisioning
- physical iPhone installation validation

Do not describe the Simulator ZIP as an IPA or device-installable app.

## 7. Working rules

1. Read project documentation and inspect current repo/Actions state before changes.
2. Use confirmed facts and current CI logs; avoid speculation.
3. Implement one small milestone at a time.
4. Add/update tests.
5. Update README, architecture, handoff, and roadmap when status changes.
6. Use native Apple tools on macOS runners.
7. Keep permissions least-privilege, validate paths/inputs, avoid exposing secrets.
8. Check Actions to completion, inspect logs on failure, and only then mark milestones complete.
9. Report commit, changed files, validation evidence, and limitations clearly.

## 8. Handoff expectations

When continuing this repository:
- Confirm latest Actions status from GitHub.
- Read README, architecture, and roadmap.
- Work on current milestone.
- Keep this document synchronized with actual implementation and verified results.
