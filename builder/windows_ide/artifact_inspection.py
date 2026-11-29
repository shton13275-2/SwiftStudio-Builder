"""Inspect downloaded GitHub Actions artifact ZIPs without extracting them."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import zipfile
from typing import Any

MAX_ENTRIES = 15000
MAX_MANIFEST_BYTES = 64 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 2 * 1024 * 1024 * 1024


def _safe_member(name: str) -> bool:
    if not isinstance(name, str) or not name or "\\" in name or name.startswith("/"):
        return False
    raw_parts = name.split("/")
    if re.match(r"^[A-Za-z]:", name) or any(":" in part for part in raw_parts):
        return False
    if any(part in {"", ".", ".."} for part in raw_parts[:-1]):
        return False
    if raw_parts[-1] in {"", ".", ".."} and not name.endswith("/"):
        return False
    path = pathlib.PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts

def _hash_member(archive: zipfile.ZipFile, name: str) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with archive.open(name, "r") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return size, digest.hexdigest()


def inspect_artifact_zip(path: pathlib.Path) -> dict[str, Any]:
    """Read manifest(s) and verify matching contained artifact checksums, without extraction."""
    summaries: list[dict[str, Any]] = []
    warnings: list[str] = []
    try:
        with zipfile.ZipFile(path, "r") as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ENTRIES:
                return {"metadata": [], "warnings": ["Artifact archive contains too many entries to inspect safely."]}
            if sum(item.file_size for item in entries) > MAX_TOTAL_UNCOMPRESSED_BYTES:
                return {"metadata": [], "warnings": ["Artifact archive exceeds the inspection size limit."]}
            if any(not _safe_member(item.filename) for item in entries):
                return {"metadata": [], "warnings": ["Artifact archive contains unsafe member paths; inspection stopped."]}
            manifests = [item for item in entries if item.filename.endswith(".manifest.json")]
            if not manifests:
                return {"metadata": [], "warnings": ["No manifest JSON was found in this artifact ZIP."]}
            for manifest_info in manifests:
                if manifest_info.file_size > MAX_MANIFEST_BYTES:
                    warnings.append(f"Manifest is too large to inspect: {manifest_info.filename}")
                    continue
                try:
                    manifest = json.loads(archive.read(manifest_info).decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                    warnings.append(f"Manifest is invalid JSON: {manifest_info.filename}")
                    continue
                if not isinstance(manifest, dict):
                    warnings.append(f"Manifest is not a JSON object: {manifest_info.filename}")
                    continue
                artifact_name = manifest.get("artifact")
                matches = []
                if isinstance(artifact_name, str) and pathlib.PurePosixPath(artifact_name).name == artifact_name:
                    matches = [
                        entry for entry in entries
                        if pathlib.PurePosixPath(entry.filename).name == artifact_name and not entry.is_dir()
                    ]
                matched = matches[0] if len(matches) == 1 else None
                if len(matches) > 1:
                    warnings.append(
                        f"Artifact filename is ambiguous in ZIP (duplicate basenames): {manifest_info.filename}"
                    )
                verified = None
                actual_size = None
                actual_hash = None
                if matched is not None:
                    actual_size, actual_hash = _hash_member(archive, matched.filename)
                    expected_hash = manifest.get("sha256")
                    verified = isinstance(expected_hash, str) and expected_hash.lower() == actual_hash
                    if manifest.get("artifact_size_bytes") is not None:
                        verified = verified and manifest.get("artifact_size_bytes") == actual_size
                summaries.append({
                    "manifest": manifest_info.filename,
                    "artifact": artifact_name if isinstance(artifact_name, str) else None,
                    "bundle_identifier": manifest.get("bundle_identifier"),
                    "build_target": manifest.get("build_target"),
                    "code_signing": manifest.get("code_signing"),
                    "artifact_size_bytes": actual_size if actual_size is not None else manifest.get("artifact_size_bytes"),
                    "sha256": actual_hash if actual_hash else manifest.get("sha256"),
                    "checksum_verified": verified,
                    "installable_on_physical_devices": manifest.get("installable_on_physical_devices"),
                })
                if matched is None:
                    warnings.append(f"Manifest artifact file was not found in ZIP: {manifest_info.filename}")
                elif verified is False:
                    warnings.append(f"Artifact checksum/size does not match manifest: {manifest_info.filename}")
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        return {"metadata": [], "warnings": [f"Could not inspect artifact ZIP: {exc}"]}
    return {"metadata": summaries, "warnings": warnings}
