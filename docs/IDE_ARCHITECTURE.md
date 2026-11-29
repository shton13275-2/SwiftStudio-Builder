# SwiftStudio Windows IDE — Architecture Draft

## Purpose

SwiftStudio is a Windows-first IDE for creating and editing Swift/iOS projects without a Mac. It uses this repository as the cloud build backend: source files are submitted to GitHub, a caller workflow triggers the reusable macOS Simulator build, and the IDE retrieves status and artifacts.

The current Tkinter prototype and starter project generator are implemented. Generated project files include Swift sources, a minimal .xcodeproj, and a shared scheme. CI validates the generated template using xcodebuild on macOS; the Windows UI runtime remains untested on Windows.

## User workflow

1. Create a new SwiftUI project from a built-in template.
2. Edit Swift source and project configuration in the IDE.
3. Connect a GitHub repository and verify access.
4. Submit the project files as a commit.
5. Dispatch the caller workflow with a unique request ID.
6. Show build status, logs, and diagnostics; allow opening the run on GitHub.
7. When complete, list artifacts and download the Simulator app ZIP and reports.
8. Clearly label the output as an unsigned Simulator build, not an installable iPhone IPA.

## Proposed Windows technology

- Python for the initial application and integration layer, matching the currently implemented API client.
- Tkinter for a first lightweight UI prototype.
- Python keyring is used as the interface to Windows Credential Manager; the app explicitly rejects non-Windows or unverified backends.
- Keep GitHub API operations in `builder/integration/github_actions_client.py`; UI code should call it instead of duplicating API logic.

## Initial UI layout

- Menu/toolbar: New Project, Open Project, Save, Connect GitHub, Build.
- Left pane: project file tree.
- Center pane: code editor tabs.
- Bottom pane: build output and diagnostics.
- Status area: current GitHub repository, request ID, run status, and artifact actions.
- Build states: Not submitted, Submitted, Queued, In progress, Succeeded, Failed, Cancelled.

## Integration boundaries

- The token entry is masked and token values are never added to logs or project files.
- The initial connection verifies access to a selected repository using the repository API.
- Tokens are stored only through a verified Windows Credential Manager keyring backend, and only after the repository access check succeeds.
- No token is sent to the macOS build workflow.
- Fine-grained tokens should be restricted to the intended caller repository. Initial repository verification needs metadata read access; source commits and workflow dispatch will require additional permissions before those actions are enabled.
- Request IDs should be unique per build and retained alongside the run ID.
- Build polling should be rate-conscious and stop after completion.
- Artifact downloads should validate archive paths and metadata before extracting; avoid automatic extraction into the project directory.
- Treat project build scripts and dependencies as untrusted. Cloud workflows must not receive secrets.
- Errors should be actionable and redact credentials.

## Source submission safety (preview and explicit-confirmation UI implemented)\n\n`builder/windows_ide/source_submission.py` selects UTF-8 files from a project using a text-extension allowlist. It skips hidden directories, known generated/cache directories, likely-secret filenames, symlinks, NUL-containing/binary or invalid UTF-8 files, and oversized files. Default caps are 1 MB per file, 10 MB total, and 1,000 files. Selection alone never performs network writes. The UI shows selected paths, destination branch, file count, total bytes, and commit message; the user must explicitly confirm the remote commit.\n\n## Scope for first prototype

- Project create/open and file tree.
- Basic Swift text editor with save.
- GitHub repository access verification and Windows Credential Manager storage.
- Submit files, dispatch build, poll status, show diagnostics.
- Artifact listing and download.
- No code signing, provisioning, or IPA export in the first prototype.

## Known prerequisites and limitations

- The external caller-repository workflow has not yet been live-tested.
- The current Builder output is an unsigned iOS Simulator app package; it is not a device-installable IPA.
- The GitHub connection dialog supports branch selection after repository verification; source upload now has a preview and confirmation step. A live Windows test with a user-created fine-grained token has not been performed. Workflow dispatch is still not wired to the UI.
- A real external-repository test requires a suitable Xcode project, a repository the user controls, and appropriately scoped GitHub permissions.
