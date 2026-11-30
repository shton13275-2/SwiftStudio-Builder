"""Windows CI probe for Swift compiler standard-library and SourceKit-LSP completion."""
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
                    raise RuntimeError("LSP response omitted Content-Length")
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


def _run_diagnostic(command, cwd, timeout=30, env=None):
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
        return {"exitCode": result.returncode, "stdout": result.stdout[-6000:], "stderr": result.stderr[-6000:]}
    except Exception as exc:
        return {"error": str(exc)}


def _parse_target_info(stdout):
    try:
        info = json.loads(stdout)
    except (TypeError, json.JSONDecodeError):
        return {}
    paths = info.get("paths", {})
    if not isinstance(paths, dict):
        return {}
    return {
        key: value for key, value in paths.items()
        if key in ("runtimeResourcePath", "runtimeLibraryPaths", "runtimeLibraryImportPaths")
    }


def _inspect_resource_tree(resource_path, import_paths, extra_roots=None):
    candidates = []
    if resource_path:
        candidates.append(Path(resource_path))
    if isinstance(import_paths, list):
        candidates.extend(Path(p) for p in import_paths if isinstance(p, str) and p)
    if isinstance(extra_roots, list):
        candidates.extend(Path(p) for p in extra_roots if isinstance(p, str) and p)
    bases = list(dict.fromkeys(candidates))
    checks = []
    standard_library_candidates = []
    inventory = []
    inventory_limit = 250
    for base in bases:
        checks.append({"path": str(base), "exists": base.exists(), "isDirectory": base.is_dir()})
        for rel in ("windows", "windows/x86_64", "windows/x86_64/Swift.swiftmodule", "windows/Swift.swiftmodule"):
            target = base / rel
            checks.append({"path": str(target), "exists": target.exists(), "isDirectory": target.is_dir()})
        for rel in ("windows/x86_64/Swift.swiftmodule", "windows/Swift.swiftmodule", "Swift.swiftmodule", "x86_64/Swift.swiftmodule"):
            target = base / rel
            standard_library_candidates.append({"path": str(target), "exists": target.exists(), "isDirectory": target.is_dir()})
        if base.is_dir():
            try:
                for item in base.rglob("*"):
                    if item.is_file() and (
                        item.suffix.lower() in (".swiftmodule", ".swiftdoc", ".swiftinterface")
                        or item.name.lower() in ("swift.dll", "swiftcore.dll")
                    ):
                        inventory.append(str(item))
                        if len(inventory) >= inventory_limit:
                            break
            except OSError as exc:
                inventory.append("inventory error: " + str(exc))
    return {
        "checkedPaths": checks,
        "standardLibraryCandidates": standard_library_candidates,
        "moduleFileInventory": inventory,
        "inventoryTruncated": len(inventory) >= inventory_limit,
        "inventoryLimit": inventory_limit,
    }


def _discover_windows_sdk_roots(platform_roots):
    """Find installed Windows Swift SDK roots without assuming a version folder."""
    sdk_roots = []
    for platform_root in platform_roots:
        if not platform_root.is_dir():
            continue
        try:
            for entry in platform_root.iterdir():
                windows_platform = entry if entry.name.lower() == "windows.platform" else entry / "Windows.platform"
                if not windows_platform.is_dir():
                    continue
                sdk_root = windows_platform / "Developer" / "SDKs" / "Windows.sdk"
                if sdk_root.is_dir() and sdk_root not in sdk_roots:
                    sdk_roots.append(sdk_root)
        except OSError:
            continue
    return sdk_roots


def _resource_paths(swiftc):
    diagnostics = {
        "targetInfo": _run_diagnostic([str(swiftc), "-print-target-info"], cwd=swiftc.parent),
        "compilerHelp": _run_diagnostic([str(swiftc), "-help"], cwd=swiftc.parent),
    }
    help_output = (diagnostics["compilerHelp"].get("stdout", "") + diagnostics["compilerHelp"].get("stderr", ""))
    diagnostics["resourceDirFlagSupported"] = "-resource-dir" in help_output
    target_info = diagnostics["targetInfo"]
    parsed_paths = _parse_target_info(target_info.get("stdout", "")) if target_info.get("exitCode") == 0 else {}
    diagnostics["parsedTargetInfoPaths"] = parsed_paths
    import_paths = list(parsed_paths.get("runtimeLibraryImportPaths") or [])
    runtime_paths = parsed_paths.get("runtimeLibraryPaths")
    if isinstance(runtime_paths, list):
        import_paths.extend(runtime_paths)

    # Windows toolchains and Windows platform SDKs are packaged separately.
    # The SDK's standard-library modules live under Platforms\\Windows.platform,
    # which may be a sibling of the Swift install directory (per-user installs),
    # not beneath the Swift toolchain itself.
    toolchain_root = swiftc.parent.parent.parent
    swift_vendor_root = toolchain_root.parent.parent
    platform_roots = [swift_vendor_root / "Platforms", swift_vendor_root.parent / "Platforms"]
    extra_roots = [toolchain_root / "usr" / "bin"]
    windows_sdk_roots = _discover_windows_sdk_roots(platform_roots)
    for sdk_root in windows_sdk_roots:
        sdk_swift_root = sdk_root / "usr" / "lib" / "swift"
        extra_roots.append(sdk_swift_root)
    diagnostics["windowsSdkRoots"] = [str(path) for path in windows_sdk_roots]
    diagnostics["platformSearchRoots"] = [str(path) for path in platform_roots]
    diagnostics["additionalInventoryRoots"] = [str(path) for path in extra_roots]
    diagnostics["resourceTreeInspection"] = _inspect_resource_tree(
        parsed_paths.get("runtimeResourcePath"),
        import_paths,
        extra_roots,
    )
    return diagnostics


def run_probe():
    executable = detect_sourcekit_lsp()
    if not executable:
        raise RuntimeError("sourcekit-lsp executable was not detected")
    swiftc = Path(executable).with_name("swiftc.exe")
    if not swiftc.is_file():
        raise RuntimeError("swiftc.exe not found next to SourceKit-LSP: " + str(swiftc))

    with tempfile.TemporaryDirectory(prefix="swiftstudio-lsp-probe-") as workspace:
        source_path = Path(workspace) / "CompletionProbe.swift"
        source_text = "import Foundation\nlet greeting = \"hello\"\npri"
        source_path.write_text(source_text, encoding="utf-8")
        compiler_diagnostics = _resource_paths(swiftc)
        sdk_roots = compiler_diagnostics.get("windowsSdkRoots", [])\n        probe_env = __import__("os").environ.copy()\n        typecheck_command = [str(swiftc)]\n        if sdk_roots:\n            probe_env["SDKROOT"] = sdk_roots[0]\n            typecheck_command.extend(["-sdk", sdk_roots[0]])\n        typecheck_command.extend(["-typecheck", str(source_path)])\n        typecheck = _run_diagnostic(typecheck_command, cwd=workspace, timeout=45, env=probe_env)
        workspace_uri = Path(workspace).as_uri()
        stderr_path = Path(workspace) / "sourcekit-lsp.stderr.log"
        with stderr_path.open("w", encoding="utf-8") as stderr_log:
            proc = subprocess.Popen(
                [executable], cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=stderr_log, env=probe_env,
            )
            completion_status = "not attempted"
            completion_error = None
            completion_items = []
            initialize_capabilities = None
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
                                "dynamicRegistration": False, "completionItem": {"snippetSupport": False},
                            }},
                        },
                        "clientInfo": {"name": "SwiftStudio-Builder-LSP-Probe", "version": "0.1"},
                    },
                })
                response = wait_response(reader, 1, 30)
                if response.get("error"):
                    raise RuntimeError("initialize error: " + str(response["error"]))
                initialize_capabilities = response.get("result", {}).get("capabilities", {})
                send_message(proc.stdin, {"jsonrpc": "2.0", "method": "initialized", "params": {}})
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
                completion_response = wait_response(reader, 3, 30)
                if completion_response.get("error"):
                    completion_status = "failed"
                    completion_error = completion_response["error"]
                else:
                    completion_result = completion_response.get("result")
                    completion_items = completion_result.get("items", []) if isinstance(completion_result, dict) else completion_result
                    completion_status = "success" if isinstance(completion_items, list) and completion_items else "empty"
                send_message(proc.stdin, {"jsonrpc": "2.0", "id": 2, "method": "shutdown", "params": None})
                wait_response(reader, 2, 10)
                send_message(proc.stdin, {"jsonrpc": "2.0", "method": "exit", "params": None})
                proc.stdin.close()
                proc.wait(timeout=10)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)
        stderr_tail = stderr_path.read_text(encoding="utf-8", errors="replace")[-6000:]
        report = {
            "sourcekitLsp": executable,
            "swiftc": str(swiftc),
            "compilerResourceDiagnostics": compiler_diagnostics,
            "standardLibraryTypecheck": typecheck,
            "initialize": "success",
            "completionRequest": completion_status,
            "completionError": completion_error,
            "completionItemCount": len(completion_items) if isinstance(completion_items, list) else None,
            "completionLabelsSample": [x.get("label") for x in completion_items if isinstance(x, dict) and x.get("label")][:10],
            "sourcekitLspStderrTail": stderr_tail,
        }
        report_text = json.dumps(report, indent=2)
        report_path = Path.cwd() / "sourcekit-lsp-diagnostics.json"
        report_path.write_text(report_text, encoding="utf-8")
        summary_path = __import__("os").environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write("\\n## SourceKit-LSP Windows diagnostics\\n\\n")
                summary.write("Report file: `sourcekit-lsp-diagnostics.json`\\n\\n")
                summary.write("```json\\n" + report_text + "\\n```\\n")
        print(report_text)
        if typecheck.get("exitCode") != 0 or completion_status != "success":
            raise RuntimeError("Swift standard library and/or SourceKit-LSP completion diagnostic failed; see report above")
        return report


if __name__ == "__main__":
    try:
        run_probe()
    except Exception as exc:
        print("SourceKit-LSP probe failed: " + str(exc), file=sys.stderr)
        raise
