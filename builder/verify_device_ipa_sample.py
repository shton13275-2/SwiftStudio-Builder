#!/usr/bin/env python3
"""Run a real macOS Xcode generic-device build for the bundled sample and validate its IPA."""

from __future__ import annotations

import json
import pathlib
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from builder.integration.build_device_ipa_request import build_device_ipa_request


def main() -> int:
    workspace = pathlib.Path(__file__).resolve().parents[1]
    request = {
        "schema_version": "1.0",
        "request_id": "ci-device-ipa-sample",
        "target": "device_ipa",
        "project_path": "builder/samples/ios/HelloIOS",
        "scheme": "HelloIOS",
    }
    result = build_device_ipa_request(request, workspace)
    # The build result includes pathlib.Path objects in artifact metadata.
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    if not result.get("success"):
        print("Real generic iOS-device build or IPA packaging failed.", file=sys.stderr)
        return 1

    artifacts = {item["name"]: pathlib.Path(item["path"]) for item in result.get("artifacts", [])}
    ipa_files = [path for path in artifacts.values() if path.suffix.lower() == ".ipa"]
    reports = [path for path in artifacts.values() if path.name.endswith("-validation-report.json")]
    manifests = [path for path in artifacts.values() if path.name.endswith(".ipa.manifest.json")]
    if len(ipa_files) != 1 or len(reports) != 1 or len(manifests) != 1:
        print("Expected one IPA, validation report, and manifest.", file=sys.stderr)
        return 1

    ipa_path, report_path, manifest_path = ipa_files[0], reports[0], manifests[0]
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        with zipfile.ZipFile(ipa_path) as archive:
            names = set(archive.namelist())
            corrupt = archive.testzip()
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"Could not read IPA verification outputs: {exc}", file=sys.stderr)
        return 1

    required = {"Payload/HelloIOS.app/Info.plist", "Payload/HelloIOS.app/HelloIOS"}
    checks = {
        "validation_report_success": report.get("success") is True,
        "zip_integrity": corrupt is None,
        "required_payload_entries": required.issubset(names),
        "safe_zip_paths": all(
            not pathlib.PurePosixPath(name).is_absolute()
            and ".." not in pathlib.PurePosixPath(name).parts
            for name in names
        ),
        "manifest_signing_disabled": manifest.get("code_signing") == "disabled",
        "manifest_device_target": manifest.get("build_target") == "iOS Device",
        "manifest_bundle_id": manifest.get("bundle_identifier") == "org.swiftstudio.builder.sample",
        "manifest_sha256_matches": manifest.get("sha256") == report.get("artifact_metadata", {}).get("sha256"),
    }
    print("Device IPA sample verification:")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        print("Device IPA verification failed.", file=sys.stderr)
        return 1
    print(f"Verified unsigned device IPA: {ipa_path.relative_to(workspace)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
