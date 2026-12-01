"""Windows CI probe for Swift compiler and SourceKit-LSP completion diagnostics."""
from __future__ import annotations

import json
import queue
import re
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


def wait_response(reader: LSPMessageReader, request_id: int, timeout: float, notifications=None) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        msg = reader.read_message(max(0.1, deadline - time.monotonic()))
        if msg.get("id") == request_id:
            return msg
        if notifications is not None and msg.get("method"):
            notifications.append({"method": msg.get("method"), "params": msg.get("params")})
            if len(notifications) > 200:
                del notifications[:-200]
    raise TimeoutError("No response for JSON-RPC request id " + str(request_id))




def wait_for_notification(reader: LSPMessageReader, method: str, timeout: float, notifications=None, predicate=None):
    """Wait for a matching server notification while preserving unrelated messages."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        msg = reader.read_message(max(0.1, deadline - time.monotonic()))
        if msg.get("method") == method and (predicate is None or predicate(msg.get("params", {}))):
            if notifications is not None:
                notifications.append({"method": msg.get("method"), "params": msg.get("params")})
            return msg
        if notifications is not None and msg.get("method"):
            notifications.append({"method": msg.get("method"), "params": msg.get("params")})
            if len(notifications) > 200:
                del notifications[:-200]
    raise TimeoutError("Timed out waiting for SourceKit-LSP notification: " + method)


def _summarize_indexing_preparation_notifications(notifications):
    """Extract the SwiftPM indexing-preparation command and its terminal result."""
    messages = [
        str(item.get("params", {}).get("message", ""))
        for item in (notifications or [])
        if item.get("method") == "window/logMessage"
    ]
    command = next(
        (message for message in messages if "--experimental-prepare-for-indexing" in message),
        None,
    )
    terminal = next(
        (message for message in reversed(messages) if re.search(r"Finished with exit code \d+", message)),
        None,
    )
    exit_match = re.search(r"Finished with exit code (\d+)", terminal or "")
    exit_code = int(exit_match.group(1)) if exit_match else None
    duration_match = re.search(r"in ([0-9.]+) seconds", terminal or "")
    duration_seconds = float(duration_match.group(1)) if duration_match else None
    return {
        "commandCaptured": bool(command),
        "command": command,
        "exitCode": exit_code,
        "durationSeconds": duration_seconds,
        "status": "success" if command and exit_code == 0 else ("failed" if command and exit_code is not None else "unknown"),
        "terminalMessage": terminal,
    }


def _extract_failure_lines(output):
    """Extract concise compiler/linker failures from noisy subprocess output."""
    patterns = ("error:", "fatal error", "lld-link", "link.exe", "cannot open", "could not open",
                "failed to", "missing or empty json", "invalid manifest", "exit code", "exception")
    selected = [line.strip() for line in str(output or "").splitlines()
                if any(pattern in line.lower() for pattern in patterns)]
    return selected[-40:]


def _run_diagnostic(command, cwd, timeout=30, env=None):
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
        return {"command": [str(part) for part in command], "exitCode": result.returncode,
                "stdout": result.stdout[-24000:], "stderr": result.stderr[-24000:],
                "failureLines": _extract_failure_lines(result.stdout + "\n" + result.stderr)}
    except Exception as exc:
        return {"command": [str(part) for part in command], "error": str(exc)}



def _validate_completion_items(items, expected_prefixes=("print(",)):
    """Ensure completion returns a concrete, expected standard-library symbol."""
    labels = [item.get("label", "") for item in items if isinstance(item, dict) and isinstance(item.get("label"), str)]
    matched = {prefix: any(label.startswith(prefix) for label in labels) for prefix in expected_prefixes}
    return {"labels": labels, "expectedPrefixMatches": matched, "passed": bool(labels) and all(matched.values())}


def _normalize_completion_label(label):
    """Normalize LSP labels for exact identifier matching without substring false positives."""
    value = str(label or "").strip()
    return value.split("(", 1)[0].strip()


def _validate_project_completion(items, expected_identifiers):
    labels = [item.get("label", "") for item in items if isinstance(item, dict) and isinstance(item.get("label"), str)]
    normalized = [_normalize_completion_label(label) for label in labels]
    matches = {identifier: identifier in normalized for identifier in expected_identifiers}
    return {"labels": labels, "normalizedLabels": normalized, "expectedMatches": matches,
            "passed": bool(labels) and all(matches.values())}

def _parse_target_triple(stdout):
    try:
        info = json.loads(stdout)
    except (TypeError, json.JSONDecodeError):
        return None
    target = info.get("target", {})
    return target.get("triple") if isinstance(target, dict) else None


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


def _select_windows_sdk_root(sdk_roots, toolchain_name):
    """Prefer an SDK whose platform version matches the installed toolchain."""
    sdk_roots = sorted(list(sdk_roots or []), key=lambda root: str(root).casefold())
    if not sdk_roots:
        return None
    toolchain_version = str(toolchain_name).split("+", 1)[0]
    for root in sdk_roots:
        try:
            sdk_version = root.parents[3].name
        except IndexError:
            sdk_version = ""
        if sdk_version == toolchain_version:
            return root
    # If no exact version match exists, choose the newest numeric version deterministically.
    def version_key(root):
        try:
            raw = root.parents[3].name
            return tuple(int(part) for part in raw.split("."))
        except (IndexError, ValueError):
            return ()
    return sorted(sdk_roots, key=lambda root: (version_key(root), str(root).casefold()), reverse=True)[0]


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

    # Toolchain and platform SDK may be installed in separate sibling directories.
    toolchain_root = swiftc.parent.parent.parent
    swift_vendor_root = toolchain_root.parent.parent
    platform_roots = [swift_vendor_root / "Platforms", swift_vendor_root.parent / "Platforms"]
    extra_roots = [toolchain_root / "usr" / "bin"]
    sdk_roots = sorted(_discover_windows_sdk_roots(platform_roots), key=lambda path: str(path).casefold())
    selected_sdk = _select_windows_sdk_root(sdk_roots, toolchain_root.name)
    target_triple = _parse_target_triple(target_info.get("stdout", "")) or "x86_64-unknown-windows-msvc"
    diagnostics["targetTriple"] = target_triple
    if selected_sdk:
        extra_roots.append(selected_sdk / "usr" / "lib" / "swift")
    diagnostics["windowsSdkRoots"] = [str(path) for path in sdk_roots]
    diagnostics["selectedWindowsSdkRoot"] = str(selected_sdk) if selected_sdk else None
    diagnostics["platformSearchRoots"] = [str(path) for path in platform_roots]
    diagnostics["additionalInventoryRoots"] = [str(path) for path in extra_roots]
    diagnostics["resourceTreeInspection"] = _inspect_resource_tree(
        parsed_paths.get("runtimeResourcePath"), import_paths, extra_roots,
    )
    return diagnostics


def _write_package_workspace(workspace):
    """Create a small valid Swift package used only as the LSP workspace context."""
    package = workspace / "Package.swift"
    source_dir = workspace / "Sources" / "App"
    source_dir.mkdir(parents=True)
    package.write_text(
        "// swift-tools-version: 6.0\n"
        "import PackageDescription\n"
        "let package = Package(\n"
        "    name: \"SwiftStudioProbe\",\n"
        "    products: [.executable(name: \"App\", targets: [\"App\"])],\n"
        "    targets: [.executableTarget(name: \"App\")]\n"
        ")\n",
        encoding="utf-8",
    )
    project_symbols = source_dir / "ProjectSymbols.swift"
    project_symbols.write_text(
        "struct SwiftStudioProbeWidget: SwiftStudioProbeReadable, Sendable {\n"
        "    var probeValue: Int = 7\n"
        "    func probeMethod() -> String { \"project-method\" }\n"
        "}\n"
        "protocol SwiftStudioProbeReadable: Sendable { var probeValue: Int { get } }\n"
        "struct SwiftStudioProbeBox<Value: Sendable>: Sendable { var value: Value }\n"
        "enum SwiftStudioProbeMode { case ready, paused }\n"
        "final class SwiftStudioProbeController: Sendable { let state = SwiftStudioProbeMode.ready }\n"
        "extension String { func swiftStudioProbeExtension() -> Int { count } }\n"
        "func swiftStudioProbeFunction() -> SwiftStudioProbeWidget { SwiftStudioProbeWidget() }\n"
        "let swiftStudioProbeClosure: @Sendable (Int) -> Int = { $0 + 1 }\n",
        encoding="utf-8",
    )
    build_source = source_dir / "main.swift"
    build_source.write_text(
        'let widget = swiftStudioProbeFunction()\n'
        'print(widget.probeMethod())\n',
        encoding="utf-8",
    )
    return package, build_source


def _write_project_completion_fixture(workspace):
    """Create valid package source with completion cursors inside full identifiers."""
    path = workspace / "Sources" / "App" / "CompletionProbe.swift"
    lines = [
        "import Swift",
        "let probeTypeExpression = SwiftStudioProbeWidget()",
        "let probeTypeAnnotation: SwiftStudioProbeWidget = SwiftStudioProbeWidget()",
        "let probeMetatype = SwiftStudioProbeWidget.self",
        "let probeCast = SwiftStudioProbeWidget() as SwiftStudioProbeWidget",
        "let probeFunction = swiftStudioProbeFunction()",
        "let probeProperty = SwiftStudioProbeWidget().probeValue",
        "let probeMethod = SwiftStudioProbeWidget().probeMethod()",
        'let probeStandard = print("completion probe")',
        "let probeGeneric = SwiftStudioProbeBox<Int>(value: 1)",
        "let probeProtocol: SwiftStudioProbeReadable = SwiftStudioProbeWidget()",
        'let probeExtension = "text".swiftStudioProbeExtension()',
        "let probeClosure = swiftStudioProbeClosure(1)",
        "let probeClass = SwiftStudioProbeController()",
        "let probeEnumType = SwiftStudioProbeMode.ready",
        "let probeEnumCase = SwiftStudioProbeMode.ready",
    ]
    cases = [
        {"name": "type_expression", "line": 1, "prefix": "SwiftStudioProbeW", "expected": "SwiftStudioProbeWidget"},
        {"name": "type_annotation", "line": 2, "prefix": "SwiftStudioProbeW", "expected": "SwiftStudioProbeWidget"},
        {"name": "type_metatype", "line": 3, "prefix": "SwiftStudioProbeW", "expected": "SwiftStudioProbeWidget"},
        {"name": "type_cast", "line": 4, "prefix": "SwiftStudioProbeW", "expected": "SwiftStudioProbeWidget"},
        {"name": "function", "line": 5, "prefix": "swiftStudioProbeF", "expected": "swiftStudioProbeFunction"},
        {"name": "property", "line": 6, "prefix": "SwiftStudioProbeWidget().probeV", "expected": "probeValue"},
        {"name": "method", "line": 7, "prefix": "SwiftStudioProbeWidget().probeM", "expected": "probeMethod"},
        {"name": "standard", "line": 8, "prefix": "pri", "expected": "print("},
        {"name": "generic_type", "line": 9, "prefix": "SwiftStudioProbeB", "expected": "SwiftStudioProbeBox"},
        {"name": "protocol_type", "line": 10, "prefix": "SwiftStudioProbeR", "expected": "SwiftStudioProbeReadable"},
        {"name": "extension_member", "line": 11, "prefix": '"text".swiftStudioProbeE', "expected": "swiftStudioProbeExtension"},
        {"name": "closure_symbol", "line": 12, "prefix": "swiftStudioProbeC", "expected": "swiftStudioProbeClosure"},
        {"name": "class_type", "line": 13, "prefix": "SwiftStudioProbeC", "expected": "SwiftStudioProbeController"},
        {"name": "enum_type", "line": 14, "prefix": "SwiftStudioProbeM", "expected": "SwiftStudioProbeMode"},
        {"name": "enum_case", "line": 15, "prefix": "SwiftStudioProbeMode.r", "expected": "ready"},
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for case in cases:
        line = lines[case["line"]]
        case["character"] = line.index(case["prefix"]) + len(case["prefix"])
    return path, cases


def _write_lsp_workspace_config(workspace, selected_sdk, target_triple="x86_64-unknown-windows-msvc"):
    """Configure SwiftPM workspace SDK/triple without relying on implicit discovery."""
    config_dir = workspace / ".sourcekit-lsp"
    config_dir.mkdir(parents=True, exist_ok=True)
    settings = {"swiftPM": {"triple": target_triple}}
    if selected_sdk:
        settings["swiftPM"]["sdk"] = str(selected_sdk)
    config_path = config_dir / "config.json"
    config_path.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    return config_path


def _write_sourcekit_lsp_user_config(home, log_level="debug"):
    """Write the global SourceKit-LSP logging config in an isolated probe home."""
    config_dir = Path(home) / ".sourcekit-lsp"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_path = config_dir / "config.json"
    config_path.write_text(json.dumps({"logging": {"level": log_level}}, indent=2), encoding="utf-8")
    return config_path



def _diagnose_manifest_variants(swift, workspace, env=None):
    """Compare SwiftPM manifest evaluation for progressively simpler packages."""
    variants = {
        "minimal": '// swift-tools-version: 6.0\nimport PackageDescription\nlet package = Package(name: "Probe")\n',
        "library_target": '// swift-tools-version: 6.0\nimport PackageDescription\nlet package = Package(name: "Probe", targets: [.target(name: "Probe")])\n',
        "executable_product": '// swift-tools-version: 6.0\nimport PackageDescription\nlet package = Package(name: "Probe", products: [.executable(name: "App", targets: ["App"])], targets: [.executableTarget(name: "App")])\n',
    }
    results = {}
    for name, manifest in variants.items():
        variant_dir = Path(workspace) / "manifest-diagnostics" / name
        variant_dir.mkdir(parents=True, exist_ok=True)
        (variant_dir / "Package.swift").write_text(manifest, encoding="utf-8")
        if name == "library_target":
            source_dir = variant_dir / "Sources" / "Probe"
            source_dir.mkdir(parents=True, exist_ok=True)
            (source_dir / "Probe.swift").write_text("public struct Probe {}\n", encoding="utf-8")
        elif name == "executable_product":
            source_dir = variant_dir / "Sources" / "App"
            source_dir.mkdir(parents=True, exist_ok=True)
            (source_dir / "main.swift").write_text('print("probe")\n', encoding="utf-8")
        command = [str(swift), "package", "dump-package", "--package-path", str(variant_dir), "--verbose"]
        results[name] = _run_diagnostic(command, cwd=variant_dir, timeout=90, env=env)
    return results

def run_probe():
    executable = detect_sourcekit_lsp()
    if not executable:
        raise RuntimeError("sourcekit-lsp executable was not detected")
    swiftc = Path(executable).with_name("swiftc.exe")
    swift = Path(executable).with_name("swift.exe")
    if not swiftc.is_file():
        raise RuntimeError("swiftc.exe not found next to SourceKit-LSP: " + str(swiftc))

    with tempfile.TemporaryDirectory(prefix="swiftstudio-lsp-probe-") as workspace_temp:
        workspace = Path(workspace_temp)
        package_path, build_source = _write_package_workspace(workspace)
        completion_path, project_completion_cases = _write_project_completion_fixture(workspace)
        completion_text = completion_path.read_text(encoding="utf-8")
        compiler_diagnostics = _resource_paths(swiftc)
        sdk_roots = compiler_diagnostics.get("windowsSdkRoots", [])
        selected_sdk = compiler_diagnostics.get("selectedWindowsSdkRoot")
        probe_env = __import__("os").environ.copy()
        lsp_home = workspace / "lsp-home"
        lsp_home.mkdir()
        user_config_path = _write_sourcekit_lsp_user_config(lsp_home, "debug")
        probe_env["HOME"] = str(lsp_home)
        probe_env["USERPROFILE"] = str(lsp_home)
        probe_env["HOMEDRIVE"] = str(lsp_home.drive or "C:")
        probe_env["HOMEPATH"] = str(lsp_home.relative_to(lsp_home.anchor)) if lsp_home.anchor else str(lsp_home)
        typecheck_source = workspace / "TypecheckProbe.swift"
        typecheck_source.write_text('print("hi")\n', encoding="utf-8")
        typecheck_command = [str(swiftc)]
        if selected_sdk:
            probe_env["SDKROOT"] = selected_sdk
            typecheck_command.extend(["-sdk", selected_sdk])
        typecheck_command.extend(["-typecheck", str(typecheck_source)])
        typecheck = _run_diagnostic(typecheck_command, cwd=workspace, timeout=45, env=probe_env)

        build_command = [str(swift), "build", "--package-path", str(workspace)] if swift.is_file() else ["swift", "build", "--package-path", str(workspace)]
        package_build = _run_diagnostic(build_command, cwd=workspace, timeout=90, env=probe_env)
        manifest_diagnostic_command = [str(swift), "package", "dump-package", "--package-path", str(workspace), "--verbose"] if swift.is_file() else ["swift", "package", "dump-package", "--package-path", str(workspace), "--verbose"]
        manifest_diagnostic = _run_diagnostic(manifest_diagnostic_command, cwd=workspace, timeout=90, env=probe_env)
        manifest_variant_diagnostics = _diagnose_manifest_variants(swift, workspace, probe_env) if swift.is_file() else {"error": "swift.exe not found"}
        lsp_config_path = _write_lsp_workspace_config(workspace, selected_sdk, compiler_diagnostics.get("targetTriple"))
        workspace_uri = workspace.as_uri()
        stderr_path = workspace / "sourcekit-lsp.stderr.log"
        notifications = []
        completion_status = "not attempted"
        completion_error = None
        completion_items = []
        project_completion_results = {}
        initialize_capabilities = None
        initialize_status = "not attempted"
        with stderr_path.open("w", encoding="utf-8") as stderr_log:
            proc = subprocess.Popen(
                [executable], cwd=workspace, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=stderr_log, env=probe_env,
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
                                "dynamicRegistration": False, "completionItem": {"snippetSupport": False},
                            }},
                        },
                        "clientInfo": {"name": "SwiftStudio-Builder-LSP-Probe", "version": "0.2"},
                    },
                })
                response = wait_response(reader, 1, 30, notifications)
                if response.get("error"):
                    initialize_status = "failed"
                    raise RuntimeError("initialize error: " + str(response["error"]))
                initialize_status = "success"
                initialize_capabilities = response.get("result", {}).get("capabilities", {})
                send_message(proc.stdin, {"jsonrpc": "2.0", "method": "initialized", "params": {}})
                completion_uri = completion_path.as_uri()
                send_message(proc.stdin, {
                    "jsonrpc": "2.0", "method": "textDocument/didOpen",
                    "params": {"textDocument": {
                        "uri": completion_uri, "languageId": "swift", "version": 1, "text": completion_text,
                    }},
                })
                # didOpen is asynchronous: wait for the first document diagnostics notification
                # and a short settling window before querying completions. Without this, the first
                # completion request races SwiftPM/source indexing and can return an empty list while
                # later identical type requests succeed.
                diagnostics_ready = False
                diagnostics_wait_error = None
                try:
                    wait_for_notification(
                        reader, "textDocument/publishDiagnostics", 30, notifications,
                        predicate=lambda params: params.get("uri") == completion_uri,
                    )
                    diagnostics_ready = True
                except Exception as exc:
                    diagnostics_wait_error = str(exc)
                time.sleep(1.25)
                completion_request_id = 3
                for case in project_completion_cases:
                    send_message(proc.stdin, {
                        "jsonrpc": "2.0", "id": completion_request_id, "method": "textDocument/completion",
                        "params": {"textDocument": {"uri": completion_uri},
                                   "position": {"line": case["line"], "character": case["character"]}},
                    })
                    response = wait_response(reader, completion_request_id, 45, notifications)
                    if response.get("error"):
                        items = []
                        error = response["error"]
                    else:
                        result = response.get("result")
                        items = result.get("items", []) if isinstance(result, dict) else result
                        error = None
                    quality = (_validate_completion_items(items, (case["expected"],))
                               if case["name"] == "standard"
                               else _validate_project_completion(items, [case["expected"]]))
                    project_completion_results[case["name"]] = {
                        "prefix": case["prefix"], "expected": case["expected"],
                        "completionError": error, "quality": quality,
                    }
                    completion_request_id += 1
                completion_items = project_completion_results.get("standard", {}).get("quality", {}).get("labels", [])
                completion_status = "success" if all(
                    result["quality"]["passed"] for result in project_completion_results.values()
                ) else "failed"
                send_message(proc.stdin, {"jsonrpc": "2.0", "id": 2, "method": "shutdown", "params": None})
                wait_response(reader, 2, 10, notifications)
                send_message(proc.stdin, {"jsonrpc": "2.0", "method": "exit", "params": None})
                proc.stdin.close()
                proc.wait(timeout=10)
            except Exception as exc:
                if initialize_status == "not attempted":
                    initialize_status = "failed"
                if completion_status == "not attempted":
                    completion_status = "failed"
                completion_error = completion_error or {"message": str(exc)}
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)
        stderr_tail = stderr_path.read_text(encoding="utf-8", errors="replace")[-12000:]
        indexing_preparation = _summarize_indexing_preparation_notifications(notifications)
        report = {
            "completionDocumentReady": diagnostics_ready,
            "completionDocumentReadyWaitError": diagnostics_wait_error,
            "sourcekitLsp": executable,
            "swiftc": str(swiftc),
            "swift": str(swift) if swift.is_file() else None,
            "workspacePackage": str(package_path),
            "sourcekitLspWorkspaceConfig": str(lsp_config_path),
            "sourcekitLspUserConfig": str(user_config_path),
            "compilerResourceDiagnostics": compiler_diagnostics,
            "standardLibraryTypecheck": typecheck,
            "swiftPackageBuild": package_build,
            "swiftPackageDumpPackageVerbose": manifest_diagnostic,
            "swiftPackageManifestVariants": manifest_variant_diagnostics,
            "initialize": initialize_status,
            "initializeCapabilities": initialize_capabilities,
            "completionRequest": completion_status,
            "completionError": completion_error,
            "completionItemCount": len(completion_items) if isinstance(completion_items, list) else None,
            "completionLabelsSample": completion_items[:20] if isinstance(completion_items, list) else [],
            "completionQuality": project_completion_results.get("standard", {}).get("quality", {}),
            "projectCompletionCases": project_completion_cases,
            "projectCompletionResults": project_completion_results,
            "projectCompletionQualityPassed": bool(project_completion_results) and all(
                result["quality"]["passed"] for name, result in project_completion_results.items() if name != "standard"
            ),
            "standardCompletionQualityPassed": project_completion_results.get("standard", {}).get("quality", {}).get("passed", False),
            "indexingPreparation": indexing_preparation,
            "lspNotifications": notifications[-100:],
            "sourcekitLspStderrTail": stderr_tail,
        }
        report_text = json.dumps(report, indent=2)
        report_path = Path.cwd() / "sourcekit-lsp-diagnostics.json"
        report_path.write_text(report_text, encoding="utf-8")
        summary_path = __import__("os").environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write("\n## SourceKit-LSP Windows diagnostics\n\n")
                summary.write("Report file: `sourcekit-lsp-diagnostics.json`\n\n")
                summary.write("```json\n" + report_text + "\n```\n")
        print(report_text)
        checks = (
            typecheck.get("exitCode") == 0
            and package_build.get("exitCode") == 0
            and indexing_preparation.get("status") == "success"
            and completion_status == "success"
            and project_completion_results.get("standard", {}).get("quality", {}).get("passed", False)
            and bool(project_completion_results)
            and all(result["quality"]["passed"] for name, result in project_completion_results.items() if name != "standard")
        )
        if not checks:
            raise RuntimeError("One or more independent Swift/LSP checks failed; see diagnostics report")
        return report


if __name__ == "__main__":
    try:
        run_probe()
    except Exception as exc:
        print("SourceKit-LSP probe failed: " + str(exc), file=sys.stderr)
        raise
