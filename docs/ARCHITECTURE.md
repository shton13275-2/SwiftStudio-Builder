# SwiftStudio Builder Architecture

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for current goals, verification, and priorities.

## Goal and boundary

Builder is the cloud build engine for SwiftStudio's Windows IDE. The Windows client edits Swift projects and submits reviewed source to GitHub. GitHub-hosted macOS runners use Apple's native Swift/Xcode/SDK tools.

Builder is not a replacement for Xcode, Apple's compiler/SDK, signing or provisioning infrastructure.

## Build flow

```
Windows SwiftStudio IDE
  -> local Swift/Xcode project
  -> review and commit selected source to caller repository
  -> dispatch caller workflow
  -> reusable Builder workflow on macOS
  -> validate request/workspace paths
  -> inspect or build selected target
  -> validate/package outputs
  -> upload artifacts and reports
  -> Windows IDE reads run/job/log/artifact data
```

## Builder targets

### Inspection

Detect Swift files, Swift Package manifests and Xcode containers. Emit structured inspection output.

### Swift compile experiment

Compile and smoke-run a controlled Swift sample on macOS, recording toolchain, output and diagnostics.

### iOS Simulator

- Discover a single Xcode workspace/project (workspace preferred).
- Discover shared schemes; auto-select a single scheme or require explicit selection when multiple exist.
- Build generic iOS Simulator with signing disabled.
- Validate app bundle Info.plist, bundle ID and executable.
- Package ZIP, manifest, validation report and SHA-256; upload request/result and logs.

### Generic iOS-device unsigned IPA

- Build for generic iOS device with signing disabled.
- Validate app metadata/executable.
- Package app under `Payload/<App>.app` as an IPA ZIP.
- Validate archive integrity, required entries and safe paths.
- Create manifest/validation report with SHA-256 and unsigned/not-installable metadata.
- Upload IPA, manifest, report and build log.

Unsigned IPA is not directly installable on a normal iPhone/iPad. Signing, certificates, provisioning and device installation are out of scope.

## Reusable workflow and contracts

- Request/result JSON Schemas are in `builder/integration/`.
- Request validation rejects unsafe absolute/traversal paths and unknown fields.
- Caller workflow template: `templates/swiftstudio-cloud-build.yml`.
- Reusable workflow: `.github/workflows/builder-integration.yml`.
- The template supports Simulator and unsigned `device_ipa`.
- Caller checkout and Builder checkout use `persist-credentials: false`.
- Reusable workflow and Builder checkout currently reference `main`; pinning/reproducibility is a pending audit item.

## Windows IDE integration

The Tkinter prototype supports project editing, GitHub repository/branch, source preview/commit, build dispatch, run status/jobs/logs, artifact download/inspection, Auto Track and read-only Sync Preview. Static local completion is implemented; SourceKit-LSP transport is not connected to the editor.

Some GitHub network operations remain synchronous and can block the UI. Full interactive Windows runtime and live caller-repository validation are not yet verified.

## Verification evidence

- Swift compile/Simulator historical milestones: Runs #22/#37/#46.
- Reusable caller Simulator build: Run #135.
- Unsigned device IPA sample and upload: Run #400.
- Cloud target UI: Run #407.
- Artifact inspection UI tests: Run #413.
- Windows EXE process-liveness smoke: Run #31.
- SourceKit-LSP Probe #17 failed actual typecheck/completion due standard-library loading. See [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md) and [Project Status](PROJECT_STATUS.md).

## Security and engineering rules

- Treat caller project code and dependencies as untrusted.
- Validate paths and keep build outputs inside the workspace.
- Use least-privilege permissions; never pass the Windows token into cloud build.
- Keep logs and artifacts free of credentials.
- Explicitly confirm source commits, dispatch and overwrites.
- Sync Preview is read-only; no automatic remote deletion.
- Review workflow configuration because GitHub Actions workflow files can run code.
- Validate artifacts before reporting them usable.
- Documentation-first, incremental changes; tests and CI evidence for behavior changes.
