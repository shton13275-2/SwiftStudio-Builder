import pathlib
import sys
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from compile_swift import compile_sample


class SwiftCompileExperimentTests(unittest.TestCase):
    def test_compile_and_smoke_run_success_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            sample = workspace / "builder" / "samples" / "hello.swift"
            sample.parent.mkdir(parents=True)
            sample.write_text('print("SwiftStudio Builder v0.3 compile test")', encoding="utf-8")
            output = workspace / "build-output" / "swift-compile"

            fake_results = [
                SimpleNamespace(returncode=0, stdout="Swift version 6.x", stderr=""),
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout="SwiftStudio Builder v0.3 compile test\n", stderr=""),
            ]

            def fake_run(command, capture_output, text, check):
                if command[0] == "swiftc" and "--version" not in command:
                    pathlib.Path(command[-1]).touch()
                return fake_results.pop(0)

            with mock.patch("compile_swift.subprocess.run", side_effect=fake_run):
                report = compile_sample(workspace, output)

            self.assertTrue(report["success"])
            self.assertTrue(report["validation"]["executable_created"])
            self.assertTrue(report["validation"]["expected_output_seen"])
            self.assertTrue((output / "swift-compile-report.json").is_file())

    def test_output_directory_outside_workspace_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            outside = workspace.parent / "outside-builder-output"
            with self.assertRaises(ValueError):
                compile_sample(workspace, outside)


if __name__ == "__main__":
    unittest.main()
