import pathlib
import plistlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from package_simulator_app import package_simulator_app


class SimulatorAppPackagingTests(unittest.TestCase):
    def make_app(self, workspace):
        app = workspace / "build-output/ios-sample/HelloIOS.app"
        app.mkdir(parents=True)
        (app / "HelloIOS").write_bytes(b"test executable")
        with (app / "Info.plist").open("wb") as stream:
            plistlib.dump({"CFBundleIdentifier": "org.swiftstudio.builder.sample", "CFBundleExecutable": "HelloIOS"}, stream)
        return app

    def test_package_and_validate_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            app = self.make_app(workspace)
            output = workspace / "build-output/packages"
            report = package_simulator_app(workspace, app, output)
            self.assertTrue(report["success"])
            archive_path = output / "HelloIOS.app-Simulator.zip"
            self.assertTrue(archive_path.is_file())
            with zipfile.ZipFile(archive_path) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn("HelloIOS.app/Info.plist", archive.namelist())
                self.assertIn("HelloIOS.app/HelloIOS", archive.namelist())

    def test_outside_workspace_paths_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            app = self.make_app(workspace)
            with self.assertRaises(ValueError):
                package_simulator_app(workspace, app, workspace.parent / "outside-package")

    def test_executable_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            app = workspace / "build-output/Bad.app"
            app.mkdir(parents=True)
            with (app / "Info.plist").open("wb") as stream:
                plistlib.dump({"CFBundleIdentifier": "test.bundle", "CFBundleExecutable": "../outside"}, stream)
            with self.assertRaises(ValueError):
                package_simulator_app(workspace, app, workspace / "build-output/packages")

    def test_malformed_info_plist_rejected_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            app = workspace / "build-output/Bad.app"
            app.mkdir(parents=True)
            (app / "Info.plist").write_bytes(b"not a plist")
            with self.assertRaises(ValueError):
                package_simulator_app(workspace, app, workspace / "build-output/packages")

    def test_missing_executable_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = pathlib.Path(tmp)
            app = workspace / "build-output/HelloIOS.app"
            app.mkdir(parents=True)
            with (app / "Info.plist").open("wb") as stream:
                plistlib.dump({"CFBundleIdentifier": "test.bundle", "CFBundleExecutable": "Missing"}, stream)
            with self.assertRaises(ValueError):
                package_simulator_app(workspace, app, workspace / "build-output/packages")


if __name__ == "__main__":
    unittest.main()
