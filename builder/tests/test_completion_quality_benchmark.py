"""Deterministic, synthetic quality benchmark for LSP completion mapping/ranking.

This suite gates correctness on fixture metrics. Timing is informational only because
CI runners are shared and environment-dependent; no latency threshold is asserted.
"""
import time
import unittest

from builder.windows_ide.async_lsp_completion import AsyncLSPCompletion


CASES = (
    {
        "name": "exact_prefix_function",
        "prefix": "load",
        "raw": [
            {"label": "loadProfile", "insertText": "loadProfile()"},
            {"label": "reloadProfile", "insertText": "reloadProfile()"},
            {"label": "LoadProfile", "insertText": "LoadProfile()"},
            {"label": "loadingState"},
        ],
        "expected_top": "loadProfile",
        "expected_insert": "loadProfile()",
    },
    {
        "name": "case_insensitive_prefix",
        "prefix": "view",
        "raw": [
            {"label": "ViewModel", "insertText": "ViewModel"},
            {"label": "viewDidLoad", "insertText": "viewDidLoad()"},
            {"label": "PreviewView", "insertText": "PreviewView"},
        ],
        "expected_top": "viewDidLoad",
        "expected_insert": "viewDidLoad()",
    },
    {
        "name": "substring_fallback",
        "prefix": "path",
        "raw": [
            {"label": "filePath", "insertText": "filePath"},
            {"label": "PathView", "insertText": "PathView"},
            {"label": "other"},
        ],
        "expected_top": "PathView",
        "expected_insert": "PathView",
    },
    {
        "name": "dedupe_and_insert_fallback",
        "prefix": "app",
        "raw": [
            {"label": "Apple", "textEdit": {"newText": "Apple", "range": {}}},
            {"label": "apple", "insertText": "duplicate"},
            {"label": "AppStorage", "insertText": ""},
        ],
        "expected_top": "Apple",
        "expected_insert": "Apple",
    },
    {
        "name": "snippet_default_text",
        "prefix": "make",
        "raw": [
            {"label": "makeThing", "insertText": "make ${1:Thing}($0)", "insertTextFormat": 2},
            {"label": "makeOther"},
        ],
        "expected_top": "makeThing",
        "expected_insert": "make Thing()",
    },
)


class CompletionQualityBenchmark(unittest.TestCase):
    def test_fixture_quality_metrics_gate(self):
        expected_top_hits = 0
        expected_in_top5_hits = 0
        insertions_correct = 0
        total_duplicates_removed = 0
        total_raw = 0
        for case in CASES:
            total_raw += len(case["raw"])
            mapped = AsyncLSPCompletion.map_candidates(case["raw"])
            total_duplicates_removed += len(case["raw"]) - len(mapped)
            ranked = AsyncLSPCompletion.rank_candidates(mapped, case["prefix"])
            labels = [item.label for item in ranked]
            self.assertEqual(labels[0], case["expected_top"], case["name"])
            expected_top_hits += int(labels[0] == case["expected_top"])
            expected_in_top5_hits += int(case["expected_top"] in labels[:5])
            chosen = next(item for item in ranked if item.label == case["expected_top"])
            self.assertEqual(chosen.insert_text, case["expected_insert"], case["name"])
            insertions_correct += 1
            self.assertEqual(len({label.casefold() for label in labels}), len(labels), case["name"])

        case_count = len(CASES)
        self.assertEqual(expected_top_hits, case_count)
        self.assertEqual(expected_in_top5_hits, case_count)
        self.assertEqual(insertions_correct, case_count)
        # Fixtures contain two deliberate duplicate entries; both must be removed.
        self.assertEqual(total_duplicates_removed, 2)
        self.assertGreater(total_raw, 0)

    def test_processing_latency_report_only(self):
        iterations = 1000
        start = time.perf_counter()
        for _ in range(iterations):
            for case in CASES:
                mapped = AsyncLSPCompletion.map_candidates(case["raw"])
                AsyncLSPCompletion.rank_candidates(mapped, case["prefix"])
        elapsed_ms = (time.perf_counter() - start) * 1000
        per_iteration_ms = elapsed_ms / iterations
        print(
            f"Completion benchmark (synthetic fixtures): {len(CASES)} cases, "
            f"{iterations} iterations, {elapsed_ms:.2f} ms total, "
            f"{per_iteration_ms:.4f} ms/iteration; timing is report-only."
        )
        self.assertGreaterEqual(elapsed_ms, 0)

