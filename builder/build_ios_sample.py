#!/usr/bin/env python3
"""SwiftStudio Builder v0.4: build a minimal iOS app for Simulator (unsigned)."""

from __future__ import annotations

import json
import pathlib
import plistlib
import subprocess
import sys
from datetime import datetime, timezone


def run_command(command: list[str]) -> dict:
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        return {"command": command, "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    except OSError as exc:
        return {"command": command, "exit_code": 127, "stdout": "", "stderr": str(exc)}


def build_ios_sample(workspace: pathlib.Path, output_dir: pathlib.Path) -> dict:
    workspace = workspace.resolve()
    output_dir = output_dir.resolve()
    try:
        output_dir.relative_to(workspace)
    except ValueError:
        raise ValueError("Output directory must stay inside workspace.")

    project = workspace / "builder" / "samples" / "ios" / "HelloIOS" / "HelloIOS.xcodeproj"
    scheme = "HelloIOS"
    derived_data = output_dir / "DerivedData"
    report_path = output_dir / "ios-build-report.json"
    app_path = derived_data / "Build" / "Products" / "Debug-iphonesimulator" / "HelloIOS.app"

    if not project.is_dir():
        raise FileNotFoundError(f"Sample Xcode project not found: {project}")

    xcode_version = run_command(["xcodebuild", "-version"])
    sdk_list = run_command(["xcodebuild", "-showsdks"])
    build_command = [
        "xcodebuild", "-project", str(project), "-scheme", scheme,
        "-configuration", "Debug", "-sdk", "iphonesimulator",
        "-destination", "generic/platform=iOS Simulator",
        "-derivedDataPath", str(derived_data),
        "CODE_SIGNING_ALLOWED=NO", "build",
    ]
    build_result = run_command(build_command)
    app_valid = False
    app_metadata = {}
    if build_result["exit_code"] == 0 and app_path.is_dir():
        info_path = app_path / "Info.plist"
        executable_name = "HelloIOS"
        executable_path = app_path / executable_name
        if info_path.is_file() and executable_path.is_file():
            try:
                with info_path.open("rb") as stream:
                    plist = plistlib.load(stream)
                app_metadata = {
                    "bundle_identifier": plist.get("CFBundleIdentifier"),
                    "display_name": plist.get("CFBundleDisplayName"),
                    "minimum_os_version": plist.get("MinimumOSVersion"),
                    "executable": plist.get("CFBundleExecutable"),
                }
                app_valid = bool(plist.get("CFBundleIdentifier") and executable_path.stat().st_size > 0)
            except (OSError, plistlib.InvalidFileException):
                app_valid = False

    report = {
        "builder_stage": "v0.4-ios-simulator-build-prototype",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "success": bool(xcode_version["exit_code"] == 0 and sdk_list["exit_code"] == 0 and build_result["exit_code"] == 0 and app_valid),
        "project": project.relative_to(workspace).as_posix(),
        "scheme": scheme,
        "destination": "generic/platform=iOS Simulator",
        "signing": "disabled",
        "xcode_version": xcode_version,
        "available_sdks": sdk_list,
        "build": build_result,
        "app_bundle": app_path.relative_to(workspace).as_posix() if app_path.exists() else None,
        "app_validation": {"app_bundle_exists": app_path.is_dir(), "info_plist_and_executable_valid": app_valid, "metadata": app_metadata},
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"iOS build report: {report_path.relative_to(workspace)}")
    return report


def main() -> int:
    workspace = pathlib.Path(__file__).resolve().parents[1]
    output_dir = workspace / "build-output" / "ios-sample"
    try:
        report = build_ios_sample(workspace, output_dir)
    except (OSError, ValueError) as exc:
        print(f"ERROR: iOS build prototype could not start: {exc}", file=sys.stderr)
        return 2
    if report["success"]:
        print("iOS Simulator build prototype: PASS")
        return 0
    print("iOS Simulator build prototype: FAIL", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
