#!/usr/bin/env python3
"""Helpers for producing versioned, machine-readable Builder results."""

from __future__ import annotations

import json
import pathlib
from typing import Any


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


def write_result(result: dict[str, Any], destination: pathlib.Path) -> pathlib.Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return destination
