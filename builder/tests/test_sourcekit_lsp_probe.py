import unittest

from builder.windows_ide.sourcekit_lsp_probe import (
    send_message, _discover_windows_sdk_roots, _select_windows_sdk_root, _write_package_workspace,
    _summarize_indexing_preparation_notifications,
    _write_project_completion_fixture, _extract_failure_lines,
    _write_lsp_workspace_config, _write_sourcekit_lsp_user_config, _parse_target_triple,
    _validate_completion_items, _validate_project_completion,
)


class SourceKitLSPProbeTests(unittest.TestCase):
    def test_indexing_preparation_diagnostic_requires_command_and_zero_exit(self):
        notifications = [
            {"method": "window/logMessage", "params": {"message": "Preparing App\\nSwift build --experimental-prepare-for-indexing"}},
            {"method": "window/logMessage", "params": {"message": "Finished with exit code 0 in 2.50 seconds"}},
        ]
        result = _summarize_indexing_preparation_notifications(notifications)
        self.assertTrue(result["commandCaptured"])
        self.assertEqual(result["exitCode"], 0)
        self.assertEqual(result["durationSeconds"], 2.5)
        self.assertEqual(result["status"], "success")

        failed = _summarize_indexing_preparation_notifications([
            {"method": "window/logMessage", "params": {"message": "Preparing App\\nSwift build --experimental-prepare-for-indexing"}},
            {"method": "window/logMessage", "params": {"message": "Finished with exit code 2 in 2.50 seconds"}},
        ])
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(failed["exitCode"], 2)

        missing = _summarize_indexing_preparation_notifications([])
        self.assertEqual(missing["status"], "unknown")
        self.assertFalse(missing["commandCaptured"])

    def test_completion_quality_requires_expected_standard_library_label(self):
        good = [{"label": "print(items: Any...)"} , {"label": "private"}]
        bad = [{"label": "private"}, {"label": "fileprivate"}]
        self.assertTrue(_validate_completion_items(good)["passed"])
        self.assertFalse(_validate_completion_items(bad)["passed"])
        self.assertFalse(_validate_completion_items([])["passed"])

    def test_project_completion_quality_requires_exact_normalized_labels(self):
        good = [
            {"label": "SwiftStudioProbeWidget"},
            {"label": "swiftStudioProbeFunction()"},
            {"label": "probeValue"},
            {"label": "probeMethod()"},
        ]
        result = _validate_project_completion(
            good, ["SwiftStudioProbeWidget", "swiftStudioProbeFunction", "probeValue", "probeMethod"]
        )
        self.assertTrue(result["passed"])
        self.assertFalse(_validate_project_completion([], ["probeValue"])["passed"])
        self.assertFalse(_validate_project_completion([{"label": "probeValue"}], ["missingSymbol"])["passed"])
        # Substring-only matching is intentionally rejected.
        self.assertFalse(_validate_project_completion([{"label": "probeValueExtra"}], ["probeValue"])["passed"])

    def test_project_completion_fixture_is_deterministic_and_separate_from_build_sources(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            package, main_source = _write_package_workspace(workspace)
            fixture, cases = _write_project_completion_fixture(workspace)
            symbols = workspace / "Sources" / "App" / "ProjectSymbols.swift"
            self.assertEqual(package.name, "Package.swift")
            self.assertEqual(main_source.read_text(encoding="utf-8"),
                           'let widget = swiftStudioProbeFunction()\nprint(widget.probeMethod())\n')
            self.assertEqual(symbols.read_text(encoding="utf-8"),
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
                           "let swiftStudioProbeClosure: @Sendable (Int) -> Int = { $0 + 1 }\n")
            self.assertEqual(fixture.name, "CompletionProbe.swift")
            self.assertEqual(fixture.parent.name, "App")
            self.assertEqual(fixture.read_text(encoding="utf-8"),
                             "import Swift\n"
                             "let probeTypeExpression = SwiftStudioProbeWidget()\n"
                             "let probeTypeAnnotation: SwiftStudioProbeWidget = SwiftStudioProbeWidget()\n"
                             "let probeMetatype = SwiftStudioProbeWidget.self\n"
                             "let probeCast = SwiftStudioProbeWidget() as SwiftStudioProbeWidget\n"
                             "let probeFunction = swiftStudioProbeFunction()\n"
                             "let probeProperty = SwiftStudioProbeWidget().probeValue\n"
                             "let probeMethod = SwiftStudioProbeWidget().probeMethod()\n"
                             'let probeStandard = print("completion probe")\n'
                             "let probeGeneric = SwiftStudioProbeBox<Int>(value: 1)\n"
                             "let probeProtocol: SwiftStudioProbeReadable = SwiftStudioProbeWidget()\n"
                             'let probeExtension = "text".swiftStudioProbeExtension()\n'
                             "let probeClosure = swiftStudioProbeClosure(1)\n"
                             "let probeClass = SwiftStudioProbeController()\n"
                             "let probeEnumType = SwiftStudioProbeMode.ready\n"
                             "let probeEnumCase = SwiftStudioProbeMode.ready\n")
            self.assertEqual([case["name"] for case in cases], ["type_expression", "type_annotation", "type_metatype", "type_cast", "function", "property", "method", "standard", "generic_type", "protocol_type", "extension_member", "closure_symbol", "class_type", "enum_type", "enum_case"])
            self.assertEqual([case["line"] for case in cases], list(range(1, 16)))
            self.assertEqual([case["character"] for case in cases], [
                len("let probeTypeExpression = SwiftStudioProbeW"),
                len("let probeTypeAnnotation: SwiftStudioProbeW"),
                len("let probeMetatype = SwiftStudioProbeW"),
                len("let probeCast = SwiftStudioProbeW"),
                len("let probeFunction = swiftStudioProbeF"),
                len("let probeProperty = SwiftStudioProbeWidget().probeV"),
                len("let probeMethod = SwiftStudioProbeWidget().probeM"),
                len("let probeStandard = pri"),
                len("let probeGeneric = SwiftStudioProbeB"),
                len("let probeProtocol: SwiftStudioProbeR"),
                len('let probeExtension = "text".swiftStudioProbeE'),
                len("let probeClosure = swiftStudioProbeC"),
                len("let probeClass = SwiftStudioProbeC"),
                len("let probeEnumType = SwiftStudioProbeM"),
                len("let probeEnumCase = SwiftStudioProbeMode.r"),
            ])

    def test_failure_line_extractor_captures_linker_errors_and_bounds_output(self):
        lines = _extract_failure_lines("normal output\nlld-link: error: missing library\nerror: invalid manifest\n" + "\n".join(f"error line {i}" for i in range(60)))
        self.assertLessEqual(len(lines), 40)
        self.assertTrue(any("lld-link: error" in line for line in lines))
        self.assertTrue(any("invalid manifest" in line for line in lines))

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

    def test_windows_sdk_discovery_checks_sibling_platforms_directory(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            install_root = Path(tmp) / "Programs" / "Swift"
            toolchain = install_root / "Toolchains" / "6.4.3+Asserts"
            toolchain.mkdir(parents=True)
            platform_root = install_root.parent / "Platforms" / "6.4.3" / "Windows.platform"
            sdk = platform_root / "Developer" / "SDKs" / "Windows.sdk"
            swift_modules = sdk / "usr" / "lib" / "swift" / "windows" / "Swift.swiftmodule"
            swift_modules.mkdir(parents=True)
            roots = _discover_windows_sdk_roots([install_root / "Platforms", install_root.parent / "Platforms"])
            self.assertEqual(roots, [sdk])

    def test_sdk_selection_prefers_toolchain_version_match(self):
        from pathlib import Path
        roots = [
            Path("Platforms/6.4.2/Windows.platform/Developer/SDKs/Windows.sdk"),
            Path("Platforms/6.4.3/Windows.platform/Developer/SDKs/Windows.sdk"),
        ]
        selected = _select_windows_sdk_root(roots, "6.4.3+Asserts")
        self.assertEqual(selected, roots[1])

    def test_sdk_selection_falls_back_to_latest_numeric_version(self):
        from pathlib import Path
        roots = [
            Path("Platforms/6.3.9/Windows.platform/Developer/SDKs/Windows.sdk"),
            Path("Platforms/6.4.1/Windows.platform/Developer/SDKs/Windows.sdk"),
        ]
        selected = _select_windows_sdk_root(roots, "6.4.3+Asserts")
        self.assertEqual(selected, roots[1])

    def test_sdk_selection_returns_none_for_empty_roots(self):
        self.assertIsNone(_select_windows_sdk_root([], "6.4.3+Asserts"))

    def test_package_workspace_has_separate_valid_build_and_completion_files(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            package, main_source = _write_package_workspace(Path(tmp))
            self.assertTrue(package.is_file())
            manifest_text = package.read_text(encoding="utf-8")
            self.assertIn('products: [.executable(name: "App", targets: ["App"])],', manifest_text)
            self.assertTrue(main_source.is_file())
            self.assertEqual(main_source.read_text(encoding="utf-8"), 'let widget = swiftStudioProbeFunction()\nprint(widget.probeMethod())\n')
            completion, cases = _write_project_completion_fixture(Path(tmp))
            self.assertNotEqual(completion, main_source)
            self.assertEqual(len(cases), 15)


    def test_workspace_lsp_config_explicitly_sets_sdk_and_target(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            sdk = workspace / "SDK" / "Windows.sdk"
            config_path = _write_lsp_workspace_config(workspace, sdk)
            config = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(config["swiftPM"]["sdk"], str(sdk))
            self.assertEqual(config["swiftPM"]["triple"], "x86_64-unknown-windows-msvc")

    def test_global_lsp_config_sets_debug_level_in_isolated_home(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = _write_sourcekit_lsp_user_config(Path(tmp), "debug")
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"logging": {"level": "debug"}})

    def test_workspace_lsp_config_omits_sdk_when_not_detected(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            config_path = _write_lsp_workspace_config(Path(tmp), None)
            config = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertNotIn("sdk", config["swiftPM"])
            self.assertIn("triple", config["swiftPM"])


    def test_target_triple_is_extracted_from_print_target_info(self):
        output = '{"target": {"triple": "x86_64-unknown-windows-msvc"}, "paths": {}}'
        self.assertEqual(_parse_target_triple(output), "x86_64-unknown-windows-msvc")
        self.assertIsNone(_parse_target_triple("not json"))

    def test_resource_diagnostics_use_supported_swiftc_commands(self):
        from pathlib import Path
        from unittest.mock import patch
        from builder.windows_ide.sourcekit_lsp_probe import _resource_paths

        seen = []
        def fake_run(command, cwd, timeout=30, env=None):
            seen.append(command)
            if "-print-target-info" in command:
                return {"exitCode": 0, "stdout": '{"paths": {}}', "stderr": ""}
            return {"exitCode": 0, "stdout": "-resource-dir <path>", "stderr": ""}

        with patch("builder.windows_ide.sourcekit_lsp_probe._run_diagnostic", side_effect=fake_run):
            result = _resource_paths(Path("swiftc.exe"))
        self.assertEqual(len(seen), 2)
        self.assertNotIn("-print-resource-dir", [arg for command in seen for arg in command])
        self.assertTrue(result["resourceDirFlagSupported"])
        self.assertEqual(result["windowsSdkRoots"], [])

    def test_manifest_diagnostic_variants_are_isolated_and_reported(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from builder.windows_ide.sourcekit_lsp_probe import _diagnose_manifest_variants

        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            calls = []
            def fake_run(command, cwd, timeout=30, env=None):
                manifest_text = (Path(cwd) / "Package.swift").read_text(encoding="utf-8")
                calls.append((command, cwd, manifest_text))
                return {"command": command, "exitCode": 0, "stdout": "{}", "stderr": ""}
            with patch("builder.windows_ide.sourcekit_lsp_probe._run_diagnostic", side_effect=fake_run):
                results = _diagnose_manifest_variants(Path("swift.exe"), workspace, env={"TEST": "1"})
            self.assertEqual(set(results), {"minimal", "library_target", "executable_product"})
            self.assertEqual(len(calls), 3)
            manifest_contents = [call[2] for call in calls]
            self.assertTrue(all(manifest.splitlines()[0] == "// swift-tools-version: 6.0" for manifest in manifest_contents))
            self.assertTrue(all("import PackageDescription" in manifest for manifest in manifest_contents))
            for name in results:
                package = workspace / "manifest-diagnostics" / name / "Package.swift"
                self.assertTrue(package.is_file())
                self.assertIn("dump-package", calls[list(results).index(name)][0])



if __name__ == "__main__":
    unittest.main()
