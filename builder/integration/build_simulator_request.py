#!/usr/bin/env python3
"""Build and package a caller-provided Xcode project for iOS Simulator."""

from __future__ import annotations

import hashlib
import json
import pathlib
import plistlib
import subprocess
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from builder.package_simulator_app import package_simulator_app

BUILDER_VERSION = "0.7.0"


def run(command: list[str]) -> dict[str, Any]:
    try:
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        return {"command": command, "exit_code": completed.returncode, "stdout": completed.stdout, "stderr": completed.stderr}
    except OSError as exc:
        return {"command": command, "exit_code": 127, "stdout": "", "stderr": str(exc)}


IGNORED_CONTAINER_PARENT_DIRS = {
    ".git", ".swiftpm", "__pycache__", "build", "build-output", "deriveddata",
    "pods", "carthage", "node_modules", ".venv", "venv",
}


def _is_discoverable_container(path: pathlib.Path, root: pathlib.Path) -> bool:
    if not path.is_dir() or path.is_symlink():
        return False
    try:
        parent_parts = path.relative_to(root).parts[:-1]
    except ValueError:
        return False
    if any(part.startswith(".") or part.lower() in IGNORED_CONTAINER_PARENT_DIRS for part in parent_parts):
        return False
    return True


def _find_container_directories(root: pathlib.Path, suffix: str) -> list[pathlib.Path]:
    import os

    found = []
    if root.name.endswith(suffix) and _is_discoverable_container(root, root.parent):
        found.append(root)
    for current, dirs, _files in os.walk(root, followlinks=False):
        current_path = pathlib.Path(current)
        dirs[:] = sorted(
            name for name in dirs
            if not (current_path / name).is_symlink()
            and not name.startswith(".")
            and name.lower() not in IGNORED_CONTAINER_PARENT_DIRS
        )
        found.extend(current_path / name for name in dirs if name.endswith(suffix) and not (suffix == ".xcworkspace" and current_path.name.endswith(".xcodeproj")))
    return sorted(found)


def discover_container(project_root: pathlib.Path) -> tuple[str, pathlib.Path] | None:
    root = project_root.resolve()
    workspaces = _find_container_directories(root, ".xcworkspace")
    projects = _find_container_directories(root, ".xcodeproj")
    if len(workspaces) == 1:
        return "workspace", workspaces[0]
    if len(workspaces) > 1:
        return None
    if len(projects) == 1:
        return "project", projects[0]
    return None


def build_simulator_request(request: dict[str, Any], workspace: pathlib.Path) -> dict[str, Any]:
    workspace = workspace.resolve()
    project_root = (workspace / request["project_path"]).resolve()
    try:
        project_root.relative_to(workspace)
    except ValueError:
        return {"success": False, "diagnostics": ["Project path escapes the workspace."], "artifacts": []}
    if not project_root.is_dir():
        return {"success": False, "diagnostics": ["Project path is not an existing directory."], "artifacts": []}

    container = discover_container(project_root)
    if container is None:
        return {"success": False, "diagnostics": ["Could not uniquely detect an Xcode workspace or project. Add a single .xcworkspace or .xcodeproj to the requested project folder."], "artifacts": []}
    container_type, container_path = container
    list_command = ["xcodebuild", "-list", "-json", "-workspace" if container_type == "workspace" else "-project", str(container_path)]
    listing = run(list_command)
    if listing["exit_code"] != 0:
        return {"success": False, "diagnostics": ["xcodebuild scheme discovery failed: " + listing["stderr"][-2500:]], "artifacts": []}
    try:
        listing_data = json.loads(listing["stdout"])
        schemes = listing_data.get("workspace", {}).get("schemes", []) if container_type == "workspace" else listing_data.get("project", {}).get("schemes", [])
    except json.JSONDecodeError:
        return {"success": False, "diagnostics": ["xcodebuild returned invalid scheme-list JSON."], "artifacts": []}
    if not isinstance(schemes, list) or not schemes:
        return {"success": False, "diagnostics": ["No shared build schemes were found."], "artifacts": []}
    requested_scheme = request.get("scheme")
    if requested_scheme:
        if requested_scheme not in schemes:
            return {"success": False, "diagnostics": [f"Requested scheme '{requested_scheme}' was not found. Available schemes: {', '.join(schemes)}"], "artifacts": []}
        scheme = requested_scheme
    elif len(schemes) == 1:
        scheme = schemes[0]
    else:
        return {"success": False, "diagnostics": ["Multiple schemes found. Set the optional 'scheme' request field. Available: " + ", ".join(schemes)], "artifacts": []}

    output_root = workspace / "build-output" / request["request_id"]
    derived_data = output_root / "DerivedData"
    log_path = output_root / "xcodebuild.log"
    output_root.mkdir(parents=True, exist_ok=True)
    build_command = [
        "xcodebuild", "-workspace" if container_type == "workspace" else "-project", str(container_path),
        "-scheme", scheme, "-configuration", "Debug", "-sdk", "iphonesimulator",
        "-destination", "generic/platform=iOS Simulator", "-derivedDataPath", str(derived_data),
        "CODE_SIGNING_ALLOWED=NO", "CODE_SIGNING_REQUIRED=NO", "CODE_SIGN_IDENTITY=", "build",
    ]
    build = run(build_command)
    log_path.write_text(build["stdout"] + "\n--- STDERR ---\n" + build["stderr"], encoding="utf-8")
    if build["exit_code"] != 0:
        return {"success": False, "diagnostics": ["xcodebuild failed; see xcodebuild.log. " + build["stderr"][-2000:]], "artifacts": [{"path": log_path, "name": log_path.name}]}

    products = derived_data / "Build" / "Products" / "Debug-iphonesimulator"
    apps = sorted(p for p in products.glob("*.app") if p.is_dir())
    if len(apps) != 1:
        return {"success": False, "diagnostics": [f"Expected exactly one built .app in {products}, found {len(apps)}."], "artifacts": [{"path": log_path, "name": log_path.name}]}
    app = apps[0]
    info_path = app / "Info.plist"
    if not info_path.is_file():
        return {"success": False, "diagnostics": ["Built app is missing Info.plist."], "artifacts": [{"path": log_path, "name": log_path.name}]}
    try:
        info = plistlib.loads(info_path.read_bytes())
    except (OSError, plistlib.InvalidFileException, ValueError):
        return {"success": False, "diagnostics": ["Built app Info.plist could not be parsed."], "artifacts": [{"path": log_path, "name": log_path.name}]}
    executable_name = info.get("CFBundleExecutable") if isinstance(info, dict) else None
    bundle_identifier = info.get("CFBundleIdentifier") if isinstance(info, dict) else None
    if (
        not isinstance(bundle_identifier, str)
        or not bundle_identifier.strip()
        or not isinstance(executable_name, str)
        or not executable_name
        or pathlib.Path(executable_name).name != executable_name
        or any(ch in executable_name for ch in ("/", chr(92)))
    ):
        return {"success": False, "diagnostics": ["Built app validation failed: bundle ID or executable name is invalid."], "artifacts": [{"path": log_path, "name": log_path.name}]}
    executable = app / executable_name
    if executable.is_symlink() or not executable.is_file() or executable.stat().st_size == 0:
        return {"success": False, "diagnostics": ["Built app validation failed: executable is missing or invalid."], "artifacts": [{"path": log_path, "name": log_path.name}]}

    package_dir = output_root / "packages"
    package_report = package_simulator_app(workspace, app, package_dir)
    xcode_toolchain = run(["xcodebuild", "-version"])
    swift_toolchain = run(["swift", "--version"])
    xcode_text = xcode_toolchain["stdout"].strip()
    swift_text = swift_toolchain["stdout"].strip()
    toolchain = {
        "xcode_version": xcode_text.splitlines()[0] if xcode_toolchain["exit_code"] == 0 and xcode_text else None,
        "swift_version": swift_text.splitlines()[0] if swift_toolchain["exit_code"] == 0 and swift_text else None,
        "sdk": "iOS Simulator (iphonesimulator)",
    }
    archive = pathlib.Path(package_report["archive"])
    archive = workspace / archive
    manifest = workspace / package_report["manifest"]
    report = package_dir / "package-validation-report.json"
    artifacts = []
    for path in (archive, manifest, report, log_path):
        if path.is_file():
            artifacts.append({"path": path, "name": path.name})
    return {
        "success": bool(package_report["success"]),
        "scheme": scheme,
        "container": container_path.relative_to(workspace).as_posix(),
        "app_bundle": app.relative_to(workspace).as_posix(),
        "bundle_identifier": info["CFBundleIdentifier"],
        "diagnostics": ["Simulator build and app bundle validation passed." if package_report["success"] else "Package validation failed."],
        "toolchain": toolchain,
        "artifacts": artifacts,
    }


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: build_simulator_request.py <request.json> <workspace>", file=sys.stderr)
        return 2
    try:
        request = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
        workspace = pathlib.Path(sys.argv[2]).resolve()
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid request: {exc}", file=sys.stderr)
        return 2
    result = build_simulator_request(request, workspace)
    print(json.dumps({k: v for k, v in result.items() if k != "artifacts"}, ensure_ascii=False, indent=2))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
