# SwiftStudio-Builder Documentation

Start here in this order:

1. [Project Status](PROJECT_STATUS.md) — goals, verified progress, current blockers and acceptance criteria.
2. [AI Handoff & Project Rules](AI_HANDOFF.md) — repository workflow and handoff requirements.
3. [Architecture](ARCHITECTURE.md) — cloud Builder architecture and build flow.
4. [Windows IDE Architecture](IDE_ARCHITECTURE.md) — prototype UI and local completion.
5. [GitHub Integration API](IDE_INTEGRATION_API.md) — source commit, dispatch, polling and artifacts.
6. [Roadmap](ROADMAP.md) — milestones and planned work.
7. [C10 Performance & Stability](C10_PERFORMANCE_STABILITY.md) — final completion-quality stage, metrics, regression evidence and remaining gates.
8. [Windows EXE Build](WINDOWS_EXE_BUILD.md) — packaging and smoke-test limits.
9. [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md) — known repairs and evidence.
10. [Repository Audit (2026-11-29)](REPOSITORY_AUDIT_2026-11-29.md) — independent source review findings and follow-up.

Before changing code, read Project Status and AI Handoff, then the relevant modules and tests. Keep documentation synchronized with verified CI evidence; a queued run is not a pass.
