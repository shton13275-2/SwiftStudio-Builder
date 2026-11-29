import json
import os
import tempfile
import unittest
from unittest.mock import patch

from builder.integration.github_actions_client import GitHubActionsClient, GitHubAPIError


class GitHubActionsClientTests(unittest.TestCase):
    def setUp(self):
        self.client = GitHubActionsClient(token="unit-test-token")

    @patch.object(GitHubActionsClient, "_request")
    def test_dispatch_payload(self, request):
        self.client.dispatch("owner/repo", "swiftstudio-cloud-build.yml", "main", {
            "request_id": "req-01", "project_path": ".", "scheme": "Demo"
        })
        request.assert_called_once_with(
            "POST",
            "/repos/owner/repo/actions/workflows/swiftstudio-cloud-build.yml/dispatches",
            {"ref": "main", "inputs": {"request_id": "req-01", "project_path": ".", "scheme": "Demo"}},
        )

    @patch.object(GitHubActionsClient, "_request", return_value={"status": "completed"})
    def test_get_run(self, request):
        self.assertEqual(self.client.get_run("owner/repo", 123)["status"], "completed")
        request.assert_called_once_with("GET", "/repos/owner/repo/actions/runs/123")

    @patch.object(GitHubActionsClient, "_request", return_value={"artifacts": []})
    def test_list_artifacts(self, request):
        self.assertEqual(self.client.list_artifacts("owner/repo", 5)["artifacts"], [])
        request.assert_called_once_with("GET", "/repos/owner/repo/actions/runs/5/artifacts")

    @patch.object(GitHubActionsClient, "_request")
    def test_push_files_commits_multiple_files(self, request):
        request.side_effect = [
            {"sha": "blob-a"},
            {"sha": "blob-b"},
            {"object": {"sha": "parent-commit"}},
            {"tree": {"sha": "parent-tree"}},
            {"sha": "new-tree"},
            {"sha": "new-commit"},
            None,
        ]
        result = self.client.push_files("owner/repo", "main", {"App.swift": "print(1)", "Sources/Hello.swift": "print(2)"}, "Add Swift files")
        self.assertEqual(result, "new-commit")
        self.assertEqual(request.call_count, 7)
        self.assertEqual(request.call_args_list[-1].args, (
            "PATCH", "/repos/owner/repo/git/refs/heads/main",
            {"sha": "new-commit", "force": False},
        ))

    def test_push_files_rejects_traversal(self):
        with self.assertRaises(ValueError):
            self.client.push_files("owner/repo", "main", {"../escape.swift": "bad"}, "Commit")
        with self.assertRaises(ValueError):
            self.client.push_files("owner/repo", "main", {"folder\\\\file.swift": "bad"}, "Commit")

    def test_requires_token(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                GitHubActionsClient()

    def test_dispatch_rejects_invalid_repo_workflow_ref(self):
        with self.assertRaises(ValueError):
            self.client.dispatch("badrepo", "build.yml", "main", {})
        with self.assertRaises(ValueError):
            self.client.dispatch("owner/repo", "../build.yml", "main", {})
        with self.assertRaises(ValueError):
            self.client.dispatch("owner/repo", "build.yml", " ", {})


if __name__ == "__main__":
    unittest.main()
