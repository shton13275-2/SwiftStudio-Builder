# SwiftStudio Windows IDE — Architecture Draft

## Purpose

SwiftStudio is a Windows-first IDE for creating and editing Swift/iOS projects without a Mac. It uses this repository as the cloud build backend: source files are submitted to GitHub, a caller workflow triggers the reusable macOS Simulator build, and the IDE retrieves status and artifacts.

The current Tkinter prototype and starter project generator are implemented. Generated project files include Swift sources, a minimal .xcodeproj, and a shared scheme. CI validates the generated template using xcodebuild on macOS; the Windows UI runtime remains untested on Windows.

## User workflow

1. Create a new SwiftUI project from a built-in template.
2. Edit Swift source and project configuration in the IDE.
3. Connect the project to a GitHub repository and select an existing branch.
4. Submit the changed project files as a commit.
5. Dispatch the caller workflow with a unique request ID.
6. Show build status, logs, and diagnostics; allow opening the run on GitHub.
7. When complete, list artifacts and download the Simulator app ZIP and reports.
8. Clearly label the output as an unsigned Simulator build, not an installable iPhone IPA.

## Proposed Windows technology

- Python for the initial application and integration layer, matching the currently implemented API client.
- Tkinter for a first lightweight UI prototype (available with standard Python distributions; verify on the chosen Windows installation).
- A separate editor component may be evaluated later if syntax highlighting and project navigation are insufficient.
- Keep GitHub API operations in the existing `builder/integration/github_actions_client.py` module; UI code should call it instead of duplicating API logic.

## Initial UI layout

- Menu/toolbar: New Project, Open Project, Save, Connect GitHub, Build.
- Left pane: project file tree.
- Center pane: code editor tabs.
- Bottom pane: build output and diagnostics.
- Right or bottom status area: current GitHub repository/branch, request ID, run status, artifact actions.
- Build states: Not submitted, Submitted, Queued, In progress, Succeeded, Failed, Cancelled.
- Show the GitHub run URL and allow opening it externally.

## Integration boundaries

- UI must not store or display GitHub tokens in plain text.
- Tokens must be stored via a Windows secure credential store integration, not in project files or repository settings. This is not implemented yet.
- Request IDs should be unique per build and retained alongside the run ID.
- Build polling should be rate-conscious and stop after completion.
- Artifact downloads should validate archive paths and metadata before extracting; avoid automatic extraction into the project directory.
- Treat project build scripts and dependencies as untrusted. Cloud workflows must not receive secrets.
- Errors should be actionable and redact credentials.

## Scope for first prototype

- Project create/open and file tree.
- Basic Swift text editor with save.
- GitHub repository/branch configuration.
- Secure credential-store integration before live API use from the UI.
- Submit files, dispatch build, poll status, show logs/diagnostics.
- Artifact listing and download.
- No code signing, provisioning, or IPA export in the first prototype.

## Known prerequisites and limitations

- The external caller-repository workflow has not yet been live-tested.
- The current Builder output is an unsigned iOS Simulator app package; it is not a device-installable IPA.
- A real external-repository test requires a suitable Xcode project, a repository the user controls, and appropriately scoped GitHub permissions.
- The initial UI framework choice is a proposal and should be revisited after a small working prototype.
