"""Windows CI probe for SourceKit-LSP initialize and completion behavior."""
from __future__ import annotations

import json
import queue
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from builder.windows_ide.swift_completion import detect_sourcekit_lsp


class LSPMessageReader:
    """Read Content-Length framed JSON-RPC messages from a subprocess stream."""

    def __init__(self, stream):
        self._stream = stream
        self._chunks: queue.Queue[bytes | None] = queue.Queue()
        self._buffer = bytearray()
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self):
        try:
            while True:
                chunk = self._stream.read1(4096)
                if not chunk:
                    self._chunks.put(None)
                    return
                self._chunks.put(chunk)
        except OSError:
            self._chunks.put(None)

    def read_message(self, timeout: float) -> dict:
        deadline = time.monotonic() + timeout
        while True:
            header_end = self._buffer.find(b"\r\n\r\n")
            if header_end >= 0:
                header = bytes(self._buffer[:header_end])
                length = None
                for line in header.split(b"\r\n"):
                    if line.lower().startswith(b"content-length:"):
                        length = int(line.split(b":", 1)[1].strip())
                        break
                if length is None:
                    raise RuntimeError("LSP response omitted Content-Length header")
                body_start = header_end + 4
                if len(self._buffer) >= body_start + length:
                    body = bytes(self._buffer[body_start:body_start + length])
                    del self._buffer[:body_start + length]
                    return json.loads(body.decode("utf-8"))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Timed out waiting for SourceKit-LSP response")
            try:
                chunk = self._chunks.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError("Timed out waiting for SourceKit-LSP output") from exc
            if chunk is None:
                raise RuntimeError("SourceKit-LSP exited before responding")
            self._buffer.extend(chunk)


def send_message(stream, message: dict):
    body = json.dumps(message, ensure_ascii=False).encode("utf-8")
    stream.write(b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n\r\n" + body)
    stream.flush()


def wait_response(reader: LSPMessageReader, request_id: int, timeout: float) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        msg = reader.read_message(max(0.1, deadline - time.monotonic()))
        if msg.get("id") == request_id:
            return msg
    raise TimeoutError("No response for JSON-RPC request id " + str(request_id))


def run_probe():
    executable = detect_sourcekit_lsp()
    if not executable:
        raise RuntimeError("sourcekit-lsp executable was not detected after toolchain installation")
    swiftc = Path(executable).with_name("swiftc.exe")
    if not swiftc.is_file():
        raise RuntimeError("swiftc.exe was not found alongside SourceKit-LSP: " + str(swiftc))

    with tempfile.TemporaryDirectory(prefix="swiftstudio-lsp-probe-") as workspace:
        source_path = Path(workspace) / "CompletionProbe.swift"
        source_text = "import Foundation\nlet greeting = \"hello\"\npri"
        source_path.write_text(source_text, encoding="utf-8")
        typecheck = subprocess.run(
            [str(swiftc), "-typecheck", str(source_path)],
            cwd=workspace, capture_output=True, text=True, timeout=45,
        )
        typecheck_output = (typecheck.stdout + typecheck.stderr).strip()
        if typecheck.returncode:
            raise RuntimeError("Swift standard-library typecheck failed: " + typecheck_output[-3000:])

        workspace_uri = Path(workspace).as_uri()
        stderr_path = Path(workspace) / "sourcekit-lsp.stderr.log"
        with stderr_path.open("w", encoding="utf-8") as stderr_log:
            proc = subprocess.Popen(
                [executable], cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=stderr_log,
            )
            try:
                assert proc.stdin and proc.stdout
                reader = LSPMessageReader(proc.stdout)
                send_message(proc.stdin, {
                    "jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {
                        "processId": None, "rootUri": workspace_uri,
                        "workspaceFolders": [{"uri": workspace_uri, "name": "SwiftStudio-LSP-Probe"}],
                        "capabilities": {
                            "general": {"positionEncodings": ["utf-16"]},
                            "textDocument": {"completion": {
                                "dynamicRegistration": False,
                                "completionItem": {"snippetSupport": False},
                            }},
                        },
                        "clientInfo": {"name": "SwiftStudio-Builder-LSP-Probe", "version": "0.1"},
                    },
                })
                response = wait_response(reader, 1, timeout=30)
                if response.get("error"):
                    raise RuntimeError("initialize returned error: " + str(response["error"]))
                capabilities = response.get("result", {}).get("capabilities", {})
                completion_capability = capabilities.get("completionProvider")
                send_message(proc.stdin, {"jsonrpc": "2.0", "method": "initialized", "params": {}})
                if not completion_capability:
                    raise RuntimeError("Server did not advertise completionProvider")

                source_uri = source_path.as_uri()
                send_message(proc.stdin, {
                    "jsonrpc": "2.0", "method": "textDocument/didOpen",
                    "params": {"textDocument": {
                        "uri": source_uri, "languageId": "swift", "version": 1, "text": source_text,
                    }},
                })
                send_message(proc.stdin, {
                    "jsonrpc": "2.0", "id": 3, "method": "textDocument/completion",
                    "params": {"textDocument": {"uri": source_uri}, "position": {"line": 2, "character": 3}},
                })
                completion_response = wait_response(reader, 3, timeout=30)
                if completion_response.get("error"):
                    stderr_log.flush()
                    diagnostic = stderr_path.read_text(encoding="utf-8", errors="replace")[-3000:]
                    raise RuntimeError(
                        "completion request returned error: " + str(completion_response["error"])
                        + "\nSourceKit-LSP stderr tail:\n" + diagnostic
                    )
                completion_result = completion_response.get("result")
                items = completion_result.get("items", []) if isinstance(completion_result, dict) else completion_result
                if not isinstance(items, list) or not items:
                    raise RuntimeError("SourceKit-LSP returned an empty completion list")
                labels = [item.get("label") for item in items if isinstance(item, dict) and item.get("label")]
                send_message(proc.stdin, {"jsonrpc": "2.0", "id": 2, "method": "shutdown", "params": None})
                wait_response(reader, 2, timeout=10)
                send_message(proc.stdin, {"jsonrpc": "2.0", "method": "exit", "params": None})
                proc.stdin.close()
                proc.wait(timeout=10)
                return {
                    "executable": executable, "swiftc": str(swiftc),
                    "swiftStandardLibraryTypecheck": "success",
                    "initialize": "success", "completionProvider": completion_capability,
                    "completionRequest": "success", "completionItemCount": len(items),
                    "completionLabelsSample": labels[:10], "shutdown": "success",
                }
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)


if __name__ == "__main__":
    try:
        print(json.dumps(run_probe(), indent=2))
    except Exception as exc:
        print("SourceKit-LSP probe failed: " + str(exc), file=sys.stderr)
        raise
