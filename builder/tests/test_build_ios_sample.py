import pathlib
import plistlib
import sys
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from build_ios_sample import build_ios_sample


class IOSBuildPrototypeTests(unittest.TestCase):
    def test_success_report_when_xcode_build_and_app_validation_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            project = root / "builder/samples/ios/HelloIOS/HelloIOS.xcodeproj"
            project.mkdir(parents=True)
            out = root / "build-output/ios-sample"
            app = out / "DerivedData/Build/Products/Debug-iphonesimulator/HelloIOS.app"
            app.mkdir(parents=True)
            (app / "HelloIOS").write_bytes(b"mock executable")
            with (app / "Info.plist").open("wb") as stream:
                plistlib.dump({"CFBundleIdentifier": "org.swiftstudio.builder.sample", "CFBundleExecutable": "HelloIOS"}, stream)

            fake = [
                SimpleNamespace(returncode=0, stdout="Xcode 26.x", stderr=""),
                SimpleNamespace(returncode=0, stdout="iOS Simulator SDK", stderr=""),
                SimpleNamespace(returncode=0, stdout="BUILD SUCCEEDED", stderr=""),
            ]
            with mock.patch("build_ios_sample.subprocess.run", side_effect=lambda *a, **k: fake.pop(0)):
                report = build_ios_sample(root, out)
            self.assertTrue(report["success"])
            self.assertTrue(report["app_validation"]["info_plist_and_executable_valid"])
            self.assertTrue((out / "ios-build-report.json").is_file())

    def test_output_path_outside_workspace_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            project = root / "builder/samples/ios/HelloIOS/HelloIOS.xcodeproj"
            project.mkdir(parents=True)
            with self.assertRaises(ValueError):
                build_ios_sample(root, root.parent / "outside-ios-build")


if __name__ == "__main__":
    unittest.main()
