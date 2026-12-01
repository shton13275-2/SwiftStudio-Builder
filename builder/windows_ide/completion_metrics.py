"""Bounded completion timing metrics for performance and stability diagnostics."""
from collections import defaultdict, deque
import math
import threading
import time


class CompletionMetrics:
    """Thread-safe, bounded per-stage latency samples (milliseconds)."""

    def __init__(self, max_samples=500, clock=time.perf_counter):
        self.max_samples = max(1, int(max_samples))
        self._clock = clock
        self._samples = defaultdict(lambda: deque(maxlen=self.max_samples))
        self._lock = threading.Lock()

    def record(self, stage, elapsed_ms):
        name = str(stage).strip()
        value = float(elapsed_ms)
        if not name or not math.isfinite(value) or value < 0:
            raise ValueError("stage must be non-empty and elapsed_ms must be finite and non-negative")
        with self._lock:
            self._samples[name].append(value)

    def measure(self, stage):
        return _Measurement(self, stage, self._clock)

    def snapshot(self):
        with self._lock:
            samples = {name: list(values) for name, values in self._samples.items()}
        result = {}
        for name, values in sorted(samples.items()):
            ordered = sorted(values)
            if not ordered:
                continue
            p95_index = max(0, math.ceil(len(ordered) * 0.95) - 1)
            middle = len(ordered) // 2
            median = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
            result[name] = {
                "count": len(ordered),
                "median_ms": round(median, 3),
                "p95_ms": round(ordered[p95_index], 3),
                "min_ms": round(ordered[0], 3),
                "max_ms": round(ordered[-1], 3),
            }
        return {"schema_version": 1, "unit": "ms", "stages": result}

    def reset(self):
        with self._lock:
            self._samples.clear()


class _Measurement:
    def __init__(self, metrics, stage, clock):
        self.metrics = metrics
        self.stage = stage
        self.clock = clock
        self.started = None

    def __enter__(self):
        self.started = self.clock()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.started is not None:
            self.metrics.record(self.stage, (self.clock() - self.started) * 1000)
        return False


class CompletionRequestGate:
    """Generation gate that prevents stale asynchronous completion results."""

    def __init__(self):
        self._generation = 0
        self._lock = threading.Lock()

    def begin(self):
        with self._lock:
            self._generation += 1
            return self._generation

    def cancel(self):
        with self._lock:
            self._generation += 1
            return self._generation

    def is_current(self, generation):
        with self._lock:
            return generation == self._generation
