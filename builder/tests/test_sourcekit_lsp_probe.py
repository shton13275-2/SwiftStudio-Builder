import unittest

from builder.windows_ide.sourcekit_lsp_probe import send_message


class SourceKitLSPProbeTests(unittest.TestCase):
    def test_json_rpc_message_has_content_length_and_body(self):
        class Sink:
            def __init__(self):
                self.data = b""
            def write(self, data):
                self.data += data
            def flush(self):
                pass

        sink = Sink()
        send_message(sink, {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        header, body = sink.data.split(b"\\r\\n\\r\\n", 1)
        self.assertTrue(header.startswith(b"Content-Length: "))
        declared = int(header.split(b":", 1)[1].strip())
        self.assertEqual(declared, len(body))
        self.assertIn(b'"method": "initialize"', body)


if __name__ == "__main__":
    unittest.main()
