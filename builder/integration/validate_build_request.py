#!/usr/bin/env python3
"""Validate versioned SwiftStudio Builder integration requests without running builds."""

from __future__ import annotations

import json
import re
import sys

REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
ALLOWED_KEYS = {"schema_version", "request_id", "target", "project_path", "scheme"}
REQUIRED_KEYS = {"schema_version", "request_id", "target", "project_path"}
ALLOWED_TARGETS = {"inspect", "simulator", "device_ipa"}


def validate_request(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Request must be a JSON object."]
    extra = sorted(set(data) - ALLOWED_KEYS)
    missing = sorted(REQUIRED_KEYS - set(data))
    if extra:
        errors.append(f"Unknown fields: {', '.join(extra)}")
    if missing:
        errors.append(f"Missing fields: {', '.join(missing)}")
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'.")
    request_id = data.get("request_id")
    if not isinstance(request_id, str) or not REQUEST_ID_RE.fullmatch(request_id):
        errors.append("request_id must be 1-64 characters: letters, digits, dot, underscore, or hyphen.")
    target = data.get("target")
    if not isinstance(target, str) or target not in ALLOWED_TARGETS:
        errors.append("target must be 'inspect', 'simulator', or 'device_ipa'.")
    scheme = data.get("scheme")
    if scheme is not None and (not isinstance(scheme, str) or not scheme.strip() or len(scheme) > 120):
        errors.append("scheme must be a non-empty string up to 120 characters when provided.")
    path = data.get("project_path")
    if not isinstance(path, str) or not path.strip():
        errors.append("project_path must be a non-empty relative path.")
    elif path == ".":
        pass
    elif len(path) > 240 or "\\" in path or path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        errors.append("project_path must be a workspace-relative POSIX path (max 240 characters).")
    else:
        parts = path.split("/")
        if any(part in {"", ".", ".."} for part in parts):
            errors.append("project_path must not contain '.', or '..' path segments.")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_build_request.py <request.json>", file=sys.stderr)
        return 2
    try:
        payload = json.loads(open(sys.argv[1], encoding="utf-8").read())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid request JSON: {exc}", file=sys.stderr)
        return 2
    errors = validate_request(payload)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print("Build request validation: PASS")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
