"""Thread-safe JSON-RPC client for SourceKit-LSP subprocesses.

The client uses blocking requests at this layer. GUI callers should use a worker
thread and marshal results back onto the Tk event loop. Server stderr and LSP
log notifications are retained for diagnostics rather than discarded.
"""
from __future__ import annotations

import json
import os
import queue
import subprocess
import tempfile
import threading
import time
from pathlib import Path


class SourceKitLSPError(RuntimeError):
    pass


class SourceKitLSPClient:
    def __init__(self, executable: str, request_timeout: float = 10.0):
        self.executable = executable
        self.request_timeout = float(request_timeout)
        self._process = None
        self._reader_thread = None
        self._pending = {}
        self._pending_lock = threading.Lock()
        self._id_lock = threading.Lock()
        self._send_lock = threading.Lock()
        self._next_id = 1
        self._opened_documents = {}
        self.server_messages = []
        self.stderr_log_path = None
        self._stderr_handle = None

    @staticmethod
    def path_to_uri(path):
        return Path(path).resolve().as_uri()

    @staticmethod
    def _encode(message):
        body = json.dumps(message, ensure_ascii=False).encode("utf-8")
        return b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n\r\n" + body

    @staticmethod
    def _read_message(stream):
        headers = {}
        while True:
            line = stream.readline()
            if not line:
                return None
            if line in (b"\r\n", b"\n"):
                break
            try:
                key, value = line.decode("ascii").split(":", 1)
            except ValueError as exc:
                raise SourceKitLSPError("Malformed JSON-RPC header") from exc
            headers[key.strip().lower()] = value.strip()
        if "content-length" not in headers:
            raise SourceKitLSPError("JSON-RPC message missing Content-Length")
        length = int(headers["content-length"])
        if length < 0 or length > 16 * 1024 * 1024:
            raise SourceKitLSPError("Invalid JSON-RPC message length")
        body = stream.read(length)
        if len(body) != length:
            raise SourceKitLSPError("Unexpected EOF while reading JSON-RPC body")
        return json.loads(body.decode("utf-8"))

    def _record_server_message(self, message):
        entry = {"method": message.get("method"), "params": message.get("params")}
        self.server_messages.append(entry)
        if len(self.server_messages) > 200:
            del self.server_messages[:-200]

    def _reader(self):
        try:
            while self._process and self._process.stdout:
                message = self._read_message(self._process.stdout)
                if message is None:
                    break
                request_id = message.get("id")
                if request_id is not None:
                    with self._pending_lock:
                        waiter = self._pending.get(request_id)
                    if waiter:
                        waiter.put(message)
                elif message.get("method"):
                    self._record_server_message(message)
        except Exception as exc:
            with self._pending_lock:
                waiters = list(self._pending.values())
            for waiter in waiters:
                try:
                    waiter.put_nowait({"error": {"message": str(exc)}})
                except queue.Full:
                    pass
        finally:
            with self._pending_lock:
                waiters = list(self._pending.values())
            for waiter in waiters:
                try:
                    waiter.put_nowait({"error": {"message": "SourceKit-LSP output closed"}})
                except queue.Full:
                    pass

    def _send(self, message):
        if not self._process or not self._process.stdin or self._process.poll() is not None:
            raise SourceKitLSPError("SourceKit-LSP process is not running")
        try:
            with self._send_lock:
                self._process.stdin.write(self._encode(message))
                self._process.stdin.flush()
        except OSError as exc:
            raise SourceKitLSPError("Failed to write to SourceKit-LSP") from exc

    def _request(self, method, params, timeout=None, cancel_event=None):
        with self._id_lock:
            request_id = self._next_id
            self._next_id += 1
        waiter = queue.Queue(maxsize=1)
        with self._pending_lock:
            self._pending[request_id] = waiter
        try:
            self._send({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
            deadline = time.monotonic() + (self.request_timeout if timeout is None else float(timeout))
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    try: self._notify("$/cancelRequest", {"id": request_id})
                    except Exception: pass
                    raise InterruptedError("SourceKit-LSP request cancelled")
                remaining = deadline - time.monotonic()
                if remaining <= 0: raise TimeoutError("SourceKit-LSP request timed out: " + method)
                try:
                    response = waiter.get(timeout=min(.1, remaining))
                    break
                except queue.Empty: continue
        finally:
            with self._pending_lock:
                self._pending.pop(request_id, None)
        if response.get("error"):
            raise SourceKitLSPError(method + ": " + str(response["error"]))
        return response.get("result")

    def _notify(self, method, params):
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    def start(self, workspace, env=None, log_level="debug", stderr_log_path=None):
        if self._process:
            return
        root = Path(workspace).resolve()
        root_uri = root.as_uri()
        if stderr_log_path:
            self.stderr_log_path = str(Path(stderr_log_path).expanduser().resolve())
        else:
            descriptor, generated_path = tempfile.mkstemp(prefix="swiftstudio-sourcekit-lsp-", suffix=".stderr.log")
            os.close(descriptor)
            self.stderr_log_path = generated_path
        self._stderr_handle = open(self.stderr_log_path, "w", encoding="utf-8")
        try:
            self._process = subprocess.Popen(
                [self.executable], cwd=str(root), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=self._stderr_handle, bufsize=0, env=env,
            )
        except Exception:
            self._stderr_handle.close()
            self._stderr_handle = None
            raise
        self._reader_thread = threading.Thread(target=self._reader, daemon=True)
        self._reader_thread.start()
        try:
            result = self._request("initialize", {
                "processId": None,
                "rootUri": root_uri,
                "workspaceFolders": [{"uri": root_uri, "name": root.name or "SwiftStudio"}],
                "capabilities": {
                    "general": {"positionEncodings": ["utf-16"]},
                    "textDocument": {"completion": {
                        "dynamicRegistration": False,
                        "completionItem": {"snippetSupport": False},
                    }},
                },
                "clientInfo": {"name": "SwiftStudio-Builder", "version": "0.2"},
            }, timeout=max(20.0, self.request_timeout))
            if not result or not result.get("capabilities", {}).get("completionProvider"):
                raise SourceKitLSPError("Server did not advertise completion support")
            self._notify("initialized", {})
        except Exception:
            self.stop()
            raise

    def open_document(self, path, text, version=1):
        uri = self.path_to_uri(path)
        self._notify("textDocument/didOpen", {"textDocument": {
            "uri": uri, "languageId": "swift", "version": int(version), "text": text,
        }})
        self._opened_documents[uri] = int(version)
        return uri

    def change_document(self, uri, text, version):
        version = int(version)
        if uri not in self._opened_documents:
            raise SourceKitLSPError("Document must be opened before it can be changed")
        if version <= self._opened_documents[uri]:
            raise ValueError("Document version must increase monotonically")
        self._notify("textDocument/didChange", {
            "textDocument": {"uri": uri, "version": version},
            "contentChanges": [{"text": text}],
        })
        self._opened_documents[uri] = version

    def completion(self, uri, line, character, timeout=None, cancel_event=None):
        result = self._request("textDocument/completion", {
            "textDocument": {"uri": uri},
            "position": {"line": int(line), "character": int(character)},
        }, timeout=timeout, cancel_event=cancel_event)
        if result is None:
            return []
        if isinstance(result, list):
            items = result
        elif isinstance(result, dict):
            items = result.get("items", [])
        else:
            raise SourceKitLSPError("Unexpected completion response shape")
        return [item for item in items if isinstance(item, dict) and item.get("label")]

    def stop(self):
        process = self._process
        if not process:
            return
        try:
            if process.poll() is None and process.stdin:
                try:
                    self._request("shutdown", None, timeout=min(5.0, self.request_timeout))
                except Exception:
                    pass
                try:
                    self._notify("exit", None)
                except Exception:
                    pass
                try:
                    process.stdin.close()
                except OSError:
                    pass
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=2)
        finally:
            self._process = None
            self._opened_documents.clear()
            if self._stderr_handle:
                try:
                    self._stderr_handle.close()
                except OSError:
                    pass
                self._stderr_handle = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.stop()
