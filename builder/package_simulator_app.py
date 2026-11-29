#!/usr/bin/env python3
"""SwiftStudio Builder v0.5: validate and package a simulator app bundle."""

from __future__ import annotations

import hashlib
import json
import pathlib
import plistlib
import sys
import zipfile
from datetime import datetime, timezone


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_simulator_app(workspace: pathlib.Path, app_path: pathlib.Path, output_dir: pathlib.Path) -> dict:
    workspace = workspace.resolve()
    app_path = app_path.resolve()
    output_dir = output_dir.resolve()
    for candidate, label in ((app_path, "App bundle"), (output_dir, "Output directory")):
        try:
            candidate.relative_to(workspace)
        except ValueError:
            raise ValueError(f"{label} must remain inside workspace.")

    if app_path.suffix != ".app" or not app_path.is_dir():
        raise ValueError("Expected a built .app directory.")
    info_path = app_path / "Info.plist"
    if not info_path.is_file():
        raise FileNotFoundError("App bundle is missing Info.plist.")
    try:
        with info_path.open("rb") as stream:
            info = plistlib.load(stream)
    except (OSError, plistlib.InvalidFileException, ValueError):
        raise ValueError("App bundle Info.plist is invalid.") from None
    if not isinstance(info, dict):
        raise ValueError("App bundle Info.plist must contain a dictionary.")
    bundle_id = info.get("CFBundleIdentifier")
    executable_name = info.get("CFBundleExecutable")
    if (
        not isinstance(bundle_id, str)
        or not bundle_id.strip()
        or not isinstance(executable_name, str)
        or not executable_name
        or pathlib.Path(executable_name).name != executable_name
        or "/" in executable_name
        or "\\\\" in executable_name
    ):
        raise ValueError("App bundle validation failed: bundle ID or executable name is invalid.")
    executable = app_path / executable_name
    if executable.is_symlink() or not executable.is_file() or executable.stat().st_size == 0:
        raise ValueError("App bundle validation failed: executable missing or invalid.")

    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / f"{app_path.name}-Simulator.zip"
    manifest_path = output_dir / f"{app_path.name}-Simulator.manifest.json"
    report_path = output_dir / "package-validation-report.json"

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for current, dirs, files in __import__("os").walk(app_path, followlinks=False):
            current_path = pathlib.Path(current)
            dirs[:] = sorted(d for d in dirs if not (current_path / d).is_symlink())
            for name in sorted(files):
                file_path = current_path / name
                if file_path.is_symlink():
                    raise ValueError("Symbolic links are not allowed in the app bundle package.")
                relative = file_path.relative_to(app_path.parent).as_posix()
                archive.write(file_path, relative)

    archive_valid = False
    required_entries = {f"{app_path.name}/Info.plist", f"{app_path.name}/{executable_name}"}
    with zipfile.ZipFile(archive_path, "r") as archive:
        names = set(archive.namelist())
        safe_names = all(not pathlib.PurePosixPath(name).is_absolute() and ".." not in pathlib.PurePosixPath(name).parts for name in names)
        archive_valid = archive.testzip() is None and required_entries.issubset(names) and safe_names

    manifest = {
        "artifact": archive_path.name,
        "sha256": sha256_file(archive_path),
        "artifact_size_bytes": archive_path.stat().st_size,
        "application_bundle": app_path.name,
        "bundle_identifier": bundle_id,
        "executable": executable_name,
        "build_target": "iOS Simulator",
        "code_signing": "disabled",
        "installable_on_physical_devices": False,
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = {
        "builder_stage": "v0.5-package-and-validate-simulator-app",
        "success": bool(archive_valid),
        "app_bundle": app_path.relative_to(workspace).as_posix(),
        "archive": archive_path.relative_to(workspace).as_posix(),
        "manifest": manifest_path.relative_to(workspace).as_posix(),
        "archive_validation": {
            "zip_integrity_passed": archive_valid,
            "required_entries_present": required_entries.issubset(names),
            "paths_safe": safe_names,
        },
        "artifact_metadata": manifest,
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Package validation report: {report_path.relative_to(workspace)}")
    return report


def main() -> int:
    workspace = pathlib.Path(__file__).resolve().parents[1]
    app = workspace / "build-output" / "ios-sample" / "DerivedData" / "Build" / "Products" / "Debug-iphonesimulator" / "HelloIOS.app"
    output = workspace / "build-output" / "packages"
    try:
        report = package_simulator_app(workspace, app, output)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"ERROR: Packaging failed: {exc}", file=sys.stderr)
        return 2
    if report["success"]:
        print("Simulator app package validation: PASS")
        return 0
    print("Simulator app package validation: FAIL", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
