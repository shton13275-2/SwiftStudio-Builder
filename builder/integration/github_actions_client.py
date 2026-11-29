"""Small GitHub Actions API client for SwiftStudio Builder integration.

Credentials are read from SWIFTSTUDIO_GITHUB_TOKEN. Never print or persist them.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

API_ROOT = "https://api.github.com"
USER_AGENT = "SwiftStudio-Builder"


class GitHubAPIError(RuntimeError):
    """Raised for GitHub API errors without exposing credentials."""


class GitHubActionsClient:
    def __init__(self, token: str | None = None) -> None:
        self.token = token or os.environ.get("SWIFTSTUDIO_GITHUB_TOKEN")
        if not self.token:
            raise ValueError("Set SWIFTSTUDIO_GITHUB_TOKEN before using the client.")

    def _request(self, method: str, endpoint: str, payload: dict[str, Any] | None = None) -> Any:
        url = endpoint if endpoint.startswith("https://") else f"{API_ROOT}{endpoint}"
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
            # Do not echo request headers, URL query strings, or token.
            raise GitHubAPIError(f"GitHub API returned HTTP {exc.code}.") from None
        except urllib.error.URLError as exc:
            raise GitHubAPIError("Unable to reach GitHub API.") from None

    def push_files(self, repository: str, branch: str, files: dict[str, str], message: str) -> str:
        """Commit multiple UTF-8 text files to an existing branch in one commit."""
        import base64

        if not repository or "/" not in repository:
            raise ValueError("repository must be owner/name.")
        if not branch.strip() or not message.strip() or not files:
            raise ValueError("branch, commit message, and files must not be empty.")
        entries = []
        for path, text_content in files.items():
            if (
                not isinstance(path, str)
                or not path
                or path.startswith("/")
                or "\\" in path
                or any(segment in {"", ".", ".."} for segment in path.split("/"))
            ):
                raise ValueError(f"Unsafe repository-relative file path: {path!r}")
            blob = self._request(
                "POST",
                f"/repos/{repository}/git/blobs",
                {"content": base64.b64encode(text_content.encode("utf-8")).decode("ascii"), "encoding": "base64"},
            )
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})

        ref_data = self._request("GET", f"/repos/{repository}/git/ref/heads/{branch}")
        parent_sha = ref_data["object"]["sha"]
        parent_commit = self._request("GET", f"/repos/{repository}/git/commits/{parent_sha}")
        tree = self._request(
            "POST",
            f"/repos/{repository}/git/trees",
            {"base_tree": parent_commit["tree"]["sha"], "tree": entries},
        )
        commit = self._request(
            "POST",
            f"/repos/{repository}/git/commits",
            {"message": message, "tree": tree["sha"], "parents": [parent_sha]},
        )
        self._request(
            "PATCH",
            f"/repos/{repository}/git/refs/heads/{branch}",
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
        if not request_id.strip():
            raise ValueError("request_id must not be empty.")
        commit_sha = self.push_files(repository, branch, files, commit_message)
        inputs = {"request_id": request_id, "project_path": project_path}
        if scheme:
            inputs["scheme"] = scheme
        self.dispatch(repository, workflow, branch, inputs)
        return commit_sha

    def dispatch(self, repository: str, workflow: str, ref: str, inputs: dict[str, str]) -> None:
        if not repository or "/" not in repository:
            raise ValueError("repository must be owner/name.")
        if not workflow or "/" in workflow or workflow in {".", ".."}:
            raise ValueError("workflow must be a workflow filename.")
        if not ref.strip():
            raise ValueError("ref must not be empty.")
        self._request(
            "POST",
            f"/repos/{repository}/actions/workflows/{workflow}/dispatches",
            {"ref": ref, "inputs": inputs},
        )

    def get_run(self, repository: str, run_id: int) -> dict[str, Any]:
        return self._request("GET", f"/repos/{repository}/actions/runs/{int(run_id)}")

    def list_artifacts(self, repository: str, run_id: int) -> dict[str, Any]:
        return self._request("GET", f"/repos/{repository}/actions/runs/{int(run_id)}/artifacts")

    def download_artifact(self, repository: str, artifact_id: int, destination: str) -> None:
        url = f"{API_ROOT}/repos/{repository}/actions/artifacts/{int(artifact_id)}/zip"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": USER_AGENT,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                with open(destination, "wb") as output:
                    output.write(response.read())
        except urllib.error.HTTPError as exc:
            raise GitHubAPIError(f"Artifact download returned HTTP {exc.code}.") from None
        except urllib.error.URLError as exc:
            raise GitHubAPIError("Unable to download artifact.") from None
