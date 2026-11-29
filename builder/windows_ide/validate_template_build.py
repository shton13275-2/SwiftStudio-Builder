"""Generate a Windows IDE starter and compile it with Xcode on macOS CI."""
from pathlib import Path
import subprocess
import tempfile

from builder.windows_ide.project_templates import write_project


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="swiftstudio-template-") as temp:
        project_dir = Path(temp) / "GeneratedApp"
        write_project(project_dir, "GeneratedApp")
        command = [
            "xcodebuild",
            "-project", str(project_dir / "GeneratedApp.xcodeproj"),
            "-scheme", "GeneratedApp",
            "-sdk", "iphonesimulator",
            "-destination", "generic/platform=iOS Simulator",
            "-derivedDataPath", str(Path(temp) / "DerivedData"),
            "CODE_SIGNING_ALLOWED=NO",
            "build",
        ]
        print("Validating generated Windows IDE project with xcodebuild:")
        print(" ".join(command))
        completed = subprocess.run(command, text=True, capture_output=True)
        print(completed.stdout)
        if completed.stderr:
            print(completed.stderr)
        if completed.returncode != 0:
            print(f"Generated project build failed with exit code {completed.returncode}")
            return completed.returncode
        print("Generated SwiftUI project successfully builds for iOS Simulator.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
