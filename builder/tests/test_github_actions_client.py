import base64
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from builder.integration.github_actions_client import GitHubActionsClient, GitHubAPIError


class GitHubActionsClientTests(unittest.TestCase):
    def setUp(self):
        self.client = GitHubActionsClient(token="unit-test-token")

    @patch.object(GitHubActionsClient, "_request", return_value={"workflow_run_id": 987, "html_url": "https://github.com/owner/repo/actions/runs/987"})
    def test_dispatch_payload_and_run_details(self, request):
        result = self.client.dispatch("owner/repo", "swiftstudio-cloud-build.yml", "main", {
            "request_id": "req-01", "project_path": ".", "scheme": "Demo"
        })
        self.assertEqual(result["workflow_run_id"], 987)
        request.assert_called_once_with(
            "POST",
            "/repos/owner/repo/actions/workflows/swiftstudio-cloud-build.yml/dispatches",
            {"ref": "main", "inputs": {"request_id": "req-01", "project_path": ".", "scheme": "Demo"}, "return_run_details": True},
        )

    @patch.object(GitHubActionsClient, "_request", side_effect=[[{"name": f"branch-{i}"} for i in range(100)], [{"name": "feature"}]])
    def test_list_branches_paginates(self, request):
        branches = self.client.list_branches("owner/repo")
        self.assertEqual(len(branches), 101)
        self.assertEqual(branches[-1], "feature")
        self.assertEqual(request.call_args_list[0].args, ("GET", "/repos/owner/repo/branches?per_page=100&page=1"))
        self.assertEqual(request.call_args_list[1].args, ("GET", "/repos/owner/repo/branches?per_page=100&page=2"))

    @patch.object(GitHubActionsClient, "_request")
    def test_list_repository_tree_returns_blob_paths(self, request):
        request.side_effect = [
            {"object": {"sha": "commit-sha"}},
            {"tree": {"sha": "tree-sha"}},
            {"tree": [{"type": "blob", "path": "App.swift", "sha": "blob-a"}, {"type": "tree", "path": "Sources"}], "truncated": False},
        ]
        result = self.client.list_repository_tree("owner/repo", "main")
        self.assertEqual(result, {"App.swift": "blob-a"})
        self.assertEqual(request.call_count, 3)
        self.assertEqual(request.call_args_list[2].args[1], "/repos/owner/repo/git/trees/tree-sha?recursive=1")

    @patch.object(GitHubActionsClient, "_request")
    def test_list_repository_tree_fails_closed_when_truncated(self, request):
        request.side_effect = [
            {"object": {"sha": "commit-sha"}},
            {"tree": {"sha": "tree-sha"}},
            {"tree": [], "truncated": True},
        ]
        with self.assertRaises(GitHubAPIError):
            self.client.list_repository_tree("owner/repo", "main")

    @patch.object(GitHubActionsClient, "_request", return_value={"full_name": "owner/repo"})
    def test_get_repository(self, request):
        result = self.client.get_repository("owner/repo")
        self.assertEqual(result["full_name"], "owner/repo")
        request.assert_called_once_with("GET", "/repos/owner/repo")

    def test_repository_path_rejects_invalid_names(self):
        for repository in ("owner", "owner/repo/extra", "../repo", "owner/.."):
            with self.subTest(repository=repository):
                with self.assertRaises(ValueError):
                    self.client.get_repository(repository)

    def test_run_and_artifact_ids_must_be_positive_integers(self):
        for invalid in (0, -1, True, "123", 2.5):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.client.get_run("owner/repo", invalid)
                with self.assertRaises(ValueError):
                    self.client.list_artifacts("owner/repo", invalid)
                with self.assertRaises(ValueError):
                    self.client.list_jobs("owner/repo", invalid)
                with self.assertRaises(ValueError):
                    self.client.download_artifact("owner/repo", invalid, "artifact.zip")

    @patch.object(GitHubActionsClient, "_request", return_value={"status": "completed"})
    def test_get_run(self, request):
        self.assertEqual(self.client.get_run("owner/repo", 123)["status"], "completed")
        request.assert_called_once_with("GET", "/repos/owner/repo/actions/runs/123")

    @patch.object(GitHubActionsClient, "_request", return_value={"jobs": [{"name": "build"}]})
    def test_list_jobs(self, request):
        self.assertEqual(self.client.list_jobs("owner/repo", 5)["jobs"], [{"name": "build"}])
        request.assert_called_once_with("GET", "/repos/owner/repo/actions/runs/5/jobs")

    @patch.object(GitHubActionsClient, "_request", return_value={"jobs": "invalid"})
    def test_list_jobs_rejects_unexpected_response(self, request):
        with self.assertRaises(GitHubAPIError):
            self.client.list_jobs("owner/repo", 5)

    def test_extract_diagnostics_finds_swift_error_warning_and_notes(self):
        from builder.integration.github_actions_client import extract_diagnostics
        log = "\n".join([
            "CompileSwift normal arm64",
            "/tmp/App.swift:12:8: error: cannot find type 'Foo'",
            "/tmp/App.swift:13:2: warning: unused variable",
            "note: see declaration above",
            "Build succeeded",
        ])
        result = extract_diagnostics(log)
        self.assertEqual(len(result), 3)
        self.assertIn("error: cannot find type", result[0])
        self.assertIn("warning: unused variable", result[1])
        self.assertIn("note: see declaration", result[2])

    def test_extract_diagnostics_ignores_non_diagnostic_lines_and_validates_input(self):
        from builder.integration.github_actions_client import extract_diagnostics
        self.assertEqual(extract_diagnostics("compile succeeded\nno issues"), [])
        with self.assertRaises(TypeError):
            extract_diagnostics(None)

    def test_redirect_handler_strips_authorization_and_requires_https(self):
        from email.message import Message
        from builder.integration.github_actions_client import _HTTPSNoAuthRedirectHandler
        from urllib.request import Request
        handler = _HTTPSNoAuthRedirectHandler()
        request = Request(
            "https://api.github.com/repos/owner/repo/actions/jobs/42/logs",
            headers={"Authorization": "Bearer unit-test-token", "User-Agent": "test"},
        )
        redirected = handler.redirect_request(
            request, None, 302, "Found", Message(),
            "https://download.example.test/temporary-log.zip",
        )
        self.assertIsNotNone(redirected)
        self.assertIsNone(redirected.get_header("Authorization"))
        self.assertEqual(redirected.get_header("User-agent"), "test")
        self.assertIsNone(handler.redirect_request(
            request, None, 302, "Found", Message(), "http://unsafe.example.test/file"
        ))

    @patch("builder.integration.github_actions_client._open_download")
    def test_fetch_job_logs_returns_text_and_redacts_token(self, open_download):
        from unittest.mock import MagicMock
        response = MagicMock()
        response.read.return_value = b"unit-test-token leaked in output"
        response.__enter__.return_value = response
        open_download.return_value = response
        logs = self.client.fetch_job_logs("owner/repo", 42)
        self.assertEqual(logs, "[REDACTED TOKEN] leaked in output")
        request = open_download.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.github.com/repos/owner/repo/actions/jobs/42/logs")
        self.assertEqual(request.get_header("Authorization"), "Bearer unit-test-token")

    @patch("builder.integration.github_actions_client._open_download")
    def test_fetch_job_logs_truncates_oversized_content(self, open_download):
        from unittest.mock import MagicMock
        response = MagicMock()
        response.read.return_value = b"abcdef"
        response.__enter__.return_value = response
        open_download.return_value = response
        result = self.client.fetch_job_logs("owner/repo", 8, max_bytes=3)
        self.assertTrue(result.startswith("abc"))
        self.assertIn("truncated", result.lower())

    def test_fetch_job_logs_rejects_invalid_id_and_size(self):
        for bad_id in (0, -1, True, "42"):
            with self.assertRaises(ValueError):
                self.client.fetch_job_logs("owner/repo", bad_id)
        for bad_size in (0, -1, True, "10"):
            with self.assertRaises(ValueError):
                self.client.fetch_job_logs("owner/repo", 1, bad_size)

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
        self.assertEqual(request.call_args_list[0].args[2]["content"], base64.b64encode(b"print(1)").decode("ascii"))
        self.assertEqual(request.call_args_list[1].args[2]["content"], base64.b64encode(b"print(2)").decode("ascii"))
        self.assertEqual(request.call_args_list[-1].args, (
            "PATCH", "/repos/owner/repo/git/refs/heads/main",
            {"sha": "new-commit", "force": False},
        ))

    @patch.object(GitHubActionsClient, "_request")
    def test_push_files_commits_binary_content_as_base64(self, request):
        request.side_effect = [
            {"sha": "binary-blob"},
            {"object": {"sha": "parent-commit"}},
            {"tree": {"sha": "parent-tree"}},
            {"sha": "new-tree"},
            {"sha": "new-commit"},
            None,
        ]
        payload = b"\\x89PNG\\x00image-data"
        result = self.client.push_files("owner/repo", "main", {"Assets/icon.png": payload}, "Add icon")
        self.assertEqual(result, "new-commit")
        blob_call = request.call_args_list[0]
        self.assertEqual(blob_call.args[0], "POST")
        self.assertEqual(blob_call.args[1], "/repos/owner/repo/git/blobs")
        self.assertEqual(blob_call.args[2], {
            "content": base64.b64encode(payload).decode("ascii"),
            "encoding": "base64",
        })

    @patch.object(GitHubActionsClient, "_request")
    def test_push_files_rejects_git_paths_and_non_text_before_network(self, request):
        for files in ({"../escape.swift": "x"}, {".git/config": "x"}, {"App.swift": 123}):
            with self.subTest(files=files):
                with self.assertRaises(ValueError):
                    self.client.push_files("owner/repo", "main", files, "Commit")
        request.assert_not_called()

    @patch.object(GitHubActionsClient, "_request")
    def test_push_files_rejects_conflicting_paths_before_network(self, request):
        with self.assertRaises(ValueError):
            self.client.push_files("owner/repo", "main", {"Sources": "file", "Sources/App.swift": "code"}, "Commit")
        request.assert_not_called()

    def test_push_files_rejects_traversal(self):
        with self.assertRaises(ValueError):
            self.client.push_files("owner/repo", "main", {"../escape.swift": "bad"}, "Commit")
        with self.assertRaises(ValueError):
            self.client.push_files("owner/repo", "main", {"folder\\\\file.swift": "bad"}, "Commit")

    @patch.object(GitHubActionsClient, "dispatch")
    @patch.object(GitHubActionsClient, "push_files", return_value="commit-abc")
    def test_submit_and_dispatch_orchestrates_source_and_build(self, push_files, dispatch):
        sha = self.client.submit_and_dispatch(
            repository="owner/repo",
            branch="main",
            files={"App.swift": "import SwiftUI"},
            commit_message="SwiftStudio: update project",
            workflow="swiftstudio-cloud-build.yml",
            request_id="build-007",
            project_path=".",
            scheme="App",
        )
        self.assertEqual(sha, "commit-abc")
        push_files.assert_called_once_with(
            "owner/repo", "main", {"App.swift": "import SwiftUI"}, "SwiftStudio: update project"
        )
        dispatch.assert_called_once_with(
            "owner/repo",
            "swiftstudio-cloud-build.yml",
            "main",
            {"request_id": "build-007", "project_path": ".", "scheme": "App"},
        )

    @patch.object(GitHubActionsClient, "push_files")
    def test_submit_and_dispatch_rejects_unsafe_path_before_commit(self, push_files):
        with self.assertRaises(ValueError):
            self.client.submit_and_dispatch(
                "owner/repo", "main", {"App.swift": "x"}, "commit",
                "build.yml", "build-001", project_path="../outside"
            )
        push_files.assert_not_called()

    @patch.object(GitHubActionsClient, "dispatch")
    @patch.object(GitHubActionsClient, "push_files")
    def test_submit_and_dispatch_rejects_invalid_scheme_before_commit(self, push_files, dispatch):
        with self.assertRaises(ValueError):
            self.client.submit_and_dispatch(
                "owner/repo", "main", {"App.swift": "x"}, "commit",
                "build.yml", "build-001", scheme="Bad" + chr(10) + "Scheme"
            )
        push_files.assert_not_called()
        dispatch.assert_not_called()

    def test_submit_and_dispatch_requires_request_id(self):
        with self.assertRaises(ValueError):
            self.client.submit_and_dispatch("owner/repo", "main", {"App.swift": "x"}, "commit", "build.yml", " ")

    def test_request_rejects_absolute_or_unsafe_endpoints_before_network(self):
        with patch("builder.integration.github_actions_client.urllib.request.urlopen") as open_url:
            for endpoint in (
                "https://attacker.example/collect",
                "//attacker.example/collect",
                "/\\\\attacker.example/collect",
                "/repos/owner/repo\\\\actions",
                "/repos/owner/repo\\nactions",
            ):
                with self.subTest(endpoint=endpoint):
                    with self.assertRaises(ValueError):
                        self.client._request("GET", endpoint)
            open_url.assert_not_called()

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
            self.client.dispatch("owner/repo", "bad\\\\workflow.yml", "main", {})
        with self.assertRaises(ValueError):
            self.client.dispatch("owner/repo", "build.yml", " ", {})
        with self.assertRaises(ValueError):
            self.client.dispatch("owner/repo", "build.yml", "main", {"bad": 1})


    @patch("builder.integration.github_actions_client._open_download")
    def test_artifact_download_streams_and_respects_limit(self, opener):
        import tempfile
        from pathlib import Path
        from unittest.mock import MagicMock
        response = MagicMock()
        response.headers = {"Content-Length": "6"}
        response.read.side_effect = [b"abc", b"def", b""]
        response.__enter__.return_value = response
        opener.return_value = response
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "artifact.zip"
            self.client.download_artifact("owner/repo", 12, str(dest), max_bytes=8)
            self.assertEqual(dest.read_bytes(), b"abcdef")
            with self.assertRaises(FileExistsError):
                self.client.download_artifact("owner/repo", 12, str(dest), max_bytes=8)

    @patch("builder.integration.github_actions_client._open_download")
    def test_artifact_download_size_limit_cleans_partial_file(self, opener):
        import tempfile
        from pathlib import Path
        from unittest.mock import MagicMock
        response = MagicMock()
        response.headers = {"Content-Length": "10"}
        response.read.side_effect = [b"123456", b"7890", b""]
        response.__enter__.return_value = response
        opener.return_value = response
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "artifact.zip"
            with self.assertRaises(Exception):
                self.client.download_artifact("owner/repo", 13, str(dest), max_bytes=5)
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(folder).glob(".swiftstudio-artifact-*.tmp")), [])

if __name__ == "__main__":
    unittest.main()
