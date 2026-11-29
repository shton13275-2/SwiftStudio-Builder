#!/usr/bin/env python3
"""Helpers for producing and validating versioned Builder results."""

from __future__ import annotations

import json
import pathlib
from typing import Any

RESULT_KEYS = {"schema_version", "request_id", "status", "builder_version", "diagnostics", "toolchain", "artifacts"}
DIAGNOSTIC_KEYS = {"level", "message", "file", "line"}
TOOLCHAIN_KEYS = {"runner_os", "swift_version", "xcode_version", "sdk"}
ARTIFACT_KEYS = {"name", "size_bytes", "sha256", "download_url"}


def create_result(
    request_id: str,
    status: str,
    builder_version: str,
    diagnostics: list[dict[str, Any]] | None = None,
    toolchain: dict[str, Any] | None = None,
    artifacts: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if status not in {"queued", "running", "success", "failure", "cancelled"}:
        raise ValueError(f"Unsupported status: {status}")
    return {
        "schema_version": "1.0",
        "request_id": request_id,
        "status": status,
        "builder_version": builder_version,
        "diagnostics": diagnostics or [],
        "toolchain": toolchain or {},
        "artifacts": artifacts or [],
    }


def validate_result(result: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(result, dict):
        return ["Result must be a JSON object."]
    if set(result) != RESULT_KEYS:
        errors.append("Result has missing or unexpected top-level fields.")
        return errors
    if result.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'.")
    if not isinstance(result.get("request_id"), str) or not result["request_id"]:
        errors.append("request_id must be a non-empty string.")
    if result.get("status") not in {"queued", "running", "success", "failure", "cancelled"}:
        errors.append("status is invalid.")
    if not isinstance(result.get("builder_version"), str) or not result["builder_version"]:
        errors.append("builder_version must be a non-empty string.")
    diagnostics = result.get("diagnostics")
    if not isinstance(diagnostics, list):
        errors.append("diagnostics must be an array.")
    else:
        for index, item in enumerate(diagnostics):
            if not isinstance(item, dict) or not {"level", "message"}.issubset(item) or set(item) - DIAGNOSTIC_KEYS:
                errors.append(f"diagnostics[{index}] has invalid fields.")
                continue
            if item.get("level") not in {"info", "warning", "error"} or not isinstance(item.get("message"), str):
                errors.append(f"diagnostics[{index}] has invalid level/message.")
            if item.get("file") is not None and not isinstance(item["file"], str):
                errors.append(f"diagnostics[{index}].file must be a string or null.")
            if item.get("line") is not None and (not isinstance(item["line"], int) or item["line"] < 1):
                errors.append(f"diagnostics[{index}].line must be a positive integer or null.")
    toolchain = result.get("toolchain")
    if not isinstance(toolchain, dict) or set(toolchain) - TOOLCHAIN_KEYS:
        errors.append("toolchain must be an object with supported fields only.")
    elif any(value is not None and not isinstance(value, str) for value in toolchain.values()):
        errors.append("toolchain values must be strings or null.")
    artifacts = result.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("artifacts must be an array.")
    else:
        for index, item in enumerate(artifacts):
            if not isinstance(item, dict) or not {"name", "size_bytes"}.issubset(item) or set(item) - ARTIFACT_KEYS:
                errors.append(f"artifacts[{index}] has invalid fields.")
                continue
            if not isinstance(item.get("name"), str) or not item["name"]:
                errors.append(f"artifacts[{index}].name must be non-empty.")
            if not isinstance(item.get("size_bytes"), int) or item["size_bytes"] < 0:
                errors.append(f"artifacts[{index}].size_bytes must be a non-negative integer.")
            if item.get("sha256") is not None and (not isinstance(item["sha256"], str) or len(item["sha256"]) != 64):
                errors.append(f"artifacts[{index}].sha256 must be a 64-character string or null.")
            if item.get("download_url") is not None and not isinstance(item["download_url"], str):
                errors.append(f"artifacts[{index}].download_url must be a string or null.")
    return errors


def write_result(result: dict[str, Any], destination: pathlib.Path) -> pathlib.Path:
    errors = validate_result(result)
    if errors:
        raise ValueError("Invalid Builder result: " + "; ".join(errors))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return destination
