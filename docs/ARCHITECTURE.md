# SwiftStudio Builder Architecture

## Goal and boundary

Builder is the cloud build engine for the planned Windows SwiftStudio IDE. Windows IDE will create/edit Swift projects and submit them to GitHub; Builder uses GitHub-hosted macOS runners and Apple's native Swift/Xcode tools.

Builder is not a replacement for Xcode, Swift compiler, Apple SDKs, or signing infrastructure.

## Intended future flow

```
Windows SwiftStudio IDE
  -> project files/repository
  -> workflow trigger or reusable workflow
  -> macOS runner + Apple toolchain
  -> build, tests, diagnostics
  -> output validation
  -> packaging and artifact upload
  -> status/log/artifact metadata back to IDE
```

## Implemented and CI-verified through v0.5

- Workspace inspection: Swift files, Package.swift, Xcode project/workspace detection, JSON report, workspace path checks.
- Swift compiler experiment: compile a controlled sample and smoke-run it; capture tool version, output, exit codes, and report.
- iOS Simulator prototype: minimal SwiftUI Xcode sample built for generic iOS Simulator without signing; app bundle checks.
- Packaging: validate app bundle and ZIP contents, reject unsafe paths, generate manifest and SHA-256, upload package and reports.

Evidence:
- [Run #22 — Swift compile/smoke run](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220542555)
- [Run #37 — Simulator app build](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220695328)
- [Run #46 — package validation/upload](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46220821562)

The verified v0.5 package is an unsigned iOS Simulator app package. It is not a device IPA and does not prove device installation.

## Pipeline stages

1. Validate configuration and paths.
2. Inspect project input.
3. Build using Apple's native tools on macOS.
4. Run supported tests.
5. Collect diagnostics and toolchain metadata.
6. Validate outputs.
7. Package validated outputs.
8. Upload artifacts and reports.
9. Future IDE integration: expose build request, status, logs, and artifact metadata.

## v0.6 integration design focus

Define a versioned build request/result format and reusable workflow interface. Request inputs should be constrained and validated; outputs should consistently report queued/running/success/failure, diagnostics, toolchain metadata, validation, and artifact information. Keep permissions least-privilege and avoid leaking secrets. Validate integration with a controlled sample before using external project input.

## Safety and reproducibility

- Treat project input as untrusted.
- Validate workspace-relative paths and reject paths outside workspace.
- Use least-privilege permissions.
- Never expose secrets in logs or artifacts.
- Avoid running untrusted code in privileged contexts.
- Record toolchain versions.
- Validate outputs before labeling them usable.

## IPA/signing distinction

An archive or IPA file alone is not proof that it is signed, provisioned, compatible, or installable. Research signing/export requirements separately; report validation scope accurately.

## Engineering rules

- Documentation-first, incremental work.
- Tests for behavior changes.
- Inspect CI results and logs before marking milestones complete.
- Update docs and roadmap alongside changes.
- Keep changes small and report confirmed results only.
