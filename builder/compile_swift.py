#!/usr/bin/env python3
"""SwiftStudio Builder v0.3: compile and smoke-run a controlled Swift sample."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
from datetime import datetime, timezone


def run_command(command: list[str]) -> dict:
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        return {
            "command": command,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except OSError as exc:
        return {
            "command": command,
            "exit_code": 127,
            "stdout": "",
            "stderr": str(exc),
        }


def compile_sample(workspace: pathlib.Path, output_dir: pathlib.Path) -> dict:
    workspace = workspace.resolve()
    output_dir = output_dir.resolve()
    try:
        output_dir.relative_to(workspace)
    except ValueError:
        raise ValueError("Output directory must remain inside the workspace.")

    output_dir.mkdir(parents=True, exist_ok=True)
    source = workspace / "builder" / "samples" / "hello.swift"
    executable = output_dir / "swift-compile-sample"
    report_path = output_dir / "swift-compile-report.json"

    if not source.is_file():
        raise FileNotFoundError(f"Sample Swift source not found: {source}")

    tool_info = run_command(["swiftc", "--version"])
    compile_result = run_command(["swiftc", str(source), "-o", str(executable)])
    run_result = None
    if compile_result["exit_code"] == 0 and executable.is_file():
        run_result = run_command([str(executable)])

    passed = (
        tool_info["exit_code"] == 0
        and compile_result["exit_code"] == 0
        and executable.is_file()
        and run_result is not None
        and run_result["exit_code"] == 0
        and "SwiftStudio Builder v0.3 compile test" in run_result["stdout"]
    )
    report = {
        "builder_stage": "v0.3-swift-compile-experiment",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "success": bool(passed),
        "source": source.relative_to(workspace).as_posix(),
        "executable": executable.relative_to(workspace).as_posix() if executable.exists() else None,
        "swift_version": tool_info,
        "compile": compile_result,
        "smoke_run": run_result,
        "validation": {
            "executable_created": executable.is_file(),
            "expected_output_seen": bool(run_result and "SwiftStudio Builder v0.3 compile test" in run_result["stdout"]),
        },
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Compile experiment report: {report_path.relative_to(workspace)}")
    return report


def main() -> int:
    workspace = pathlib.Path(__file__).resolve().parents[1]
    output_dir = workspace / "build-output" / "swift-compile"
    try:
        report = compile_sample(workspace, output_dir)
    except (OSError, ValueError) as exc:
        print(f"ERROR: Swift compile experiment could not start: {exc}", file=sys.stderr)
        return 2
    if report["success"]:
        print("Swift compile experiment: PASS")
        return 0
    print("Swift compile experiment: FAIL", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
