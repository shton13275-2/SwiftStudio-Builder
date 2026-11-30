import io
import json
import unittest
import threading
from unittest.mock import patch

from builder.windows_ide.sourcekit_lsp_client import SourceKitLSPClient, SourceKitLSPError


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

    def test_request_ids_are_unique_under_concurrency(self):
        client = SourceKitLSPClient("fake")
        seen = []
        seen_lock = threading.Lock()

        def fake_send(message):
            request_id = message["id"]
            with client._pending_lock:
                waiter = client._pending[request_id]
            with seen_lock:
                seen.append(request_id)
            waiter.put({"jsonrpc": "2.0", "id": request_id, "result": request_id})

        with patch.object(client, "_send", side_effect=fake_send):
            threads = [threading.Thread(target=lambda: client._request("test", {})) for _ in range(40)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=2)
                self.assertFalse(thread.is_alive(), "Concurrent request did not finish")

        self.assertEqual(len(seen), 40)
        self.assertEqual(len(set(seen)), 40)
        self.assertEqual(sorted(seen), list(range(1, 41)))
        self.assertEqual(client._pending, {})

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

    def test_server_log_notifications_are_retained_and_bounded(self):
        client = SourceKitLSPClient("fake")
        client._record_server_message({
            "method": "window/logMessage",
            "params": {"type": 3, "message": "Swift server ready"},
        })
        self.assertEqual(client.server_messages[0]["method"], "window/logMessage")
        self.assertEqual(client.server_messages[0]["params"]["message"], "Swift server ready")
        for i in range(205):
            client._record_server_message({"method": "$/logTrace", "params": {"message": str(i)}})
        self.assertEqual(len(client.server_messages), 200)
        self.assertEqual(client.server_messages[-1]["params"]["message"], "204")

    def test_request_cancel_sends_notification(self):
        client = SourceKitLSPClient("fake")
        event = threading.Event(); event.set(); sent = []
        with patch.object(client, "_send", side_effect=sent.append):
            with self.assertRaises(InterruptedError):
                client._request("completion", {}, cancel_event=event)
        self.assertEqual(sent[0]["method"], "completion")
        self.assertEqual(sent[1]["method"], "$/cancelRequest")
        self.assertEqual(sent[1]["params"]["id"], sent[0]["id"])
        self.assertEqual(client._pending, {})

    def test_client_diagnostic_log_path_is_exposed(self):
        client = SourceKitLSPClient("fake")
        self.assertIsNone(client.stderr_log_path)
        self.assertTrue(hasattr(client, "server_messages"))


if __name__ == "__main__":
    unittest.main()
