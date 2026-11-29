# SwiftStudio IDE — GitHub Integration API

## Purpose

The Windows IDE connects to a caller repository, commits selected source files when explicitly confirmed, dispatches a caller workflow, reads run/job status and logs, and downloads artifacts.

## Caller workflow setup

1. Copy `templates/swiftstudio-cloud-build.yml` to `.github/workflows/swiftstudio-cloud-build.yml` in the caller repository.
2. Commit the workflow file to the selected branch.
3. Commit source before dispatch (the Build button does not implicitly upload local edits).
4. The caller workflow invokes the reusable Builder workflow on macOS and supports `simulator` and `device_ipa` targets.

Reusable workflow and Builder checkout currently reference `main`; version pinning/reproducibility is an open audit item.

## Request inputs

The caller workflow exposes:
- `request_id`: correlation ID for artifacts and reports.
- `project_path`: repository-relative project folder; `.` means repository root.
- `target`: `simulator` or `device_ipa`.
- `scheme`: optional shared scheme; required if more than one shared scheme exists.

The request validator rejects absolute paths, traversal segments, Windows separators, unsupported targets, unknown fields, and invalid request IDs.

## GitHub API operations

The client module is `builder/integration/github_actions_client.py`.

| Operation | API use | Purpose |
|---|---|---|
| Verify repository | `GET /repos/{owner}/{repo}` | Confirm repository access and canonical name |
| Branch list | `GET /repos/{owner}/{repo}/branches` paged | Choose a branch |
| Source commit | Git blobs/tree/commit/ref APIs | Create one commit of selected source files |
| Dispatch | `POST /repos/{owner}/{repo}/actions/workflows/{workflow}/dispatches` | Start the caller workflow |
| Run status | `GET /repos/{owner}/{repo}/actions/runs/{run_id}` | Status/conclusion and URL |
| Jobs | `GET /repos/{owner}/{repo}/actions/runs/{run_id}/jobs` | Job and step details |
| Job logs | `GET /repos/{owner}/{repo}/actions/jobs/{job_id}/logs` | Retrieve selected job logs |
| Artifact list | `GET /repos/{owner}/{repo}/actions/runs/{run_id}/artifacts` | List nonexpired artifacts |
| Artifact download | `GET /repos/{owner}/{repo}/actions/artifacts/{artifact_id}/zip` | Stream ZIP to disk |

API request paths are now restricted to safe relative API paths so a bearer token is not sent to arbitrary caller-supplied HTTPS URLs.

The client requests workflow dispatch run details when supported and displays the returned run ID/URL when available. If details are not returned, the user can manually enter a run ID in Check Build.

## Source commit safeguards

- Submission selection is allowlisted and bounded (default 1 MB/file, 10 MB total, 1,000 files).
- Supports UTF-8 text and allowlisted binary assets.
- Excludes known credential filenames, generated directories, symlinks, and most hidden paths; eligible workflow files are included for review.
- Suspicious filename patterns produce review warnings.
- The UI previews selected files, size/count, repository/branch and commit message; a second explicit confirmation is required before committing.
- Remote paths at the same filenames can be overwritten.
- Filtering is not a guarantee that secrets are absent.

## Run tracking, diagnostics and artifacts

The UI supports:
- Manual Check Build for run status, job/step summaries and artifact count.
- Retrieval of a selected job log and extraction of diagnostic lines.
- Artifact selection and save destination.
- Size-limited streaming download (default cap 500 MB), temporary file, atomic replacement, and explicit overwrite confirmation.
- ZIP inspection without extraction: manifest metadata and SHA-256/size verification when an unambiguous artifact file exists.
- Auto Track background polling for a dispatched run.

Some operations (Connect GitHub, source commit, Check Build listings, artifact download/inspection) currently run synchronously and may block the UI. Moving them to worker threads is a P1 repair item. Sync Preview already uses a worker.

## Permissions

Fine-grained token permission requirements depend on enabled actions:

| Action | Required repository permission |
|---|---|
| Verify repo and list branches | Metadata: read |
| Commit source | Contents: write |
| Dispatch workflow | Actions: write |
| Read run/job status and artifacts | Actions: read |

Give a token access only to the intended repository and only the permissions needed.

## Credential handling

- `builder/windows_ide/credential_store.py` uses keyring only when the active backend is verified as Windows Credential Manager.
- Token is stored after repository access verification.
- Client errors avoid echoing tokens; job logs are redacted for the exact token string.
- Download redirects require HTTPS and strip Authorization.
- The reusable workflow does not receive the Windows token; checkout credential persistence is disabled.

## Testing and limitations

- GitHub API client unit tests mock API responses; they do not perform live repository writes or workflow dispatch.
- The Windows EXE build CI is a process-liveness smoke test only.
- Full Windows GUI/token/source/dispatch validation and a separate live caller-repository build remain unverified.
- Unsigned device IPA is not directly installable on a normal physical iPhone/iPad.
- Sync Preview is read-only; no deletion/remote-sync commit operation is implemented.

## Related documentation

- [Windows IDE Architecture](IDE_ARCHITECTURE.md)
- [Project Status](PROJECT_STATUS.md)
- [Repository Audit](REPOSITORY_AUDIT_2026-11-29.md)
- [Repair Backlog](REPAIR_BACKLOG_2026-11-29.md)
