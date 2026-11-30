# Roadmap

Read [PROJECT_STATUS.md](PROJECT_STATUS.md) and [AI_HANDOFF.md](AI_HANDOFF.md) for current context. This roadmap is historical milestone status plus current open work.

## v0.1 — Actions scaffold (completed)
- [x] Repository, project direction, README, macOS Actions workflow, Builder entry point, config validation, reporting.

## v0.2 — Swift project inspection (completed)
- [x] Detect Swift files/packages/Xcode containers, JSON report, tests and CI.

## v0.3 — Swift compile experiment (completed)
- [x] Compile controlled Swift sample on macOS, capture diagnostics and structured report, tests/CI.

## v0.4 — iOS Simulator build prototype (completed)
- [x] Build minimal SwiftUI sample for generic iOS Simulator with signing disabled, validate app bundle, CI.

## v0.5 — Packaging and artifacts (completed)
- [x] Simulator app ZIP, safe paths, manifest/SHA-256, upload and CI verification.

## v0.6 — Reusable Builder request/result interface (completed)
- [x] Versioned request/result schemas, path validation, structured result, reusable workflow and CI.

## v0.7 — Caller-project Simulator builds (completed)
- [x] Workspace/project discovery, scheme selection, generic Simulator build, app validation, ZIP/manifest/report/log upload.

## v0.8 — Cloud build trigger and IDE handoff (implemented; live caller validation pending)
- [x] Caller workflow template, request ID/project path/scheme/target inputs.
- [x] GitHub client: repository/branch, source commit, dispatch, run/job/artifact APIs, logs and download.
- [x] Windows UI: connect repository/branch, review and confirm source commit, confirm dispatch.
- [x] Manual status, jobs/steps, logs/diagnostics, artifact selection/download/inspection.
- [x] Auto Track background polling.
- [ ] Live dispatch/build against a separate caller repository with a real token.
- [ ] Full interactive Windows runtime validation.

## Windows IDE prototype and standalone EXE (implemented; interactive validation pending)
- [x] Tkinter editor, starter project, tree, tabs, save/dirty prompts, line numbers, basic highlighting.
- [x] GitHub workflow integration and artifact UI.
- [x] Standalone PyInstaller EXE; Windows Actions process-liveness smoke test.
- [x] Read-only Sync Preview (adds/updates/deletion candidates; async remote tree).
- [x] Bounded binary source submission with explicit preview/confirmation.
- [x] Static fallback completion popup.
- [ ] Validate interactive GUI and GitHub operations on a real Windows desktop.
- [ ] GitHub Connect verification/branch listing, source commit, dispatch, Check Build status/job/artifact listing, and artifact download/inspection are now worker-based. Detailed progress and cancellation UI remain future work.
- [x] Restricted `.github/workflows` tree visibility and prominent workflow-config warnings in submission review (CI verified in #569).
- [ ] Gradually refactor large `main.py` into maintainable modules.

## v0.9 — Unsigned generic-device IPA (completed for bundled sample; caller projects pending)
- [x] Request target, generic iOS-device Xcode build with signing disabled.
- [x] Package app into `Payload/<App>.app`, validate ZIP paths/integrity/metadata and SHA-256.
- [x] CI sample build and upload of IPA, manifest, validation report, and build log (Run #400).
- [x] UI target selection for Simulator vs unsigned Device IPA (Run #407).
- [x] Artifact ZIP inspection and metadata/checksum display tests (Run #413).
- [ ] Live caller-repository build validation.
- Signing, provisioning, physical-device installation and signed export are out of scope.

## Source synchronization (preview only)
- [x] Remote Git tree listing with truncated-tree fail-closed behavior.
- [x] Addition/update/deletion-candidate helper and tests.
- [x] GUI preview with separate tabs, asynchronous tree retrieval, local-excluded-file protection.
- [ ] Implement remote deletions only as a separate reviewed/confirmed commit operation.
- [ ] Live repository validation.

## Swift editor intelligence
- [x] Static local fallback candidates and prefix filtering.\n- [x] Expanded SwiftUI member modifier fallback candidates with call syntax (CI pending).
- [x] Popup manual/automatic trigger, keyboard selection, insertion and dismissal.
- [x] SourceKit-LSP discovery button.
- [x] JSON-RPC client transport groundwork and unit tests.
- [ ] Successful Windows standard-library typecheck and nonempty LSP completion.
- [ ] Thread-safe client lifecycle tests and asynchronous Tk integration after feasibility passes.
- [ ] Verify generated Xcode/SwiftUI context support; keep static fallback.
- [ ] Interactive Windows validation.

## Reproducibility and maintenance
- [ ] Pin reusable workflow/tool revisions or define a release-based update policy.
- [ ] Add explicit workflow job timeouts and review runner strategy.
- [ ] Centralize Builder version metadata.
- [ ] Add tests for UI orchestration and network-worker state.
- [ ] Review/resolve audit items in [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md).

## Completion rule

A milestone is complete only after implementation, tests, documentation, and relevant CI/runtime evidence. A green run proves only the steps actually executed; queued, cancelled or superseded runs are not passes.

## Audit documents

- [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md)
- [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md)
- [Documentation index](README.md)


## SwiftUI live preview (feature branch implementation underway)
- [x] M0 design/spec: [SwiftUI Mirror design](SWIFTUI_MIRROR_PREVIEW.md).
- [x] M1 parser/model for supported static SwiftUI subset with diagnostics and tests.
- [x] M2 standalone Tk renderer and renderer-helper tests.
- [x] M3 IDE toolbar entry, preview window, 600 ms editor-change debounce, and light/dark toggle.
- [x] M4 expansion: common semantic/system fonts, static frame width/height and explicit frame alignment, VStack/HStack alignment and spacing, ZStack alignment overlays, basic named colors, Color.clear fallback, Lazy stacks, Form/Group, axis-aware scrollable ScrollView, static Button label closures, text alignment parsing. SwiftUI-accurate sizing/truncation and source mapping remain future work.\n- [ ] M4.1 static backgrounds for stack/group/ScrollView containers (implementation added, CI #710 / Windows #139 pending).
- [ ] M5 optional Apple Simulator validation; remote workflow is not triggered on every edit.
- Windows GUI smoke #109 passed alignment checks (VStack leading, HStack bottom, ZStack top-leading and frame trailing), ScrollView overflow/range, theme toggle and refresh. This is automated widget smoke coverage, not manual GUI usability testing.
- Scope caveat: local Mirror is approximate, does not execute Swift code, and cannot faithfully represent arbitrary SwiftUI. Apple-runtime validation remains separate.
