# SwiftStudio Builder Architecture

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

Versioned JSON Schema files under `builder/integration/` define request and result contracts.

Request fields:
- `schema_version`: currently `1.0`
- `request_id`: constrained identifier for correlation
- `target`: `inspect` or `simulator`
- `project_path`: workspace-relative POSIX path; absolute paths, Windows-style separators, and parent traversal are rejected

The validator rejects missing or unknown fields and invalid values. Tests cover valid requests, missing/extra fields, unsupported targets, absolute/parent paths, Windows-style paths, and malformed IDs. CI runs request validation.

The result schema standardizes status, diagnostics, toolchain details, and artifact metadata. The common result helper and unit tests are implemented.

The reusable workflow `.github/workflows/builder-integration.yml` is wired into CI. It checks out the caller project and Builder tools, validates the request, executes the supported `inspect` target, generates a structured result with SHA-256 metadata, and uploads request/result/inspection JSON. [Run #94](https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46223108792) completed successfully. The `simulator` target is defined but not executable through the request runner yet; caller-project compilation is future work.

## v0.7 — Caller-project Simulator builds (planned)\n\nNext: execute the `simulator` target for caller projects, discover/select schemes, build unsigned for iOS Simulator, validate/package the app, and verify artifact handoff.\n\n## Pipeline stages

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

## IPA/signing distinction

An archive or IPA alone does not prove it is signed, provisioned, compatible, or installable. Research signing/export requirements separately; report validation scope accurately.

## Engineering rules

- Documentation-first, incremental work.
- Tests for behavior changes.
- Inspect CI results and logs before marking milestones complete.
- Update docs and roadmap alongside changes.
- Keep changes small and report confirmed results only.
