# C10 — Performance & Stability

## Purpose

C10 is the final planned completion-quality stage. After C10, work is limited to maintenance and practical improvements; no C11+ evolution stage is planned.

## Scope

- Measure completion latency by stage: debounce, SourceKit-LSP request, candidate normalization/ranking, and UI rendering.
- Report sample count, median, P95, minimum, and maximum.
- Prevent stale completion work from replacing newer editor state during rapid input.
- Support cancellation of an in-flight LSP request.
- Verify repeated requests, request-ID uniqueness, timeout cleanup, malformed responses, and empty completion results.
- Run regression tests on Windows and the main Builder CI.
- Keep performance values informational until measurements are reproducible across comparable environments; do not use strict timing thresholds as CI pass/fail gates.

## Implemented in the current C10 work

- Added `builder/windows_ide/completion_metrics.py`: thread-safe bounded timing samples (500 per stage by default), median/P95/min/max summary, and a generation gate for stale scheduled requests.
- Added a Completion Metrics view to the Windows IDE. It records debounce delay, fallback candidate ranking time, and popup rendering time.
- Hardened `SourceKitLSPClient`: serialized stdin writes, synchronized request IDs, LSP `$/cancelRequest` support through an optional cancellation event, timeout cleanup, and timing for LSP requests and completion-response normalization.
- Added regression tests for metrics aggregation/bounds/invalid values, stale generations, request cancellation, pending-request cleanup, and concurrent request-ID allocation.
- Extended the Windows SourceKit-LSP workflow to run the client, metrics, and probe test suites before the live probe.

## Verification

- Builder CI Run #869: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46566010094 — completed successfully. The full unit-test step passed.
- SourceKit-LSP Windows Probe Run #120: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46566010308 — Windows prerequisites, Swift installation, SDKROOT setup, and the C10 client/metrics/probe unit-test step passed. The live SourceKit-LSP probe was still running when this report was written; its final conclusion must be checked before marking C10 complete.

## Known limitations / remaining gate

- The SourceKit-LSP transport is still not connected to the editor's completion popup. The editor continues to use its static fallback provider. Therefore the GUI currently measures debounce, fallback ranking, and popup rendering; it does not yet provide end-to-end editor LSP latency measurements.
- The live Windows Actions probe validates the toolchain and protocol outside the interactive IDE. It does not validate the actual Windows desktop UI.
- Real interactive Windows GUI validation remains outstanding.
- Do not claim C10 complete until the remaining LSP/editor integration and appropriate regression evidence are addressed, and the latest Windows probe result is reviewed.

## Performance policy

Latency summaries are diagnostic observations, not universal performance guarantees. Keep timing out of hard CI gates until repeated comparable runs establish stable baselines.
