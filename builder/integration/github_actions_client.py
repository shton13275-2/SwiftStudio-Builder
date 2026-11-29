"""Small GitHub Actions API client for SwiftStudio Builder integration.

Credentials are supplied by the caller and must never be logged or persisted here.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_ROOT = "https://api.github.com"
USER_AGENT = "SwiftStudio-Builder"
REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class GitHubAPIError(RuntimeError):
    """Raised for GitHub API errors without exposing credentials."""


class _HTTPSNoAuthRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Follow HTTPS download redirects without forwarding API authorization."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlparse(newurl).scheme.lower() != "https":
            return None
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            for header in list(redirected.headers):
                if header.lower() == "authorization":
                    redirected.remove_header(header)
            for header in list(redirected.unredirected_hdrs):
                if header.lower() == "authorization":
                    redirected.remove_header(header)
                    redirected.remove_unredirected_header(header)
        return redirected


def _open_download(request, timeout):
    opener = urllib.request.build_opener(_HTTPSNoAuthRedirectHandler())
    return opener.open(request, timeout=timeout)


def extract_diagnostics(log_text: str) -> list[str]:
    """Extract Swift/Xcode error, warning, and note lines from a workflow log."""
    if not isinstance(log_text, str):
        raise TypeError("log_text must be a string.")
    location_pattern = re.compile(r"\.swift:\d+(?::\d+)?:\s*(?:error|warning|note):", re.IGNORECASE)
    generic_pattern = re.compile(r"(?:^|\s)(?:error|warning|note):", re.IGNORECASE)
    found: list[str] = []
    for line_number, line in enumerate(log_text.splitlines(), start=1):
        if location_pattern.search(line) or generic_pattern.search(line):
            found.append(f"Log line {line_number}: {line.strip()}")
    return found


class GitHubActionsClient:
    def __init__(self, token: str | None = None) -> None:
        self.token = token or os.environ.get("SWIFTSTUDIO_GITHUB_TOKEN")
        if not self.token:
            raise ValueError("Set a GitHub token before using the client.")

    def _request(self, method: str, endpoint: str, payload: dict[str, Any] | None = None) -> Any:
        if (
            not isinstance(endpoint, str)
            or not endpoint.startswith("/")
            or endpoint.startswith("//")
            or "\\" in endpoint
            or any(ord(ch) < 32 for ch in endpoint)
        ):
            raise ValueError("GitHub API endpoint must be a safe relative API path.")
        url = f"{API_ROOT}{endpoint}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": USER_AGENT,
                **({"Content-Type": "application/json"} if data is not None else {}),
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read()
                return json.loads(raw.decode("utf-8")) if raw else None
        except urllib.error.HTTPError as exc:
            raise GitHubAPIError(f"GitHub API returned HTTP {exc.code}.") from None
        except urllib.error.URLError:
            raise GitHubAPIError("Unable to reach GitHub API.") from None

    @staticmethod
    def _repository_path(repository: str) -> str:
        if not isinstance(repository, str) or not repository.strip():
            raise ValueError("Repository must use owner/name format.")
        parts = repository.strip().split("/")
        if len(parts) != 2 or not all(parts) or any(part in {".", ".."} for part in parts):
            raise ValueError("Repository must use owner/name format.")
        return "/".join(urllib.parse.quote(part, safe="") for part in parts)

    def list_repository_tree(self, repository: str, branch: str) -> dict[str, str]:
        """Return repository blob paths and SHAs; fail closed if GitHub truncates the tree."""
        if not isinstance(branch, str) or not branch.strip() or any(ord(ch) < 32 for ch in branch):
            raise ValueError("branch must be a non-empty single-line string.")
        repository_path = self._repository_path(repository)
        encoded_branch = urllib.parse.quote(branch, safe="")
        ref_data = self._request("GET", f"/repos/{repository_path}/git/ref/heads/{encoded_branch}")
        commit_sha = ref_data.get("object", {}).get("sha")
        if not isinstance(commit_sha, str) or not commit_sha:
            raise GitHubAPIError("GitHub returned an invalid branch reference.")
        commit_data = self._request("GET", f"/repos/{repository_path}/git/commits/{commit_sha}")
        tree_sha = commit_data.get("tree", {}).get("sha")
        if not isinstance(tree_sha, str) or not tree_sha:
            raise GitHubAPIError("GitHub returned an invalid commit tree.")
        tree_data = self._request("GET", f"/repos/{repository_path}/git/trees/{tree_sha}?recursive=1")
        if not isinstance(tree_data, dict) or not isinstance(tree_data.get("tree"), list):
            raise GitHubAPIError("GitHub returned an unexpected repository tree.")
        if tree_data.get("truncated"):
            raise GitHubAPIError("Repository tree is too large to safely preview; no sync was performed.")
        return {
            item["path"]: item["sha"]
            for item in tree_data["tree"]
            if isinstance(item, dict) and item.get("type") == "blob"
            and isinstance(item.get("path"), str) and isinstance(item.get("sha"), str)
        }

    def get_repository(self, repository: str) -> dict[str, Any]:
        """Verify that the token can read the selected repository."""
        path = self._repository_path(repository)
        return self._request("GET", f"/repos/{path}")

    def list_branches(self, repository: str) -> list[str]:
        """Return branch names available to the token, across API pages."""
        repository_path = self._repository_path(repository)
        names: list[str] = []
        page = 1
        while True:
            result = self._request(
                "GET",
                f"/repos/{repository_path}/branches?per_page=100&page={page}",
            )
            if not isinstance(result, list):
                raise GitHubAPIError("GitHub returned an unexpected branch-list response.")
            names.extend(item["name"] for item in result if isinstance(item, dict) and item.get("name"))
            if len(result) < 100:
                break
            page += 1
        return names

    def push_files(self, repository: str, branch: str, files: dict[str, str | bytes], message: str) -> str:
        """Commit multiple UTF-8 text files to an existing branch in one commit."""
        import base64

        repository_path = self._repository_path(repository)
        if not isinstance(branch, str) or not branch.strip() or any(ord(ch) < 32 for ch in branch) or not isinstance(message, str) or not message.strip() or not isinstance(files, dict) or not files:
            raise ValueError("branch, commit message, and files must not be empty.")
        if len(files) > 1000:
            raise ValueError("Source submission exceeds the 1,000-file limit.")
        validated_files = []
        total_bytes = 0
        for path, text_content in files.items():
            if (
                not isinstance(path, str)
                or not path
                or path.startswith("/")
                or any(ch in path for ch in (chr(92), ":"))
                or any(ord(ch) < 32 for ch in path)
                or any(segment in {"", ".", "..", ".git"} for segment in path.split("/"))
                or not isinstance(text_content, (str, bytes))
            ):
                raise ValueError(f"Unsafe repository-relative file path or content: {path!r}")
            raw_content = text_content.encode("utf-8") if isinstance(text_content, str) else text_content
            size = len(raw_content)
            if size > 1_000_000 or total_bytes + size > 10_000_000:
                raise ValueError("Source submission exceeds the file or total-size limit.")
            total_bytes += size
            validated_files.append((path, text_content))
        validated_paths = {path for path, _text in validated_files}
        for path in validated_paths:
            parts = path.split("/")
            if any("/".join(parts[:index]) in validated_paths for index in range(1, len(parts))):
                raise ValueError(f"Conflicting repository paths: {path!r}")
        encoded_branch = urllib.parse.quote(branch, safe="")
        entries = []
        for path, text_content in validated_files:
            raw_content = text_content.encode("utf-8") if isinstance(text_content, str) else text_content
            blob = self._request(
                "POST",
                f"/repos/{repository_path}/git/blobs",
                {"content": base64.b64encode(raw_content).decode("ascii"), "encoding": "base64"},
            )
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})

        ref_data = self._request("GET", f"/repos/{repository_path}/git/ref/heads/{encoded_branch}")
        parent_sha = ref_data["object"]["sha"]
        parent_commit = self._request("GET", f"/repos/{repository_path}/git/commits/{parent_sha}")
        tree = self._request(
            "POST",
            f"/repos/{repository_path}/git/trees",
            {"base_tree": parent_commit["tree"]["sha"], "tree": entries},
        )
        commit = self._request(
            "POST",
            f"/repos/{repository_path}/git/commits",
            {"message": message, "tree": tree["sha"], "parents": [parent_sha]},
        )
        self._request(
            "PATCH",
            f"/repos/{repository_path}/git/refs/heads/{encoded_branch}",
            {"sha": commit["sha"], "force": False},
        )
        return commit["sha"]

    def submit_and_dispatch(
        self,
        repository: str,
        branch: str,
        files: dict[str, str],
        commit_message: str,
        workflow: str,
        request_id: str,
        project_path: str = ".",
        scheme: str = "",
    ) -> str:
        """Commit project files, then dispatch its cloud build. Returns the commit SHA."""
        if not isinstance(request_id, str) or not REQUEST_ID_PATTERN.fullmatch(request_id):
            raise ValueError("request_id must be 1-64 safe characters.")
        if not isinstance(project_path, str) or not project_path.strip():
            raise ValueError("project_path must be a non-empty relative path.")
        if project_path != "." and (
            len(project_path) > 240
            or project_path.startswith("/")
            or "\\" in project_path
            or ":" in project_path
            or any(part in {"", ".", ".."} for part in project_path.split("/"))
        ):
            raise ValueError("project_path must be a safe workspace-relative POSIX path.")
        if scheme not in (None, "") and (not isinstance(scheme, str) or not scheme.strip() or len(scheme) > 120 or any(ord(ch) in (10, 13) for ch in scheme)):
            raise ValueError("scheme must be a single-line string up to 120 characters.")
        if not isinstance(workflow, str) or not workflow.strip() or "/" in workflow or "\\" in workflow or workflow in {".", ".."}:
            raise ValueError("workflow must be a workflow filename.")
        if not isinstance(branch, str) or not branch.strip():
            raise ValueError("branch must not be empty.")
        commit_sha = self.push_files(repository, branch, files, commit_message)
        inputs = {"request_id": request_id, "project_path": project_path}
        if scheme:
            inputs["scheme"] = scheme
        self.dispatch(repository, workflow, branch, inputs)
        return commit_sha

    def dispatch(self, repository: str, workflow: str, ref: str, inputs: dict[str, str]) -> dict[str, Any] | None:
        repository_path = self._repository_path(repository)
        if not isinstance(workflow, str) or not workflow.strip() or "/" in workflow or "\\" in workflow or workflow in {".", ".."}:
            raise ValueError("workflow must be a workflow filename.")
        if not isinstance(ref, str) or not ref.strip():
            raise ValueError("ref must not be empty.")
        if not isinstance(inputs, dict) or any(not isinstance(key, str) or not isinstance(value, str) for key, value in inputs.items()):
            raise ValueError("workflow inputs must be a dictionary of string keys and values.")
        return self._request(
            "POST",
            f"/repos/{repository_path}/actions/workflows/{urllib.parse.quote(workflow, safe='')}/dispatches",
            {"ref": ref, "inputs": inputs, "return_run_details": True},
        )

    @staticmethod
    def _positive_id(value: int, label: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{label} must be a positive integer.")
        return value

    def get_run(self, repository: str, run_id: int) -> dict[str, Any]:
        run_id = self._positive_id(run_id, "run_id")
        repository_path = self._repository_path(repository)
        return self._request("GET", f"/repos/{repository_path}/actions/runs/{run_id}")

    def list_jobs(self, repository: str, run_id: int) -> dict[str, Any]:
        """Return job and step summaries for a workflow run."""
        run_id = self._positive_id(run_id, "run_id")
        repository_path = self._repository_path(repository)
        result = self._request("GET", f"/repos/{repository_path}/actions/runs/{run_id}/jobs")
        if not isinstance(result, dict) or not isinstance(result.get("jobs"), list):
            raise GitHubAPIError("GitHub returned an unexpected workflow-jobs response.")
        return result

    def fetch_job_logs(self, repository: str, job_id: int, max_bytes: int = 2_000_000) -> str:
        """Fetch plain-text job logs, following GitHub's temporary redirect."""
        job_id = self._positive_id(job_id, "job_id")
        if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes <= 0:
            raise ValueError("max_bytes must be a positive integer.")
        repository_path = self._repository_path(repository)
        request = urllib.request.Request(
            f"{API_ROOT}/repos/{repository_path}/actions/jobs/{job_id}/logs",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": USER_AGENT,
            },
        )
        try:
            with _open_download(request, timeout=60) as response:
                raw = response.read(max_bytes + 1)
        except urllib.error.HTTPError as exc:
            raise GitHubAPIError(f"Job log download returned HTTP {exc.code}.") from None
        except urllib.error.URLError:
            raise GitHubAPIError("Unable to download workflow job logs.") from None
        truncated = len(raw) > max_bytes
        text_content = raw[:max_bytes].decode("utf-8", errors="replace")
        text_content = text_content.replace(self.token, "[REDACTED TOKEN]")
        if truncated:
            text_content += "\n\n[Log truncated at configured size limit.]"
        return text_content

    def list_artifacts(self, repository: str, run_id: int) -> dict[str, Any]:
        run_id = self._positive_id(run_id, "run_id")
        repository_path = self._repository_path(repository)
        return self._request("GET", f"/repos/{repository_path}/actions/runs/{run_id}/artifacts")

    def download_artifact(
        self, repository: str, artifact_id: int, destination: str,
        *, max_bytes: int = 500_000_000, allow_overwrite: bool = False,
    ) -> None:
        """Stream a ZIP artifact to disk with a size cap and atomic destination update."""
        import tempfile

        artifact_id = self._positive_id(artifact_id, "artifact_id")
        if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes <= 0:
            raise ValueError("max_bytes must be a positive integer.")
        repository_path = self._repository_path(repository)
        target = os.path.abspath(os.fspath(destination))
        parent = os.path.dirname(target) or os.getcwd()
        if os.path.exists(target) and not allow_overwrite:
            raise FileExistsError("Destination already exists; explicit overwrite confirmation is required.")
        url = f"{API_ROOT}/repos/{repository_path}/actions/artifacts/{int(artifact_id)}/zip"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": USER_AGENT,
            },
        )
        temporary_path = None
        try:
            with _open_download(request, timeout=60) as response:
                content_length = response.headers.get("Content-Length")
                if content_length:
                    try:
                        if int(content_length) > max_bytes:
                            raise GitHubAPIError("Artifact exceeds the configured download size limit.")
                    except ValueError:
                        pass
                fd, temporary_path = tempfile.mkstemp(prefix=".swiftstudio-artifact-", suffix=".tmp", dir=parent)
                total = 0
                with os.fdopen(fd, "wb") as output:
                    while True:
                        chunk = response.read(min(1024 * 1024, max_bytes + 1 - total))
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > max_bytes:
                            raise GitHubAPIError("Artifact exceeds the configured download size limit.")
                        output.write(chunk)
            if os.path.exists(target) and not allow_overwrite:
                raise FileExistsError("Destination already exists; explicit overwrite confirmation is required.")
            os.replace(temporary_path, target)
            temporary_path = None
        except urllib.error.HTTPError as exc:
            raise GitHubAPIError(f"Artifact download returned HTTP {exc.code}.") from None
        except urllib.error.URLError:
            raise GitHubAPIError("Unable to download artifact.") from None
        finally:
            if temporary_path and os.path.exists(temporary_path):
                try:
                    os.remove(temporary_path)
                except OSError:
                    pass
