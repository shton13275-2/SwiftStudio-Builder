#!/usr/bin/env python3
"""Execute supported Builder request targets against a workspace safely."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from builder.integration.result_report import create_result, write_result, validate_result
from builder.integration.validate_build_request import validate_request
from builder.run_builder import inspect_project
from builder.integration.build_simulator_request import build_simulator_request
from builder.integration.build_device_ipa_request import build_device_ipa_request

BUILDER_VERSION = "0.7.0"


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def execute_request(request: object, workspace: pathlib.Path, inspection_output: pathlib.Path) -> dict:
    errors = validate_request(request)
    if errors:
        return create_result(
            request_id=request.get("request_id", "invalid") if isinstance(request, dict) else "invalid",
            status="failure",
            builder_version=BUILDER_VERSION,
            diagnostics=[{"level": "error", "message": error} for error in errors],
        )

    assert isinstance(request, dict)
    request_id = request["request_id"]
    workspace_root = workspace.resolve()
    if request["target"] in {"simulator", "device_ipa"}:
        runner = build_simulator_request if request["target"] == "simulator" else build_device_ipa_request
        target_label = "Simulator" if request["target"] == "simulator" else "Device IPA"
        try:
            build = runner(request, workspace_root)
        except Exception as exc:
            build = {
                "success": False,
                "diagnostics": [f"{target_label} build runner error: {type(exc).__name__}: {exc}"],
                "artifacts": [],
            }
        artifact_records = []
        for artifact in build.get("artifacts", []):
            artifact_path = pathlib.Path(artifact["path"]).resolve()
            try:
                artifact_path.relative_to(workspace_root)
            except ValueError:
                return create_result(
                    request_id=request_id,
                    status="failure",
                    builder_version=BUILDER_VERSION,
                    diagnostics=[{"level": "error", "message": "Build artifact path escapes the workspace."}],
                )
            if artifact_path.is_file():
                artifact_records.append({
                    "name": artifact_path.name,
                    "size_bytes": artifact_path.stat().st_size,
                    "sha256": sha256_file(artifact_path),
                    "download_url": None,
                })
        return create_result(
            request_id=request_id,
            status="success" if build.get("success") else "failure",
            builder_version=BUILDER_VERSION,
            diagnostics=[{"level": "info" if build.get("success") else "error", "message": message} for message in build.get("diagnostics", [])],
            toolchain={"runner_os": "macOS", "swift_version": build.get("toolchain", {}).get("swift_version"), "xcode_version": build.get("toolchain", {}).get("xcode_version"), "sdk": build.get("toolchain", {}).get("sdk", "iOS Simulator" if request["target"] == "simulator" else "iOS Device")},
            artifacts=artifact_records,
        )

    workspace_root = workspace.resolve()
    project_root = (workspace_root / request["project_path"]).resolve()
    try:
        project_root.relative_to(workspace_root)
    except ValueError:
        return create_result(
            request_id=request_id,
            status="failure",
            builder_version=BUILDER_VERSION,
            diagnostics=[{"level": "error", "message": "Resolved project path escapes the workspace."}],
        )
    if not project_root.is_dir():
        return create_result(
            request_id=request_id,
            status="failure",
            builder_version=BUILDER_VERSION,
            diagnostics=[{"level": "error", "message": "Project path does not point to an existing directory."}],
        )

    inspection = inspect_project(project_root)
    inspection_output = inspection_output.resolve()
    try:
        inspection_output.relative_to(workspace_root)
    except ValueError:
        return create_result(
            request_id=request_id,
            status="failure",
            builder_version=BUILDER_VERSION,
            diagnostics=[{"level": "error", "message": "Inspection output path must remain inside the workspace."}],
        )
    inspection_output.parent.mkdir(parents=True, exist_ok=True)
    inspection_output.write_text(json.dumps(inspection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    digest = hashlib.sha256(inspection_output.read_bytes()).hexdigest()
    return create_result(
        request_id=request_id,
        status="success" if inspection["detected"] else "failure",
        builder_version=BUILDER_VERSION,
        diagnostics=[{
            "level": "info" if inspection["detected"] else "error",
            "message": f"Inspection completed: {inspection['counts']['swift_files']} Swift files detected.",
        }],
        toolchain={"runner_os": None, "swift_version": None, "xcode_version": None, "sdk": None},
        artifacts=[{
            "name": inspection_output.name,
            "size_bytes": inspection_output.stat().st_size,
            "sha256": digest,
            "download_url": None,
        }],
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=pathlib.Path)
    parser.add_argument("--workspace", type=pathlib.Path, default=pathlib.Path.cwd())
    parser.add_argument("--result", type=pathlib.Path, default=pathlib.Path("build-result.json"))
    parser.add_argument("--inspection", type=pathlib.Path, default=pathlib.Path("project-inspection.json"))
    args = parser.parse_args()
    try:
        request = json.loads(args.request.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid request JSON: {exc}", file=sys.stderr)
        return 2

    workspace_root = args.workspace.resolve()
    result_path = (workspace_root / args.result).resolve()
    try:
        result_path.relative_to(workspace_root)
    except ValueError:
        print("Result output path must stay inside workspace.", file=sys.stderr)
        return 2
    result = execute_request(request, workspace_root, workspace_root / args.inspection)
    problems = validate_result(result)
    if problems:
        print("Result validation failed: " + "; ".join(problems), file=sys.stderr)
        return 2
    write_result(result, result_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
