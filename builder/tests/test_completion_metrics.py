import unittest

from builder.windows_ide.completion_metrics import CompletionMetrics, CompletionRequestGate


class CompletionMetricsTests(unittest.TestCase):
    def test_snapshot_reports_median_and_nearest_rank_p95(self):
        metrics = CompletionMetrics(max_samples=10)
        for value in (1, 2, 3, 4, 100):
            metrics.record("lsp", value)
        stage = metrics.snapshot()["stages"]["lsp"]
        self.assertEqual(stage["count"], 5)
        self.assertEqual(stage["median_ms"], 3.0)
        self.assertEqual(stage["p95_ms"], 100.0)
        self.assertEqual(stage["min_ms"], 1.0)
        self.assertEqual(stage["max_ms"], 100.0)

    def test_samples_are_bounded(self):
        metrics = CompletionMetrics(max_samples=2)
        for value in (1, 2, 3):
            metrics.record("ui", value)
        stage = metrics.snapshot()["stages"]["ui"]
        self.assertEqual(stage["count"], 2)
        self.assertEqual(stage["median_ms"], 2.5)

    def test_measure_records_elapsed_milliseconds(self):
        ticks = iter((1.0, 1.025))
        metrics = CompletionMetrics(clock=lambda: next(ticks))
        with metrics.measure("ranking"):
            pass
        self.assertEqual(metrics.snapshot()["stages"]["ranking"]["median_ms"], 25.0)

    def test_rejects_invalid_samples(self):
        metrics = CompletionMetrics()
        for value in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                metrics.record("lsp", value)

    def test_request_gate_discards_stale_generations(self):
        gate = CompletionRequestGate()
        first = gate.begin()
        second = gate.begin()
        self.assertFalse(gate.is_current(first))
        self.assertTrue(gate.is_current(second))
        gate.cancel()
        self.assertFalse(gate.is_current(second))


if __name__ == "__main__":
    unittest.main()
