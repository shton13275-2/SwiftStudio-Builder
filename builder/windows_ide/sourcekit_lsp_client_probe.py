"""Exercise the production SourceKitLSPClient against the installed Windows server."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

try:
    from .sourcekit_lsp_client import SourceKitLSPClient
    from .swift_completion import detect_sourcekit_lsp
except ImportError:
    from sourcekit_lsp_client import SourceKitLSPClient
    from swift_completion import detect_sourcekit_lsp


def run_probe():
    executable = detect_sourcekit_lsp()
    if not executable:
        raise RuntimeError("SourceKit-LSP executable was not found")

    source = "import Foundation\nlet candidate = Str\n"
    line_text = "let candidate = Str"
    report = {
        "schema_version": 1,
        "client": "SourceKitLSPClient",
        "executable": executable,
        "completion_requests": [],
    }

    with TemporaryDirectory(prefix="swiftstudio-lsp-client-") as temporary:
        workspace = Path(temporary)
        source_path = workspace / "CompletionProbe.swift"
        source_path.write_text(source, encoding="utf-8")
        client = SourceKitLSPClient(executable, request_timeout=30.0)
        try:
            client.start(workspace)
            uri = client.open_document(source_path, source)
            for index in range(3):
                items = client.completion(uri, 1, len(line_text), timeout=30.0)
                if not items:
                    raise RuntimeError(f"Completion request {index + 1} returned no candidates")
                report["completion_requests"].append({
                    "request": index + 1,
                    "candidate_count": len(items),
                    "sample_labels": [item["label"] for item in items[:5]],
                })
            report["result"] = "success"
        finally:
            client.stop()
            report["metrics"] = client.metrics.snapshot()

    Path("sourcekit-lsp-client-metrics.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main():
    report = run_probe()
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"SourceKit-LSP client probe failed: {exc}", file=sys.stderr)
        raise
