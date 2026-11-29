# SwiftStudio Builder Architecture

## Goal and product boundary

Builder is the cloud build engine for the planned Windows SwiftStudio IDE. The future IDE will edit/create Swift projects locally on Windows and use GitHub to submit the project to Builder, which runs Apple toolchain operations on a GitHub-hosted macOS runner.

Builder is not a replacement for Xcode, Apple's SDKs, Swift compiler, or signing infrastructure. Use the Apple toolchain on a macOS runner instead of trying to reimplement it.

## Intended end-to-end flow (future)

```
Windows SwiftStudio IDE
  -> project/source files
  -> commit/push to GitHub repository
  -> workflow trigger / reusable Builder workflow
  -> macOS runner + Xcode/Swift tools
  -> build + tests + diagnostics
  -> output validation
  -> packaging + artifact upload
  -> status/log/artifact metadata for IDE
```

## Current implementation — v0.2 inspection + v0.3 compile + v0.4 iOS Simulator prototype

- Scan workspace for Swift source files and common project containers.
- Detect Swift Package manifest (`Package.swift`), Xcode project (`.xcodeproj`), and Xcode workspace (`.xcworkspace`).
- Emit a machine-readable JSON inspection report.
- Validate configured project/output paths stay inside the workspace.
- Unit tests run in GitHub Actions.
- CI run #14 confirmed success.

This is inspection only: no Swift compilation, iOS build, IPA export, signing, provisioning, or installation validation.

## Pipeline stages (planned)

1. **Input/config validation:** validate request schema, workspace, supported project type, and paths.
2. **Inspection:** discover project files and format; provide clear warnings/errors.
3. **Build:** invoke the relevant Apple tools (initially a minimal Swift compile; later defined iOS project build).
4. **Test:** run supported tests and record results.
5. **Diagnostics:** capture stdout/stderr, exit codes, relevant tool versions, and structured errors.
6. **Output validation:** verify the expected output exists and its structure/metadata is valid.
7. **Packaging:** package only verified outputs.
8. **Artifact upload:** upload outputs and metadata, with a clear retention/retrieval strategy.
9. **IDE integration:** expose workflow status, logs, and artifact references through a defined interface.

Stages should remain separate so failures are understandable and can be tested independently.

## Configuration and workspace safety

- Treat project input as untrusted.
- Validate workspace-relative paths; reject paths escaping the workspace.
- Do not expose secrets in command lines, logs, reports, or artifacts.
- Use least-privilege workflow permissions.
- Avoid running untrusted code in privileged contexts.
- Document exactly what files are uploaded as artifacts.

## Toolchain and environment

- GitHub-hosted macOS runner is the current intended Apple-toolchain environment.
- Record/inspect tool versions rather than assume a particular version is always installed.
- Pin runner/tool versions when reproducibility requires it, and document maintenance trade-offs.
- Runner availability and limits are external and should be verified when relevant.

## IPA/signing distinction

Generating an archive or IPA is not by itself proof that an app is signed, provisioned, compatible, or installable. Research and implement signing/export requirements as a separate milestone. Validate the exact artifact and state the validation scope accurately.

## Future IDE integration

The interface should eventually define:
- Build request parameters and project source reference
- Supported input/project type and target
- Workflow/build ID
- Status (queued/running/success/failure/cancelled)
- Logs and diagnostics
- Toolchain/build metadata
- Artifact list and retrieval links
- Validation status and warnings

Do not build an API prematurely. Start with reproducible runner experiments, then design the interface based on real outputs.

## Engineering rules

- Documentation-first and incremental implementation.
- Add tests with behavior changes.
- Run CI and inspect failures before marking tasks done.
- Update roadmap/docs in same milestone.
- Prefer small, reviewable commits.
- Report confirmed facts and unresolved items.
