import unittest

from builder.windows_ide.sourcekit_lsp_probe import send_message, _discover_windows_sdk_roots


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
        header, body = sink.data.split(b"\r\n\r\n", 1)
        self.assertTrue(header.startswith(b"Content-Length: "))
        declared = int(header.split(b":", 1)[1].strip())
        self.assertEqual(declared, len(body))
        self.assertIn(b'"method": "initialize"', body)

    def test_target_info_paths_are_parsed_from_json(self):
        from builder.windows_ide.sourcekit_lsp_probe import _parse_target_info

        data = {
            "paths": {
                "runtimeResourcePath": "C:/Swift/usr/lib/swift",
                "runtimeLibraryImportPaths": ["C:/Swift/usr/lib/swift/windows"],
                "runtimeLibraryPaths": ["C:/Swift/usr/bin"],
                "unrelated": "ignored",
            }
        }
        result = _parse_target_info(__import__("json").dumps(data))
        self.assertEqual(result["runtimeResourcePath"], data["paths"]["runtimeResourcePath"])
        self.assertEqual(result["runtimeLibraryImportPaths"], data["paths"]["runtimeLibraryImportPaths"])
        self.assertEqual(result["runtimeLibraryPaths"], data["paths"]["runtimeLibraryPaths"])
        self.assertNotIn("unrelated", result)

    def test_resource_tree_inventory_checks_actual_paths(self):
        import tempfile
        from pathlib import Path
        from builder.windows_ide.sourcekit_lsp_probe import _inspect_resource_tree

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "swift"
            module_dir = base / "windows" / "x86_64"
            module_dir.mkdir(parents=True)
            (module_dir / "Swift.swiftmodule").mkdir()
            (module_dir / "Swift.swiftmodule" / "x86_64.swiftmodule").write_text("module", encoding="utf-8")
            sdk_root = Path(tmp) / "Platforms" / "6.4.3" / "Windows.platform" / "Developer" / "SDKs" / "Windows.sdk" / "usr" / "lib" / "swift"
            sdk_module_dir = sdk_root / "windows" / "x86_64" / "Swift.swiftmodule"
            sdk_module_dir.mkdir(parents=True)
            (sdk_module_dir / "x86_64.swiftinterface").write_text("module interface", encoding="utf-8")
            report = _inspect_resource_tree(str(base), [str(module_dir)], [str(sdk_root)])
            self.assertTrue(any(item["exists"] for item in report["checkedPaths"]))
            self.assertTrue(any("x86_64.swiftmodule" in item for item in report["moduleFileInventory"]))
            self.assertTrue(any("x86_64.swiftinterface" in item for item in report["moduleFileInventory"]))
            candidates = report["standardLibraryCandidates"]
            self.assertTrue(any(item["path"].replace("\\", "/").endswith("windows/x86_64/Swift.swiftmodule") and item["exists"] for item in candidates))

    def test_windows_sdk_discovery_checks_sibling_platforms_directory(self):\n        import tempfile\n        from pathlib import Path\n\n        with tempfile.TemporaryDirectory() as tmp:\n            install_root = Path(tmp) / "Programs" / "Swift"\n            toolchain = install_root / "Toolchains" / "6.4.3+Asserts"\n            toolchain.mkdir(parents=True)\n            platform_root = install_root.parent / "Platforms" / "6.4.3" / "Windows.platform"\n            sdk = platform_root / "Developer" / "SDKs" / "Windows.sdk"\n            swift_modules = sdk / "usr" / "lib" / "swift" / "windows" / "Swift.swiftmodule"\n            swift_modules.mkdir(parents=True)\n            roots = _discover_windows_sdk_roots([install_root / "Platforms", install_root.parent / "Platforms"])\n            self.assertEqual(roots, [sdk])\n\n    def test_resource_diagnostics_use_supported_swiftc_commands(self):
        from pathlib import Path
        from unittest.mock import patch
        from builder.windows_ide.sourcekit_lsp_probe import _resource_paths

        seen = []
        def fake_run(command, cwd, timeout=30):
            seen.append(command)
            if "-print-target-info" in command:
                return {"exitCode": 0, "stdout": '{"paths": {}}', "stderr": ""}
            return {"exitCode": 0, "stdout": "-resource-dir <path>", "stderr": ""}

        with patch("builder.windows_ide.sourcekit_lsp_probe._run_diagnostic", side_effect=fake_run):
            result = _resource_paths(Path("swiftc.exe"))
        self.assertEqual(len(seen), 2)
        self.assertNotIn("-print-resource-dir", [arg for command in seen for arg in command])
        self.assertTrue(result["resourceDirFlagSupported"])
        self.assertEqual(result["windowsSdkRoots"], [])        self.assertEqual(result["windowsSdkRoots"], [])


if __name__ == "__main__":
    unittest.main()
