import io
import json
import threading
import unittest
from unittest.mock import patch

from builder.windows_ide.sourcekit_lsp_client import (
    SourceKitLSPCancelled, SourceKitLSPClient, SourceKitLSPError,
)


class SourceKitLSPClientTests(unittest.TestCase):
    def test_encode_uses_utf8_content_length(self):
        message = {"jsonrpc": "2.0", "method": "initialized", "params": {"label": "日本語"}}
        encoded = SourceKitLSPClient._encode(message)
        header, body = encoded.split(b"\r\n\r\n", 1)
        self.assertIn(b"Content-Length: " + str(len(body)).encode("ascii"), header)
        self.assertEqual(json.loads(body.decode("utf-8")), message)

    def test_reader_decodes_framed_response(self):
        payload = {"jsonrpc": "2.0", "id": 2, "result": [{"label": "print"}]}
        body = json.dumps(payload).encode("utf-8")
        stream = io.BytesIO(b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body)
        self.assertEqual(SourceKitLSPClient._read_message(stream), payload)

    def test_reader_rejects_missing_length_header(self):
        with self.assertRaises(SourceKitLSPError):
            SourceKitLSPClient._read_message(io.BytesIO(b"Content-Type: application/json\r\n\r\n{}"))

    def test_completion_normalizes_list_and_completion_list_shapes(self):
        client = SourceKitLSPClient("fake")
        with patch.object(client, "_request", return_value=[{"label": "print"}, {"label": ""}, None]):
            self.assertEqual(client.completion("file:///sample.swift", 0, 3), [{"label": "print"}])
        with patch.object(client, "_request", return_value={"items": [{"label": "private"}]}):
            self.assertEqual(client.completion("file:///sample.swift", 0, 3), [{"label": "private"}])

    def test_cancelled_request_sends_lsp_cancel_and_cleans_pending_state(self):
        client = SourceKitLSPClient("fake")
        cancelled = threading.Event()
        cancelled.set()
        sent = []
        with patch.object(client, "_send", side_effect=lambda message: sent.append(message)):
            with self.assertRaises(SourceKitLSPCancelled):
                client._request("textDocument/completion", {}, cancel_event=cancelled)
        self.assertEqual(sent[1]["method"], "$/cancelRequest")
        self.assertEqual(client._pending, {})
        self.assertEqual(client.metrics.snapshot()["stages"]["lsp_completion_request"]["count"], 1)

    def test_timed_out_request_is_removed_from_pending_map(self):
        client = SourceKitLSPClient("fake", request_timeout=0.001)
        with patch.object(client, "_send"):
            with self.assertRaises(TimeoutError):
                client._request("textDocument/completion", {})
        self.assertEqual(client._pending, {})

    def test_request_ids_remain_unique_across_threads(self):
        client = SourceKitLSPClient("fake", request_timeout=0.001)
        sent = []
        errors = []
        def run_request():
            try:
                client._request("test", {}, timeout=0.001)
            except TimeoutError:
                pass
            except Exception as exc:
                errors.append(exc)
        with patch.object(client, "_send", side_effect=lambda message: sent.append(message)):
            threads = [threading.Thread(target=run_request) for _ in range(12)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
        ids = [message["id"] for message in sent]
        self.assertEqual(len(ids), 12)
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(errors, [])

    def test_empty_completion_result_returns_no_candidates(self):
        client = SourceKitLSPClient("fake")
        with patch.object(client, "_request", side_effect=[None, {"items": []}]):
            self.assertEqual(client.completion("file:///sample.swift", 0, 3), [])
            self.assertEqual(client.completion("file:///sample.swift", 0, 3), [])
        self.assertEqual(client.metrics.snapshot()["stages"]["completion_normalize"]["count"], 2)

    def test_invalid_completion_response_shape_is_rejected(self):
        client = SourceKitLSPClient("fake")
        with patch.object(client, "_request", return_value="not-a-completion-list"):
            with self.assertRaises(SourceKitLSPError):
                client.completion("file:///sample.swift", 0, 3)

    def test_request_can_recover_after_timeout(self):
        client = SourceKitLSPClient("fake", request_timeout=0.001)
        calls = {"count": 0}
        def respond(message):
            calls["count"] += 1
            if calls["count"] == 1:
                return
            waiter = client._pending[message["id"]]
            waiter.put({"jsonrpc": "2.0", "id": message["id"], "result": {"ok": True}})
        with patch.object(client, "_send", side_effect=respond):
            with self.assertRaises(TimeoutError):
                client._request("test", {})
            self.assertEqual(client._request("test", {}, timeout=1), {"ok": True})
        self.assertEqual(client._pending, {})

    def test_server_error_response_is_reported(self):
        client = SourceKitLSPClient("fake")
        def fail(message):
            waiter = client._pending[message["id"]]
            waiter.put({"jsonrpc": "2.0", "id": message["id"], "error": {"message": "server failure"}})
        with patch.object(client, "_send", side_effect=fail):
            with self.assertRaisesRegex(SourceKitLSPError, "server failure"):
                client._request("textDocument/completion", {})

    def test_open_then_change_requires_monotonic_versions(self):
        client = SourceKitLSPClient("fake")
        with patch.object(client, "_notify"):
            uri = client.open_document("/tmp/example.swift", "let a = 1")
            client.change_document(uri, "let a = 2", 2)
            self.assertEqual(client._opened_documents[uri], 2)
            with self.assertRaises(ValueError):
                client.change_document(uri, "let a = 3", 2)
            with self.assertRaises(SourceKitLSPError):
                client.change_document("file:///not-open.swift", "", 1)


if __name__ == "__main__":
    unittest.main()
