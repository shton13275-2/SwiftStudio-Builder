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
