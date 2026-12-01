# Swift Code Completion Stages — AI-Executable Plan

This document defines named, sequential development stages so another AI can execute a specific stage by name without needing to infer scope. Run only the stage requested, unless the user explicitly asks to continue through subsequent stages. All work stays on `feature/swiftui-mirror-preview`; never switch to or commit on `main`.

## Invocation format

User/AI instruction examples:
- **「補完 Stage C1 を実行して」** — execute Stage C1 only.
- **「補完 Stage C2 を実行して」** — execute Stage C2 only.
- **「補完 Stage C3 から C4 まで実行して」** — execute the specified range in order, verifying each before proceeding.
- **「補完 Stage C1 を確認して」** — inspect implementation, tests, evidence and report; do not make changes unless asked.
- **「補完 Stage C1 を再実行して」** — rerun the stage's work only where necessary, avoid duplicate changes, revalidate.

Before any stage: read `docs/README.md`, `docs/PROJECT_STATUS.md`, `docs/AI_HANDOFF.md`, this document, and inspect relevant source/tests/workflows and latest branch/commit state. Use evidence, not assumptions. Keep the scope bounded to the selected stage.

## Stage definitions

### C0 — Baseline & Evidence (complete; reference stage)
Purpose: establish the current fallback, LSP probe status, and reliable baseline.
Acceptance/evidence: Probe #60 baseline returned 71 candidates and passed the `print(` quality gate. Static fallback remained active. Index-preparation status was later resolved for the current run by C2 evidence (see C2 verification note); the historical Probe #60 exit-2 root cause remains unconfirmed.
Do not repeat unless baseline evidence becomes stale or a regression requires it.

### C1 — Project Symbol Completion Verification (complete)
Purpose: prove that SourceKit-LSP can complete symbols declared in the probe workspace, not merely standard-library entries.
Tasks:
1. Inspect the current probe generator, LSP client, test fixture and report format.
2. Create a deterministic workspace with a user-defined type, a user-defined function, and a member/property or method that can be queried independently.
3. Issue completion requests at suitable positions and assert returned labels include the expected project-defined identifiers. Avoid fragile substring-only assertions; use exact normalized labels or documented label matching.
4. Add unit tests for fixture generation and quality assertions, including negative cases (empty candidates and missing expected symbol).
5. Run probe tests and the Windows SourceKit-LSP workflow. Inspect actual report/log/artifact; do not treat queued runs as passes.
6. If probe confirms symbols, record the evidence and identify remaining integration blockers. If it fails, diagnose using captured output and make only focused fixes; repeat verification.
Verified 2026-11-30: SourceKit-LSP Windows Probe #92 passed on commit `2098301ff9e0c28958623bfa758599e7f43a9426`. The artifact reports `completionDocumentReady=true`, no readiness wait error, and all 8 completion checks passed: type expression, annotation, metatype, cast, function, property, method, and standard-library `print` completion. The probe tests and Windows LSP run passed. Artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46419573702 . This validates the readiness-wait mitigation for this run; it is not proof the original failure was solely a timing race. Editor integration remains outside C1.

### C2 — Indexing/Project Context Failure Diagnosis
Purpose: diagnose the indexing-preparation failure signal, validate the instrumentation and confirm successful indexing-preparation execution.
Tasks:
1. Retrieve the latest diagnostics artifact and inspect exact command, exit code, stderr/stdout and server notifications.
2. Reproduce with a minimal controlled fixture where feasible; compare successful standalone SwiftPM build with the failing indexing-preparation invocation.
3. Identify a root cause supported by evidence before changing implementation.
4. Implement a targeted fix and regression test where practical.
5. Run Windows probe and relevant Builder/Windows EXE CI; inspect results.
Acceptance: indexing-preparation step succeeds on Windows or a clearly isolated, documented upstream/tool limitation has reproducible evidence and an explicit fallback. Do not mark fixed on speculation.

### C3 — Editor LSP Completion Integration
Purpose: connect verified SourceKit-LSP results to the editor's completion UI without breaking static fallback.
Prerequisites: C1 passes project-local symbol tests; C2 is resolved or has a documented, safe fallback; inspect editor architecture and tests first.
Tasks:
1. Design a narrow adapter/API and asynchronous request flow with cancellation/stale-result protection.
2. Keep UI responsive; debounce requests and avoid blocking editor thread.
3. Preserve static fallback for LSP errors, timeouts, unavailable server, or no candidates.
4. Respect LSP positions/encoding, candidate insertion text, labels and detail fields; avoid unsafe assumptions.
5. Add deterministic unit/GUI smoke tests for success, fallback, timeout/error and stale responses.
6. Run Builder CI and Windows EXE GUI/package/liveness checks; inspect outputs.
Acceptance: LSP-backed completion is visibly integrated and works on the supported fixture, fallback scenarios pass tests, and Windows GUI/EXE CI is green. Clearly label limitations; no claim of interactive desktop validation unless performed on a real Windows desktop.

### C4 — Completion UX & Accuracy
Purpose: improve usefulness and insertion behavior after basic integration.
Tasks: assess filtering, ranking, argument labels, insertion text/snippets, keyboard navigation, popup sizing, deduplication, incomplete/error-source behavior and latency. Use fixtures and measurable acceptance tests; implement only validated behaviors.
Acceptance: targeted test matrix passes; document features and known limitations. Avoid claiming type-aware behavior unless actual semantic tests demonstrate it.

### C5 — Completion Reliability & Benchmark
Purpose: build repeatable quality and performance checks and prevent regressions.
Tasks: define representative completion fixtures; record correctness metrics (expected candidate hit, false/duplicate candidates, insertion correctness) and latency distributions where environment permits; CI gate stable correctness metrics; keep environment-dependent timing as report-only unless thresholds are robust.
Acceptance: repeatable report with benchmark methodology, tested cases, CI link and honest limits. Only call the completion system mature after broad evidence, not based on a single probe.

## Stage completion protocol
For each requested stage:
1. Confirm branch and latest commit; check working tree / GitHub state where accessible.
2. Inspect relevant docs, source, tests, workflow definitions and existing evidence.
3. Make the smallest cohesive change set for this stage; do not sneak in later-stage work.
4. Add/update tests and documentation.
5. Run local checks available and CI workflows; if workflow dispatch is unavailable, explain what trigger is needed instead of claiming execution.
6. Inspect completed logs and artifacts, not only the green summary; report commit, exact run links, pass/fail and any unresolved items.
7. Update `PROJECT_STATUS.md` and `AI_HANDOFF.md` with verified evidence and the next stage; preserve docs' existing content.
8. Stop at stage boundary and summarize. Continue only if the user asked for multiple stages or says to continue.

## Current stage pointer
C0–C8 are complete and verified to their documented scope. **Current stage: C9 — Live Windows Editor End-to-End Validation.** C8 parser/editor tests and scripted Windows Tk GUI smoke passed. The GUI smoke is not manual end-user desktop validation. SourceKit-LSP semantic completion remains blocked on the Windows toolchain; static fallback is retained.


### C1 diagnostic note — Probe #74 (2026-11-30)
- Artifact inspection: project function/property/method checks passed; type completion returned empty candidates. Standard-library `print(` gate passed (71 items). SwiftPM build failed because the fixture source used a bare type as a value, so the test workspace was not valid Swift.
- Follow-up fix: type fixture is now `let probeType: SwiftStudioProbeWidget = SwiftStudioProbeWidget()`, placing cursor within the type annotation while preserving valid source; test expectation updated. Probe #75 and Builder CI #776 are pending. This is not a C1 pass; inspect the follow-up artifact and completed CI first.


### C1 test-only correction — 2026-11-30
- Builder CI #777 Python tests caught stale expected cursor offset for type fixture (33 vs actual 32). Updated expected offset to match new annotation-prefix source in commit `4943af7e`. Builder experiment and reusable Simulator build jobs passed in #777; re-run validation is pending. C1 remains unverified until Windows Probe report passes all symbol checks.


### C1 fixture architecture correction (2026-11-30)
- The completion-query fixture is now `CompletionProbe.swift` at the package workspace root, outside `Sources/App`, so incomplete editor snippets are not compiled as SwiftPM build sources.
- Each completion line intentionally ends at the queried prefix (including type annotation `SwiftStudioProbeW`) to test completion in a realistic incomplete editing state. The package's separate `main.swift` remains valid and is used for build/typecheck checks.
- Tests assert fixture path isolation, exact fixture text, and cursor offsets. CI must validate this correction; the C1 acceptance remains pending until the real Windows probe returns all expected labels.


### Completion insertion fix (2026-11-30)
- Review found completion insertion only removed the identifier prefix before the cursor. When the cursor was in the middle of a word, the identifier suffix could remain and produce duplicated text. Added suffix detection and replace-the-whole-token behavior; regression tests cover suffix extraction, including property-wrapper identifiers. CI validation pending.


### Probe #83 failure and fixture correction (2026-11-30)
- Probe #83 artifact confirms SourceKit-LSP initialization succeeds, its completion provider is advertised, and standard-library completion passes (69 items; `print` candidates present). Project completion fails because the separate root-level `CompletionProbe.swift` is outside SwiftPM's indexed target, so diagnostics show unresolved project symbols and the completion requests fail.
- Corrective change: move the completion fixture into `Sources/App/CompletionProbe.swift` but keep each source line valid and complete. Place each query cursor inside the full identifier, so the file remains buildable/indexable while still testing prefix completion. Tests assert fixture path/text and cursor positions. CI evidence is pending.


### Probe #85 result and type-context adjustment (2026-11-30)
- Probe #85 confirms the target fixture is indexed: project function, property, and method completions pass; standard completion passes. Type completion alone returned an empty candidate list. The fixture queried in a type-annotation context (`let probeType: SwiftStudioProbeW...`), which is not a demonstrated supported context in this probe.
- Changed the type query to expression context (`let probeType = SwiftStudioProbeW...`) to test type-name completion as an expression, and updated the cursor-offset test. Commits: probe `a9a08150`, test `ff859ca5`. Awaiting new Windows Probe and CI validation; C1 remains incomplete.


## Completion Stage C2 execution — 2026-11-30
- Inspected Probe #60 and #92 artifacts. In #60, SourceKit-LSP's `--experimental-prepare-for-indexing` build ended with exit code 2 after only initial SwiftPM setup steps; the notification stream did not include the compiler/linker failure details. Root cause for that earlier exit 2 is not established.
- Probe #92's indexing-preparation command ran the target build and reported `Finished with exit code 0 in 3.5161316 seconds`; subsequent index action also reported exit code 0. The same run's standalone SwiftPM build and project-symbol completion checks passed.
- Added a structured indexing-preparation summary parser to the probe report (command captured, terminal exit code, duration and status) and made probe acceptance require command capture plus exit code 0. Added unit tests for success, failure and missing diagnostics.
- Superseded status: Probe #93 / Builder CI #796 / Windows EXE #224 were replaced by the final corrected validation runs listed below.
- Probe #60 artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46356366940
- Probe #92 artifact: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46419573702


### C2 diagnostic parser correction (2026-11-30)
- Builder CI #797 found the new exit-code regex was over-escaped and parsed `exitCode` as null; this was a test failure in the newly added diagnostic helper, not the Windows LSP run.
- Corrected the regex in commit `5e6057a5`; final validation completed successfully: SourceKit-LSP Probe #95, Builder CI #798, and Windows EXE Build #226 all passed. Probe #95 artifact was inspected and shows indexing-preparation command captured, exit code 0, duration about 0.815 seconds, status `success`. C2 is complete for the tested Windows runner. The cause of the earlier Probe #60 exit-2 result remains unconfirmed.


### C2 final verification — 2026-11-30
- Corrected parser commit: `5e6057a55142debf8e44e4bd4329ec7876fcc2f5`.
- SourceKit-LSP Windows Probe #95: success; artifact inspected. Indexing-preparation diagnostics contain the command, exit code 0, duration about 0.815 s, and success status.
- Builder CI #798: success (Python unit tests, reusable Simulator build check, Builder experiments).
- Windows Executable Build #226: success.
- Run links: Probe #95 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421472888 ; Builder CI #798 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421473526 ; Windows EXE #226 https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46421473178 .
- C2 acceptance is met for the current tested runner; historical Probe #60 exit-2 root cause remains unknown. Proceed to C3, retaining static completion fallback.


### C3 implementation checkpoint — 2026-11-30
- Added async SourceKit-LSP completion integration in the Tk editor, preserving static completion as the immediate fallback.
- Adapter uses background workers, UTF-16 cursor columns, document synchronization, cancellation, generation checks and Tk-thread queue polling.
- Tests added for adapter mapping/cancellation and client cancel notification.
- CI and Windows GUI validation are pending; C3 remains in progress.


## C3 callback failure diagnosis and correction — 2026-11-30
- Builder CI #799 failed `test_mapping_and_callback`. Source inspection confirmed `_valid()` required the stored generation to equal the request generation, but `request()` incremented the generation only in a local variable and never stored it. For a new key, the stored value remained absent, so every first request was rejected as stale before the callback could be delivered.
- Fixed by storing the new generation under the adapter lock before starting the worker thread. Added a regression assertion that the request generation is registered. This addresses the verified root cause; revalidation is pending.


## Completion C3 verification and C4 checkpoint — 2026-12-01
- Commit `b22dcf64b570e3b2a47edecdc2f371856b76aadc`: Builder CI #800 passed (Python tests, reusable Simulator request check, and Builder experiments including Simulator/unsigned IPA package validations); Windows EXE Build #228 passed (GUI smoke, packaging, process launch smoke and artifact upload). The regression test confirms the request generation is registered before worker dispatch.
- C3's asynchronous editor wiring is present in the inspected source: debounced requests, immediate static candidates, async LSP update, stale snapshot guard, cancellation, and Tk polling. CI GUI smoke verifies code paths/GUI startup, but does not establish interactive completion on a desktop with the Windows Swift toolchain; C3 live LSP UI remains an explicit limitation.
- C4 started: normalize LSP candidates by dropping blank labels, stable case-insensitive deduplication, missing insertion text fallback to label, and a bounded 50-item list. Tests are added; CI validation is pending.


## C4.1 final verification — 2026-12-01
- Commit `95cef296864db2a129d5d17eb7c3880f8847814c`.
- Builder CI #801 Attempt 3 succeeded: Python unit tests, reusable Simulator build check, and Builder experiments all completed successfully.
- Windows EXE Build #229 passed GUI smoke, PyInstaller packaging, launch smoke, and artifact upload.
- C4.1 candidate normalization is verified. Next substep: C4.2 stable relevance ranking by typed prefix.

## C4.2 final verification — 2026-12-01
- Prefix relevance ranking: exact-case prefix, case-insensitive prefix, substring, then remaining candidates. Source order stable inside tiers; maximum 50.
- Corrected commit `1033f729cffe993fc3779e4b3e0cf8474c9ca259` passed Builder CI #803 and Windows Executable Build #231.
- Run links: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46533970750 and https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46533970751.


## C4.3 — insertion text and snippet handling (2026-12-01)
- LSP `textEdit.newText` is preferred over `insertText`; otherwise the label is the safe fallback.
- Snippet-form insertions are converted to plain text for the Tk editor: default placeholder text is retained, choices use their first choice, and tab stops/variables without defaults are removed. Interactive tab-stop navigation is not supported.
- Regression tests cover textEdit precedence and snippet defaults/choices/escaping. Validation pending.


## C4.4 — Popup placement and keyboard navigation (implementation; CI pending)
- Existing popup and Enter/Tab/Escape bindings were reviewed; this substage improves confirmed UX gaps without duplicating already-present controls.
- Up/Down now wrap around candidate rows.
- Popup placement prefers below the caret, switches above when there is insufficient room, and clamps coordinates to screen bounds.
- Added deterministic tests for below-caret placement, above-caret placement/right-edge clamping, and left-edge clamping.
- CI validation pending; interactive desktop behavior not yet verified.


## C4.4 final verification — 2026-12-01
- Commit `e81755cb8659333ba7e8c64f747d8efffe56ee41` passed Builder CI #807 and Windows Executable Build #235.
- Up/Down cycling and popup placement changes passed configured CI; interactive Windows desktop behavior is still not directly tested.

## C4.5 — LSP failure recovery and fallback reliability (implementation; CI pending)
- A failed SourceKit-LSP startup/request now discards the client session and cached document state, clearing the transient failure so a later completion request can initialize a fresh client.
- Current request failure still returns an error result; editor keeps its already displayed static candidates and logs that static fallback remains active.
- Added a recovery regression test: first initialization fails, next request creates a new client and returns candidates.
- CI validation pending.


## C5 — Completion quality benchmark (implementation; CI pending)
- Added a deterministic synthetic fixture benchmark in `builder/tests/test_completion_quality_benchmark.py` covering exact-case prefix, case-insensitive prefix, substring fallback, duplicate elimination, safe insertion fallback, and snippet expansion.
- Correctness gates require 5/5 expected candidates at rank 1 and in top 5, 5/5 expected insertions, case-insensitive uniqueness, and exactly one deliberately injected duplicate removed.
- A 1,000-iteration processing-time sample is printed as report-only. Timing is not a CI threshold because shared runner timing varies; the fixtures measure mapping/ranking only, not SourceKit-LSP request latency or real Swift project semantic accuracy.
- Builder CI and Windows EXE validation pending. C5 is not complete until runs are inspected and documentation updated with evidence.


## C5 first CI failure diagnosis — 2026-12-01
- Builder CI #810 failed only the synthetic snippet fixture: test input had an unnecessary backslash before the snippet placeholder, so the expected snippet expansion was not exercised. The benchmark timing test completed and reported about 0.053 ms per fixture-set iteration on that runner (report-only; not a production/LSP latency measurement).
- Correct the fixture string and rerun CI; C5 remains pending.


## C5 duplicate-count assertion correction — 2026-12-01
- Two duplicate pairs are intentionally represented (LoadProfile/loadProfile and Apple/apple), so normalization should remove 2 duplicate entries. The previous benchmark assertion incorrectly expected one; CI caught the fixture-accounting error. This is not a production completion regression. Rerun pending.


## C5 syntax fix — 2026-12-01
- CI #812 exposed a missing closing parenthesis in the corrected duplicate-count assertion, causing benchmark test module import failure (SyntaxError). Fixed assertion syntax and clarified fixture comment. CI rerun pending.

## Next completion roadmap — C6 through C10

Execute only the stage explicitly requested, and validate it before proceeding. Preserve static fallback; do not claim semantic/type-aware or live desktop behavior without evidence.

### C6 — Real-project Completion Corpus & Regression Matrix
**C6 verified (2026-12-01):** Windows SourceKit-LSP Probe #107 passed all 15 corpus checks; Builder CI #823 and Windows Executable Build #251 also passed on commit `29818bb9`. The synthetic corpus and deterministic regression checks are verified. This does not establish broad real-world Swift completion accuracy.
**Goal:** extend synthetic-only tests into reproducible realistic Swift editing contexts.
- Create an original small Swift fixture project (no copied project code) with structs/classes/enums, protocols/extensions, generics, imports, members, and closures. SwiftUI contexts are excluded from this Windows probe unless module support is confirmed.
- Define completion contexts and expected candidates for valid editor snapshots: expression/type, annotation, metatype, cast, function, property, method, standard library, generic, protocol, extension member, closure symbol, class, enum type and enum case.
- Keep declarations separate from the query fixture. Separate package build validity from completion-query context assertions.
- Run corpus through the available Windows probe, inspect reports, and add deterministic CI regression tests.
**Acceptance:** repeatable suite, stable assertions passing, unsupported contexts explicitly documented. Curated fixtures do not establish real-world accuracy.

### C7 — Context-aware Candidate Filtering & Ranking
**Goal:** improve relevance using LSP candidate-kind metadata and syntax-only context detection, without claiming semantic type inference.
- Detect member-access context only when text before the cursor ends with a dot; otherwise use expression context.
- In member-access context, weakly prioritize known LSP member kinds (method/property/field/variable/enum member/constant) as a tie-break after prefix match tiers.
- Do not discard candidates. Unknown kinds retain stable server order after recognized member kinds; expression context preserves server order within prefix tiers.
- Preserve deterministic ordering and result limits; tests cover context detection, ranking, unknown metadata and fallback ordering.
- Do not infer types or filter based on guessed types.
**Acceptance:** unit and regression tests pass; synthetic test fixtures document the ranking behavior. No semantic or real-world ranking-accuracy claim; static fallback unchanged.

### C8 — Completion Editing UX & Snippet Navigation
**Goal:** improve accepted-suggestion editing behavior.
- Audit candidate detail/documentation display and popup selection/accessibility.
- If supported by editor text widget, implement snippet placeholder navigation and cursor placement; otherwise keep plain-text expansion and document limitation.
- Test insertion ranges, cursor position, selection replacement, Unicode/multiline text and snippet edge cases.
- Consider activation/acceptance preferences only if compatible with existing architecture.
**Acceptance:** editor tests and GUI smoke pass; behavior and remaining limitations documented.

### C9 — Live Windows Editor End-to-End Validation
**Goal:** validate in the actual packaged Windows editor, not only CI smoke.
- Prepare a reproducible test checklist on a Windows desktop with supported Swift/SourceKit-LSP configured.
- Validate project open, completion trigger/accept, local symbols, popup keyboard controls, LSP restart/recovery and static fallback.
- Record versions, logs and evidence; don't claim desktop interaction if only headless CI ran.
**Acceptance:** evidence recorded per scenario. If desktop runner is unavailable, explicitly mark blocked/partial instead of treating headless smoke as equivalent.

### C10 — Completion Performance, Stability & Release Gate
**Goal:** establish reliable performance and stability signals.
- Measure request timing, separating debounce, LSP/transport, mapping/ranking and UI delivery; report sample count and median/p95 when enough samples exist.
- Test repeated requests, rapid typing/cancellation, document changes, server recovery, timeout, malformed/empty responses and fallback transitions.
- Gate stable functional/reliability metrics; timing remains report-only until runner variance is characterized.
- Document requirements, capabilities, limitations and regression checklist.
**Acceptance:** stability tests pass, measurements are reproducible and scoped honestly, release readiness and remaining gaps documented.

**Next:** C9 — Live Windows Editor End-to-End Validation. C8 verified on Builder CI #832 and Windows Executable Build #260.


## C8 — Snippet Navigation & Acceptance UX (verified)
- Snippet parsing retains placeholder ranges and explicit final cursor. Completion acceptance selects placeholder 1; Tab advances, Shift-Tab returns, and Tab after the final placeholder exits navigation at $0 when provided. Plain completions place the cursor at the end.
- 225 Python tests passed in Builder CI #832. Windows Executable Build #260 passed the snippet GUI smoke, SwiftUI Mirror smoke, EXE packaging, process launch liveness and artifact upload.
- Evidence: Builder CI #832 and Windows Executable Build #260 links in C8 verification below. C9 follows.


### C8 verification details
- Windows Executable Build #259 initially failed because the new GUI smoke script did not add the repository root to Python import search path; corrected and re-run in #260, which passed. This was test-script setup, not the editor implementation.
- Builder CI #832: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46550299529
- Windows Executable Build #260: https://github.com/shton13275-2/SwiftStudio-Builder/actions/runs/46550299729

## C9 — Live Windows Editor End-to-End Validation (in progress / partial)
- Added builder/windows_ide/validate_completion_e2e.py, executed on a Windows GUI runner by Windows Executable Build workflow.
- Scenarios scripted: open project tree and Swift file; static fallback popup; injected LSP startup failure; recovery with mock LSP; project-local symbol candidates; popup Up/Down; Return acceptance; client recreation after failure. JSON report is uploaded as a workflow artifact.
- Scope limitation: the test uses a deterministic mock LSP for repeatability. Toolchain discovery is recorded, but this harness does not exercise the real SourceKit-LSP process. Manual Windows desktop testing remains unavailable here.
- Windows Executable Build #262 passed: all 10 scripted checks are true; the JSON artifact reports real_sourcekit_lsp=null (not found on runner). Report artifact c9-windows-editor-e2e-report is attached to run #262. Builder CI #834 is still in progress at this update. C9 acceptance is not complete because real SourceKit-LSP and manual desktop scenarios remain blocked.


### C9 execution record — partial (2026-12-01)
- Windows Executable Build #262 passed. All 10 scripted GUI checks were true: project open, Swift file open, static fallback popup, first mocked LSP failure observed, mock LSP recovery, project-local candidate labels, popup Down/Up, Return acceptance, client recreation, static fallback retained.
- Report artifact: c9-windows-editor-e2e-report on run #262. Report explicitly recorded real_sourcekit_lsp=null (toolchain not found on hosted Windows runner).
- Builder CI #834 passed (Python tests, Builder experiments and reusable Simulator build check).
- Remaining C9 blockers: real SourceKit-LSP integration on Windows and manual desktop interaction with supported installed Swift toolchain. C9 remains partial; C10 is not started.
