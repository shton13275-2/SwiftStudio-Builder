# SwiftStudio Builder Architecture

## Goal
A cloud build engine based on GitHub Actions. The future SwiftStudio IDE will create/edit a project, push it to a target GitHub repository, trigger Builder, and retrieve run status and build artifacts.

## v0.1
- Trigger manually or by pushes to main.
- Run on a GitHub-hosted macOS runner.
- Report available Python, Swift, and Xcode versions.
- Validate Builder configuration with Python.
- Produce a clear Actions summary.

This scaffold does **not** compile iOS apps or generate IPA files yet.

## Intended future pipeline
IDE project → push to target repository → invoke reusable Builder workflow → macOS/Xcode build → validate output → package → upload artifact → IDE retrieves results.

## Principles
- Use existing Apple/Swift toolchains when available; do not reimplement compilers.
- Keep the build engine separate from IDE UI.
- Make stages, logs, diagnostics, and validation explicit.
- Avoid exposing secrets in logs.
- Use least-privilege workflow permissions.
- Do not claim a package is installable without validating its contents and required signing/provisioning constraints.
