#!/usr/bin/env python3
"""SwiftStudio Builder v0.1 scaffold: validate configuration and report runner."""

from __future__ import annotations

import json
import os
import pathlib
import sys


def main() -> int:
    repository_root = pathlib.Path(__file__).resolve().parents[1]
    config_path = repository_root / "builder" / "config.json"

    print("SwiftStudio Builder v0.1.0")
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

    if config["mode"] != "validate":
        print(f"ERROR: Scaffold only supports mode='validate'; got {config['mode']!r}", file=sys.stderr)
        return 2

    print("Configuration validation: PASS")
    print(f"Builder version: {config['builder_version']}")
    print(f"Mode: {config['mode']}")
    print(f"Output directory: {config['output_directory']}")
    print(f"CI environment: {os.environ.get('CI', 'not set')}")
    print("NOTE: iOS compilation and IPA packaging are not implemented in this scaffold.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
