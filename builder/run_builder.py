#!/usr/bin/env python3
"""SwiftStudio Builder v0.2: inspect Swift project structure (no compilation)."""

from __future__ import annotations

import json
import os
import pathlib
import sys

SKIP_DIRS = {".git", ".build", "build", "DerivedData", "Pods", "Carthage"}
SKIP_DIRS_LOWER = {name.lower() for name in SKIP_DIRS}


def inspect_project(project_root: pathlib.Path) -> dict:
    root = project_root.resolve()
    swift_files: list[str] = []
    package_manifests: list[str] = []
    xcode_projects: list[str] = []
    xcode_workspaces: list[str] = []
    other_files: list[str] = []

    for current, dirs, files in os.walk(root):
        current_path = pathlib.Path(current)
        dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP_DIRS_LOWER and not d.startswith(".") and not (current_path / d).is_symlink())
        rel_current = current_path.relative_to(root)
        for name in sorted(files):
            path = current_path / name
            if path.is_symlink():
                continue
            rel = (rel_current / name).as_posix()
            if name == "Package.swift":
                package_manifests.append(rel)
            elif name.endswith(".swift"):
                swift_files.append(rel)
            elif name.endswith(".pbxproj") and current_path.name.endswith(".xcodeproj"):
                xcode_projects.append(current_path.relative_to(root).as_posix())
            elif name.endswith(".plist") and current_path.name.endswith(".xcworkspace"):
                xcode_workspaces.append(current_path.relative_to(root).as_posix())
            else:
                other_files.append(rel)

        # Report project containers as folders even though they are not ordinary files.
        for name in dirs:
            if name.endswith(".xcodeproj"):
                xcode_projects.append((current_path / name).relative_to(root).as_posix())
            elif name.endswith(".xcworkspace"):
                xcode_workspaces.append((current_path / name).relative_to(root).as_posix())

    formats = []
    if package_manifests:
        formats.append("Swift Package")
    if xcode_projects:
        formats.append("Xcode Project")
    if xcode_workspaces:
        formats.append("Xcode Workspace")
    if swift_files and not formats:
        formats.append("Swift source folder")

    detected = bool(swift_files or package_manifests or xcode_projects or xcode_workspaces)
    return {
        "project_root": str(root),
        "detected": detected,
        "project_types": formats,
        "counts": {
            "swift_files": len(swift_files),
            "package_manifests": len(package_manifests),
            "xcode_projects": len(set(xcode_projects)),
            "xcode_workspaces": len(set(xcode_workspaces)),
        },
        "swift_files": swift_files,
        "package_manifests": package_manifests,
        "xcode_projects": sorted(set(xcode_projects)),
        "xcode_workspaces": sorted(set(xcode_workspaces)),
    }


def main() -> int:
    repository_root = pathlib.Path(__file__).resolve().parents[1]
    config_path = repository_root / "builder" / "config.json"

    print("SwiftStudio Builder v0.2.0")
    print(f"Workspace: {repository_root}")

    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: Cannot read configuration: {exc}", file=sys.stderr)
        return 2

    required = ["builder_version", "mode", "project_path", "output_directory"]
    missing = [name for name in required if name not in config]
    if missing:
        print(f"ERROR: Missing configuration fields: {', '.join(missing)}", file=sys.stderr)
        return 2
    if config["mode"] != "inspect":
        print(f"ERROR: Builder v0.2 requires mode='inspect'; got {config['mode']!r}", file=sys.stderr)
        return 2

    project_root = (repository_root / config["project_path"]).resolve()
    if not project_root.is_dir():
        print(f"ERROR: Project path is not a directory: {project_root}", file=sys.stderr)
        return 2
    try:
        project_root.relative_to(repository_root.resolve())
    except ValueError:
        print("ERROR: Project path must stay inside the repository workspace.", file=sys.stderr)
        return 2

    report = inspect_project(project_root)
    print("Project inspection:")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["detected"]:
        print("WARNING: No supported Swift project inputs were detected in this Builder repository.")

    output_dir = (repository_root / config["output_directory"]).resolve()
    try:
        output_dir.relative_to(repository_root.resolve())
    except ValueError:
        print("ERROR: Output directory must stay inside the repository workspace.", file=sys.stderr)
        return 2
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "project-inspection.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Inspection report: {report_path.relative_to(repository_root)}")
    print("Project inspection: PASS")
    print("NOTE: This version inspects project structure only; it does not compile or package apps.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
