# SwiftStudio Builder Architecture

Current project goal, progress, scope exclusions, and acceptance criteria are summarized in [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Goal and boundary

Builder is the cloud build engine for the planned Windows SwiftStudio IDE. Windows IDE will create/edit Swift projects and submit them to GitHub; Builder uses GitHub-hosted macOS runners and Apple's native Swift/Xcode tools.

Builder is not a replacement for Xcode, Swift compiler, Apple SDKs, or signing infrastructure.

## Intended future flow

```
Windows SwiftStudio IDE
  -> project files/repository
  -> versioned build request
  -> workflow trigger or reusable workflow
  -> macOS runner + Apple toolchain
  -> build, tests, diagnostics
  -> output validation
  -> packaging and artifact upload
  -> versioned result metadata back to IDE
```

## Implemented and CI-verified through v0.5

- Workspace inspection: Swift files, Package.swift, Xcode project/workspace detection, JSON report, workspace path checks.
- Swift compiler experiment: compile a controlled sample and smoke-run it; capture toolchain, outputs, exit codes, and report.
- iOS Simulator prototype: minimal SwiftUI Xcode sample built for generic iOS Simulator without signing; app bundle checks.
- Packaging: validate app bundle and ZIP contents, reject unsafe paths, generate manifest and SHA-256, upload package and reports.

Evidence:
- [Run #22 — Swift compile/smoke run](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555)
- [Run #37 — Simulator app build](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220695328)
- [Run #46 — package validation/upload](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220821562)

The verified v0.5 package is an unsigned iOS Simulator app package. It is not a device IPA and does not prove device installation.

## v0.6 — Reusable integration interface (completed)

Versioned JSON Schema files under `builder/integration/` define build request/result contracts. Requests include schema version, request ID, target, workspace-relative project path, and an optional scheme. Validation rejects unknown fields and unsafe paths. Results include status, diagnostics, toolchain metadata, and artifact details.

## v0.7 — Caller-project Simulator builds (completed and verified)

The reusable workflow `.github/workflows/builder-integration.yml` checks out the caller source and Builder tools with `persist-credentials: false`, validates the request, and executes the supported target.

For `simulator`, Builder:
- Detects one Xcode workspace/project (prefers a single workspace; otherwise a single project)
- Discovers schemes and selects the sole scheme or the requested scheme; multiple schemes without a selection are reported as an error
- Builds for generic iOS Simulator with signing disabled
- Validates app bundle Info.plist, bundle ID, and executable
- Packages the app as ZIP, creates manifest and validation report, and computes SHA-256
- Emits Build Result JSON with toolchain versions and artifact metadata
- Uploads request, result, package, manifest, report, and build log; upload is configured to run even after build failure

**Verification:** [Run #135](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46224285553) passed both the full Builder CI job and the reusable Simulator build job. The reusable workflow built the repository's sample caller project and uploaded a 31,217-byte artifact. The contained Simulator ZIP was 21,487 bytes. Xcode 26.6 and Swift 6.3.3 were recorded in the result.

Run #135 verifies structured runner-exception handling and upload-on-failure configuration.

## v0.8 — Cloud build trigger and IDE handoff (in progress)

The caller workflow template in `templates/swiftstudio-cloud-build.yml` accepts request ID, project path, and optional scheme, and calls the reusable Simulator workflow. The project path validator accepts repository root (`.`) and rejects unsafe path forms; the JSON Schema is aligned with validator rules.

The Tkinter prototype now connects to a GitHub repository, selects a branch, previews and confirms source commits, and dispatches cloud builds after explicit confirmation. Dispatch requests run details and displays the run ID/URL if returned. Source must already be committed to the selected branch and the caller workflow must exist there. Run polling, diagnostics, and artifact retrieval UI are still not implemented. A separate caller-repository live dispatch and actual Windows runtime test remain unverified.

## 2026-11-29 repository audit

Repairs were made for a CI syntax error, pagination test mock, case-insensitive generated-folder filtering, project-path/schema validation, symlink/generated-folder pruning, result validation, workflow-dispatch response handling, source-commit input/path/size validation, source selection byte-budget handling, generated bundle-ID normalization, and app-bundle metadata/executable validation. Same-ref CI concurrency now cancels superseded runs. Regression tests confirm normal named .xcodeproj/.xcworkspace containers are visible and eligible for source submission. Earlier diagnosis of these folders as hidden was incorrect; actual names such as Demo.xcodeproj do not start with a dot. Latest repair-set CI is pending; don't mark these repairs verified until the newest Actions run is green.

## Audit follow-up backlog\n\nThe reported repair issues and verification-first sequence are recorded in [REPAIR_BACKLOG_2026-11-29.md](REPAIR_BACKLOG_2026-11-29.md). Treat those entries as pending review until confirmed against current source and CI.\n\n## Pipeline stages

1. Validate configuration and paths.
2. Inspect project input.
3. Build using Apple's native tools on macOS.
4. Run supported tests.
5. Collect diagnostics and toolchain metadata.
6. Validate outputs.
7. Package validated outputs.
8. Upload artifacts and reports.
9. Future IDE integration: expose build request, status, logs, and artifact metadata.

## Integration safety

- Treat project input as untrusted.
- Validate workspace-relative paths and reject paths outside workspace.
- Use least-privilege permissions.
- Never expose secrets in logs or artifacts.
- Avoid running untrusted code in privileged contexts.
- Record toolchain versions.
- Validate outputs before labeling them usable.

## Planned unsigned device IPA target

The planned device build target will use the generic iOS device SDK/toolchain with code signing disabled, validate the produced .app bundle, package it under the standard `Payload/<App>.app` directory, and create a ZIP-based `.ipa` artifact. Validate ZIP contents and path safety, record metadata and SHA-256, and upload the artifact.

Signing, certificates, provisioning profiles, signed IPA export, and installability are explicitly out of scope. An unsigned IPA is a package artifact and is not directly installable on ordinary iOS devices. Keep the Simulator package target distinct from the device IPA target.

## Engineering rules

- Documentation-first, incremental work.
- Tests for behavior changes.
- Inspect CI results and logs before marking milestones complete.
- Update docs and roadmap alongside changes.
- Keep changes small and report confirmed results only.
