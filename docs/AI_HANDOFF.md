# SwiftStudio Builder — AI Handoff & Project Rules

> Read this file first when a new AI assistant starts work on this repository. It is the authoritative project context and working agreement. Then read `README.md`, `docs/ARCHITECTURE.md`, and `docs/ROADMAP.md` before making changes.

## 1. Project identity

- Repository: https://github.com/shton13275-2/SwiftStudio-Builder
- Name: SwiftStudio Builder
- Default branch: `main`
- Product vision: a cloud build engine that will power a future Xcode-like Swift/iOS development IDE on Windows, called SwiftStudio.
- The IDE is not being built in this repository yet. This repository focuses on Builder (the remote build/test/packaging service and workflow).
- User environment: Windows PC, no Mac available; GitHub Actions macOS runners are the intended Apple-toolchain environment.
- User is a coding beginner and prefers AI to implement/review changes directly, with concise, plain-language explanations and verifiable results. Avoid requiring the user to hand-edit code or run commands locally when a GitHub-based workflow can do it.

## 2. Core goal and intended experience

Eventually the user should be able to use a Windows SwiftStudio IDE to create/edit a Swift or iOS app project, press Build, and have the cloud system:

1. Push/commit the project to its GitHub repository.
2. Trigger a build workflow on GitHub Actions.
3. Select a macOS runner with available Apple tools.
4. Build and test using Apple's supported tools (primarily Xcode/Swift toolchain; do not recreate compilers).
5. Collect clear logs, diagnostics, build status, and outputs.
6. Validate outputs before calling them usable/installable.
7. Upload build artifacts.
8. Let the future IDE retrieve status, logs, and artifact links.

The long-term aspiration includes producing IPA files. An IPA being generated does **not** automatically mean it is signed, provisioned, or installable. Signing/provisioning/device compatibility requirements must be researched and validated separately. Never claim installability unless the exact output is checked against required conditions.

## 3. What Builder is and is not

### Builder is
- A cloud-side build engine / workflow and automation layer.
- A staged pipeline with explicit input validation, build/test steps, diagnostics, artifact validation, and artifact upload.
- Separate from the future Windows IDE interface.

### Builder is not (at this stage)
- A Windows compiler for Apple platforms.
- A replacement for Xcode, Apple SDKs, Swift compiler, or Apple's signing system.
- A completed iOS/IPA builder.
- A signing/provisioning bypass or guarantee of device installation.

## 4. User constraints and communication

- Work from confirmed repository contents and current GitHub Actions results, not guesses.
- State clearly what has actually been implemented, what is planned, and what is unverified.
- Prefer free/available GitHub Actions features and existing Apple tools; check current limits/availability when decisions depend on them.
- User has no Mac; avoid instructions that depend on local Xcode/macOS.
- User is beginner: explain technical terms briefly and keep next steps concrete.
- When possible, make repository changes directly and commit them rather than providing long code snippets for manual copy/paste.
- Do not ask the user to repeat project context already documented here.
- Avoid adding unnecessary dependencies or complex infrastructure.

## 5. Engineering principles

1. **Documentation-first:** read the project docs before coding; update documentation with each meaningful implementation change.
2. **Incremental, testable milestones:** implement the smallest useful feature, add tests, run CI, inspect logs, and only then move on.
3. **Truthful status:** CI green proves only the checks that ran; it does not prove iOS builds, IPA creation, signing, or installation if those steps were not part of the workflow.
4. **Use native Apple tools:** invoke Swift/Xcode tools on macOS runners rather than attempting to reimplement them.
5. **Separation of concerns:** keep Builder logic, workflow orchestration, project configuration, and future IDE UI separate.
6. **Safe defaults:** least-privilege workflow permissions; validate user/project paths; do not execute untrusted project code outside the intended runner/workflow context; avoid leaking secrets into logs.
7. **Output validation:** inspect and validate artifacts before describing them as valid or installable.
8. **Reproducibility:** document runner/tool versions and use predictable configuration; avoid relying on undocumented runner behavior.
9. **Compatibility and scope:** preserve the current working stage and avoid premature complexity. Prefer explicit supported inputs over trying to handle every project format at once.
10. **No speculative claims:** verify via repository files, Actions logs, or official documentation for external technical claims.

## 6. Current implementation (verified repository state)

Current stage: **v0.5 Simulator app packaging/validation implemented; CI confirmation pending**.

Repository currently includes:
- `.github/workflows/builder-ci.yml`: CI workflow triggered by pushes to `main` and manual dispatch; uses a GitHub-hosted macOS runner; checks tool versions, runs unit tests, inspects the repository, compiles and smoke-runs a controlled Swift sample, uploads JSON reports and the sample executable, and writes a job summary.
- `builder/config.json`: Builder configuration; current mode is inspection.
- `builder/run_builder.py`: scans workspace for Swift source files and common project inputs; recognizes Swift Package manifest (`Package.swift`), Xcode project (`.xcodeproj`), and Xcode workspace (`.xcworkspace`); creates JSON inspection output; guards configured paths so project/output paths stay within workspace.\n- `builder/compile_swift.py`: compiles a committed, controlled sample using `swiftc`, smoke-runs the executable, and records compiler version, compile/run stdout/stderr, exit codes, and output validation in JSON.\n- `builder/samples/hello.swift`: deterministic compile-test sample.\n- `builder/tests/test_compile_swift.py`: tests compile-report behavior with mocked subprocess and checks workspace output-path guard.\n- CI Run #22 verified the real macOS compile and smoke run successfully: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555. Artifact uploaded: inspection JSON, compile JSON, and executable.\n- v0.4 adds a minimal SwiftUI sample Xcode project, shared scheme, `builder/build_ios_sample.py`, mocked unit tests, and a workflow step for an unsigned generic iOS Simulator build. CI Run #37 verified the actual simulator build and app bundle checks successfully: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220695328. Artifact uploaded: reports, Swift sample executable, and simulator .app bundle.
- `builder/tests/test_inspection.py`: tests for inspection/detection.
- `.gitignore`: excludes generated build output and Python cache files.
- `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`: architecture and staged plan.

**Confirmed:** v0.3 sample compilation and smoke run passed on macOS runner (CI Run #22). v0.4 iOS Simulator build experiment succeeded in real CI Run #37. IPA export, device signing, provisioning, physical installation, reusable workflow/API integration, Windows IDE, and IDE build-result integration remain future work.

## 7. Latest verified CI

GitHub Actions run #14, commit `92b6b2e07165c6c01a27ce1ed465fc4d288b4554`, completed with **success**. The previous failure was caused by detection order treating `Package.swift` as a generic Swift file before identifying it as a package manifest; that was corrected.

Run link: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220053045

Interpretation: this green run verifies the current workflow's inspection tests and checks. It does not verify compilation or IPA generation.

## 8. Development workflow for any AI

Before changing code:

1. Read this handoff, README, architecture, and roadmap.
2. Inspect current source/config/workflow files and GitHub Actions latest status.
3. Identify the exact milestone/task and the smallest scope.
4. Confirm any external tool/runner behavior from official documentation if relevant.
5. Avoid overwriting unrelated user/repository changes.

During implementation:

1. Implement one coherent feature at a time.
2. Add/update tests for behavior.
3. Update relevant docs and roadmap checkboxes/status.
4. Keep logs useful and avoid secrets.
5. Use clear commit messages.

After implementation:

1. Trigger or confirm GitHub Actions CI.
2. Check the run to completion; inspect logs if failed.
3. Fix failures and rerun as needed.
4. Report commit, files changed, tests/results, limitations, and next milestone.
5. Do not call a milestone complete while required CI or validation is pending/failing.

## 9. Roadmap (high-level)

- **v0.1 — CI scaffold:** completed.
- **v0.2 — Project inspection:** implemented; latest CI success confirmed.
- **v0.3 — Swift compile experiment:** compile a small Swift command-line/sample target on macOS runner; collect diagnostics and structured results; add tests/fixtures.
- **v0.4 — iOS build prototype:** determine a supported project input format and runner/Xcode availability; build a minimal sample iOS app; validate app bundle output.
- **v0.5 — Artifact pipeline:** validate/package supported outputs and upload; report artifact metadata and retrieval link.
- **Later — Reusable Builder + IDE integration:** design reusable workflow/API; future IDE pushes sources, triggers workflow, reads status/logs, and retrieves artifacts.
- **Later — IPA investigation:** investigate export/archive path, signing/provisioning requirements, and installation validation. Do not assume this is achievable just because the runner can compile an app.

The detailed roadmap in `docs/ROADMAP.md` is the status checklist; update it when work progresses.

## 10. Immediate next task

Start v0.3 with a minimal, controlled Swift compile experiment on the macOS runner. First inspect the existing CI workflow and design the smallest sample test that can compile without requiring iOS signing or credentials. Make compilation an explicit CI step, capture compiler output and exit status, add tests/documentation where appropriate, and verify the workflow is green before moving to iOS-specific work.

## 11. AI handoff response expectations

When a new AI is asked to continue:
- Acknowledge the repository and current stage briefly.
- Confirm the latest Actions run from GitHub, not just this document.
- Tell the user the current next milestone.
- Proceed with implementation only after understanding the existing code/docs and task.
- Keep this document updated if the current status or direction changes.
