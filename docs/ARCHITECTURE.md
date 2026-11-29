# SwiftStudio Builder Architecture

## Goal
A cloud build engine based on GitHub Actions. The future SwiftStudio IDE will create/edit a project, push it to a target GitHub repository, trigger Builder, and retrieve run status and build artifacts.

## v0.2 inspection stage
- Inspect repository workspace for Swift sources and common project containers.
- Detect `Package.swift`, `.xcodeproj`, and `.xcworkspace`.
- Emit a machine-readable JSON report.
- Reject project paths and output directories that resolve outside the workspace.
- Run unit tests in GitHub Actions.

This version does not compile iOS apps or generate IPA files.

## Intended future pipeline
IDE project -> push to target repository -> invoke reusable Builder workflow -> macOS/Xcode build -> validate output -> package -> upload artifact -> IDE retrieves results.

## Principles
- Use existing Apple/Swift toolchains when available; do not reimplement compilers.
- Keep the build engine separate from IDE UI.
- Make stages, logs, diagnostics, and validation explicit.
- Avoid exposing secrets in logs.
- Use least-privilege workflow permissions.
- Do not claim a package is installable without validating its contents and required signing/provisioning constraints.
