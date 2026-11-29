# SwiftStudio IDE — GitHub Integration API Contract (draft)

This document defines the GitHub REST API flow for the future Windows SwiftStudio IDE. The Python client implements branch listing, source commit (validates file paths/content and applies file/size limits before creating blobs), dispatch (including requesting returned run details), run-status, artifact-list, and artifact-download operations with mocked unit tests. The Windows connection dialog verifies repository access and loads branches for selection. The source-submit UI previews filtered files, destination, count/size, commit message, and requires explicit confirmation before committing. Workflow dispatch is wired through a build dialog with explicit confirmation. The client requests and displays the returned run ID and URL when GitHub provides run details. Run-status polling, diagnostics, and artifact download UI remain unwired.

## 1. Prepare a caller repository

Copy `templates/swiftstudio-cloud-build.yml` into the caller repository at:

```
.github/workflows/swiftstudio-cloud-build.yml
```

Commit the workflow to the branch that the IDE will dispatch. The template exposes:
- `request_id`: identifier used in result files and artifact name
- `project_path`: relative directory containing an Xcode project/workspace; `.` means repository root
- `scheme`: optional; required only when multiple shared schemes are discovered

The caller workflow invokes the public reusable Builder workflow at `main`.

## 2. Select a branch\n\nThe client lists branches through `GET /repos/{owner}/{repo}/branches` (paged at 100 entries). The Windows GitHub connection dialog populates a read-only branch dropdown after repository access is verified, defaulting to the repository's default branch when available. The chosen branch is kept in session state.\n\n## 3. Dispatch a build

Endpoint:

```
POST /repos/{owner}/{repo}/actions/workflows/swiftstudio-cloud-build.yml/dispatches
```

Request body example:

```json
{
  "ref": "main",
  "inputs": {
    "request_id": "swiftstudio-001",
    "project_path": ".",
    "scheme": "MyApp"
  },
  "return_run_details": true
}
```

Omit `scheme` when the caller project has only one shared scheme. Use the branch or tag that contains the caller workflow for `ref`.

With `return_run_details: true`, GitHub documents a successful response as HTTP 200 with `workflow_run_id`, `run_url`, and `html_url`. Without that option, the endpoint returns HTTP 204 with no response body. The current client requests run details and the Windows dialog displays the returned run ID and URL when present. The IDE still needs a run-status screen and polling implementation. See the [official workflow dispatch endpoint documentation](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event).

## 4. Track run status

Endpoint:

```
GET /repos/{owner}/{repo}/actions/runs/{run_id}
```

Read the returned `status` and `conclusion` fields. Poll with a moderate interval and stop when the run is completed. Keep the run URL available for opening GitHub's detailed logs.

## 5. Retrieve artifacts

List artifacts for the run:

```
GET /repos/{owner}/{repo}/actions/runs/{run_id}/artifacts
```

Find the artifact named `swiftstudio-builder-request-{request_id}`. Check that it is not expired and retain its artifact ID.

Download the archive:

```
GET /repos/{owner}/{repo}/actions/artifacts/{artifact_id}/zip
```

The response redirects to the download location. The IDE should download the ZIP, validate its contents, then read `build-result.json`. The expected files include the request/result JSON, Simulator app ZIP, manifest, package-validation report, and build log when those files were produced.

## 6. Minimal permissions

Use a fine-grained token scoped to the specific caller repository. Planned permission needs:

| Operation | Repository permission |
| --- | --- |
| Push source/project files | Contents: write |
| Dispatch workflow | Actions: write |
| Read run status/logs | Actions: read |
| List/download artifacts | Actions: read |

For a token that only dispatches and retrieves results (no source push), Actions: write is needed to dispatch and Actions: read is sufficient for run/artifact reads. Avoid broader repository permissions.

## 7. Credential handling

- Never embed access tokens in source code, repository files, build requests, logs, or screenshots.
- Do not write a token into the project repository.
- The future Windows IDE must use an OS-secure credential store and avoid showing the token in plain text.
- Do not send credentials into the macOS build workflow. The reusable workflow checks out both repositories with credential persistence disabled and uses read-only repository permissions.
- Caller source is untrusted input. Build scripts may execute during Xcode builds; the workflow must not receive secrets or write permissions.

## 8. Python client (implemented)

Module: `builder/integration/github_actions_client.py`. It reads the token from `SWIFTSTUDIO_GITHUB_TOKEN` or accepts a token at initialization. It provides `push_files()` (commits multiple UTF-8 project files to an existing branch in one Git commit), `submit_and_dispatch()` (commit source files and trigger the workflow in sequence), `dispatch()`, `get_run()`, `list_artifacts()`, and `download_artifact()`. API errors are intentionally reported without echoing credentials. Unit tests cover dispatch payload, run lookup, artifact listing, multi-file commits, submit-and-dispatch orchestration, unsafe paths, token requirement, and invalid inputs.


Example (combined source submission + build trigger):

```python
from builder.integration.github_actions_client import GitHubActionsClient

client = GitHubActionsClient()
client.submit_and_dispatch(
    repository="owner/repo",
    branch="main",
    files={"App.swift": "import SwiftUI\\n..."},
    commit_message="SwiftStudio: submit project",
    workflow="swiftstudio-cloud-build.yml",
    request_id="build-001",
    project_path=".",
)
```

The token must be supplied securely by the caller. This module does not provide Windows secure-storage integration. `push_files()` needs Contents: write; dispatch needs Actions: write; read status/artifacts needs Actions: read.

## 8. API references

- [Create a workflow dispatch event](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event)
- [Get a workflow run](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run)
- [List workflow run artifacts](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts)
- [Download an artifact](https://docs.github.com/en/rest/actions/artifacts#download-an-artifact)
- [Create or update repository contents](https://docs.github.com/en/rest/repos/contents#create-or-update-file-contents)

Status: reusable workflow and caller template are implemented; the Python API helper is implemented with unit tests. Windows UI source submission and workflow dispatch are wired, but have not been tested on a real Windows desktop or against a live token. A separate caller-repository dispatch has not been performed; run tracking and status/artifact retrieval remain pending.


## 9. Windows IDE GitHub connection (implemented prototype)

The Tkinter toolbar now includes **Connect GitHub**. The dialog accepts:
- A repository in `owner/name` format.
- A fine-grained personal access token (masked in the UI), or a blank token field to load a previously stored token.

The IDE verifies repository access with `GET /repos/{owner}/{repo}`. It stores the token only after that check succeeds. The initial check requires repository metadata read access; it does not prove that the token can push source files or dispatch workflows.

Credential storage is isolated in `builder/windows_ide/credential_store.py`. It uses Python keyring only when the active backend is Windows Credential Manager (`WinVaultKeyring` / Windows backend). It refuses to store or load credentials on other platforms or through an unverified backend. Install the optional dependency on Windows with:

```powershell
python -m pip install -r requirements-windows.txt
```

The token is not written to source files, project configuration, logs, or the cloud workflow. The connection dialog itself only verifies repository access and stores the credential. Separate source-submission and cloud-build actions are implemented in the prototype, but live verification on a Windows desktop with a user-created token is still pending.
