# Roadmap

This is the milestone checklist. See [AI_HANDOFF.md](AI_HANDOFF.md) for the full vision, constraints, rules, and AI continuation instructions.

## v0.1 — Actions scaffold (completed)
- [x] Repository and project direction
- [x] README
- [x] macOS Actions workflow
- [x] Python Builder entry point
- [x] Configuration validation
- [x] Workflow summary/logging

## v0.2 — Swift project inspection (implemented; CI success confirmed)
- [x] Detect Swift source files and package manifests
- [x] Detect Xcode project/workspace containers
- [x] Report recognized project formats
- [x] Export inspection report as JSON
- [x] Add unit tests for detection
- [x] Confirm CI workflow succeeds on GitHub Actions (Run #14 success)

## v0.3 — Swift compile experiment (next)
- [ ] Compile a minimal Swift sample on macOS runner
- [ ] Capture compiler diagnostics and exit status clearly
- [ ] Produce structured build result (success/failure and basic metadata)
- [ ] Add tests/fixtures where applicable
- [ ] Confirm GitHub Actions CI is green

## v0.4 — iOS build prototype (not started)
- [ ] Confirm Xcode/SDK availability and version on selected runner
- [ ] Define and document supported project input format
- [ ] Build a minimal iOS sample app using runner tools
- [ ] Validate generated app bundle output
- [ ] Document what is and is not proven (no installability claims without validation)

## v0.5 — Packaging and artifacts
- [ ] Define supported output types and artifact metadata
- [ ] Validate output structure before packaging
- [ ] Package verified build output
- [ ] Upload artifact and report its link/metadata
- [ ] Test artifact retrieval path

## Later — Builder integration
- [ ] Design a reusable workflow interface for app repositories
- [ ] Define build request/result schema
- [ ] Investigate safe workflow triggering and permissions
- [ ] Provide machine-readable status/log/artifact information for future IDE
- [ ] Test integration end-to-end

## Later — Windows SwiftStudio IDE
- [ ] Create project and edit Swift sources on Windows
- [ ] Connect project to a GitHub repository
- [ ] Push project changes automatically/user-confirmed as appropriate
- [ ] Trigger cloud build
- [ ] Show status and diagnostics
- [ ] Retrieve artifacts

## Later — IPA and signing research
- [ ] Research supported archive/export workflow using current Xcode runner
- [ ] Identify signing/provisioning requirements and constraints
- [ ] Define validation for generated IPA structure and metadata
- [ ] Test installation only in an authorized, supported environment
- [ ] Document distinctions between unsigned output, signed output, and installable output

## Completion rule

A milestone is complete only when its implementation, relevant tests, documentation, and CI/validation evidence are complete. A green CI run only confirms the steps included in that workflow; it does not automatically confirm future milestones.
