# Repository Audit — 2026-11-29

## Scope and method

Audited the current `main` tree of [SwiftStudio-Builder](https://github.com/shton13275-2/SwiftStudio-Builder). The repository inventory contained **72 tracked file entries** (45 Python, 10 Markdown, 5 YAML, 5 JSON, and 7 other file types). Review covered the architecture/status/handoff/roadmap documents, Windows IDE UI and helper modules, GitHub API client, cloud build request runners, IPA/Simulator packaging, workflows/templates, and all test files. Findings were checked against source and the current Actions history where available. This is a source/CI audit; full interactive Windows desktop validation remains unavailable.

## Confirmed findings

### AUD-01 — GitHub API client accepted arbitrary absolute HTTPS endpoints (security)

**Status: fixed; CI verification pending.**

`GitHubActionsClient._request()` previously accepted a caller-supplied full HTTPS URL and attached the bearer token. An accidental call with a non-GitHub URL could disclose the token. All current internal calls use API-relative endpoints, so the risk was in the client contract rather than a demonstrated current UI exploit.

- Fix: only accept safe relative API paths; reject absolute URLs, protocol-relative URLs, backslashes and control characters.
- Regression test: rejects suspicious endpoints before network access.
- Commits: `9e228d0`, `6908cb2`.

### AUD-02 — Artifact manifest checksum matching could be ambiguous

**Status: fixed; CI verification pending.**

The ZIP inspector matched the manifest's artifact filename by basename and chose the first match. ZIPs with multiple files sharing that basename could produce a misleading checksum result.

- Fix: checksum verification now requires exactly one basename match. Duplicate matches remain unverified and produce an ambiguity warning.
- Regression test covers duplicate basenames.
- Commits: `ed8fe1e`, `c6cf3bb`.

### AUD-03 — SourceKit-LSP probe omitted runtime library paths from inspection

**Status: fixed; CI verification pending.**

The Windows probe parsed `runtimeLibraryPaths` from `swiftc -print-target-info`, but its resource-tree inspection used only `runtimeResourcePath` and `runtimeLibraryImportPaths`. This left part of the toolchain's reported runtime locations unexplored.

- Fix: include all reported runtime library paths in the diagnostic inventory.
- Regression test verifies `runtimeLibraryPaths` parsing.
- Commits: `dab800b`, `49518a6`.

### AUD-04 — Some network operations block the Tkinter UI

**Status: partially fixed; priority P1 remains open.**

Repository verification/branch listing in GitHub Connect and source commits in Submit Source remain synchronous. Check Build status/job/artifact listing and artifact download/ZIP inspection have been moved to background workers, with results marshalled back to Tk via `root.after`. Connect/submit/dispatch remain synchronous; no progress/cancellation UI exists yet. Slow operations on the remaining synchronous paths can still freeze the window. Sync Preview and Auto Track already use workers.

**Recommended repair:** move network and long artifact inspection operations to workers; marshal UI updates to Tk via `root.after`; add progress, cancel/timeout, and stale-window guards. Preserve explicit confirmation dialogs for remote changes.

### AUD-05 — Workflow files are submitted, but the project tree hides them

**Status: fixed in source; CI verification pending.**

Submission selection includes eligible `.github/workflows/*.yml|yaml` files. The project tree now exposes only the `.github/workflows` directory and its direct YAML files; other hidden directories/files remain excluded. Submission review marks these entries `WORKFLOW CONFIG` and displays a warning that they control Actions execution. Workflow changes can alter GitHub Actions behavior.

**Recommended repair:** expose a restricted view of `.github/workflows` in the tree and label workflow files as executable CI configuration in submission review; retain explicit review and confirmation.

### AUD-06 — SourceKit-LSP transport is not integrated and completion is not functional yet

**Status: limitation, not a regression.**

The GUI uses the local static completion provider. The LSP client module is groundwork and has no editor integration. Probe #15 failed: Swift 6.4.3 is installed and LSP initialization succeeds, but Swift typecheck fails with `unable to load standard library for target x86_64-unknown-windows-msvc`; completion returns `Loading the standard library failed`. The diagnostic confirms the reported Windows import directories do not exist at the checked locations. Windows Probe #17 completed: installation/discovery and probe unit tests passed, but the real typecheck/completion probe still failed. The expanded inventory found runtime DLLs (including swiftCore.dll) but no Swift.swiftmodule files in the checked standard-library import locations; the exact import paths reported by the toolchain were absent. This strengthens the evidence for an incomplete/misconfigured toolchain installation, while not yet identifying the correct supported Windows package/configuration.

**Next:** inspect the new complete runtime inventory, identify a supported toolchain configuration from evidence, and keep the static fallback until a real nonempty completion response is proven.

### AUD-07 — Windows executable CI is only a process-liveness smoke test

**Status: limitation, documented.**

The Windows workflow builds the standalone EXE and verifies that the process remains alive for eight seconds. It does not exercise editor actions, GitHub authentication, submission, dispatch, tracking, logs, or artifact UI. Interactive Windows validation is still required before calling the IDE fully verified.

### AUD-08 — Reproducible cloud builds are not pinned

**Status: open; priority P2.**

Caller templates reference the reusable workflow on `@main`, and the reusable workflow checks out Builder tools from `main`. Changes to Builder can therefore affect caller builds without changing the caller's template. Consider version tags/commit pinning and an update policy after the current core pipeline stabilizes.

### AUD-09 — Documentation entry point and status drift

**Status: docs repair started in this audit.**

`docs/README.md` was referenced by handoff instructions but did not exist. The repair backlog also still described binary submission as pending, while bounded binary support and a read-only sync preview are implemented. This audit adds a docs index and updates the backlog to reflect verified source status while preserving the fact that deletion execution is not implemented.

### AUD-10 — SourceKit detection dialog had literal escaped newline text

**Status: fixed; CI verification pending.**

The detection-only dialog used escaped backslash-newline sequences, which display as literal text instead of line breaks. Fixed in commit `37b8365`.

## Verified positive controls

- Builder CI #496 passed before this audit's edits.
- Windows EXE Build #31 passed the packaging/startup smoke test after the runtime-path probe code change.
- Generated SwiftUI template build is part of Builder CI.
- Source selection has file/type/size limits, symlink exclusions, known credential-file filtering, and filename review warnings.
- GitHub log/artifact download redirects require HTTPS and strip Authorization; tests cover the handler.
- Artifact downloads are streamed, size-limited, temporary-file based, and atomic; overwrite requires explicit confirmation.
- Cloud Build supports Simulator and unsigned device IPA as separate targets. Unsigned IPA metadata explicitly states that it is not installable on a normal physical device.
- Sync Preview is read-only; it does not delete or commit anything.

## CI status for audit repairs

The endpoint restriction, duplicate-artifact handling, runtime-path probe coverage, LSP-dialog newline repair, and documentation repairs are committed. Windows Probe #17's unit-test step passed, and Windows EXE Build #31 passed. Builder CI #512 is running on the latest code; earlier Builder CI runs were cancelled/superseded. Verify #512 before marking the complete audit repair set CI-verified.

## Recommended priority

1. Finish CI verification for this audit's changes.
2. Continue SourceKit-LSP runtime diagnosis; do not integrate completion yet.
3. Fix Tkinter network-operation blocking (P1).
4. Improve workflow-file review visibility (P2).
5. Pin reusable workflow/tool versions when versioning strategy is ready.
6. Add practical Windows GUI validation or clearly maintain the smoke-test-only status.
7. Continue incremental UI-module refactoring after functional fixes and tests.


### AUD-11 — Artifact ZIP inspection accepted Windows drive-prefixed member paths

**Status: fixed; CI verification pending.**

The ZIP inspector rejects absolute POSIX paths, traversal, and backslashes, but `C:/outside.txt` is not considered absolute by `PurePosixPath` on Windows-style path semantics. The inspector does not extract files, but rejecting such entries improves archive safety and avoids presenting malformed/unsafe ZIP paths as acceptable.

- Fix: reject drive-letter-prefixed paths, colon-containing components (including Windows ADS-like names), and malformed empty/dot components.
- Regression tests: ZIP members `C:/outside.txt` and `folder/file:stream.txt` are rejected.
- Commits: `3b5639c`, `00d9ede`, `d1b3751`, `6b0624a`.


### AUD-12 — SourceKit-LSP client transport is not fully thread-safe

**Status: open; P2, not integrated into the IDE.**

The client protects the pending-request dictionary, but request ID increments and writes to the subprocess stdin stream are not serialized. Concurrent calls could race request IDs or interleave JSON-RPC frames. The module is groundwork only and is not currently called by the editor.

**Recommended repair:** add request-ID and write locks; test concurrent request/notification framing and process shutdown before connecting it to Tkinter.
