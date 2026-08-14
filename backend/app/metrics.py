from collections import defaultdict
from threading import Lock


class SearchMetrics:
    def __init__(self) -> None:
        self._lock = Lock()
        self.search_total = 0
        self.search_errors = 0
        self.search_latency_ms_sum = 0.0
        self.by_index: dict[str, int] = defaultdict(int)

    def observe(self, index_name: str, latency_ms: float, ok: bool) -> None:
        with self._lock:
            self.search_total += 1
            self.search_latency_ms_sum += latency_ms
            self.by_index[index_name] += 1
            if not ok:
                self.search_errors += 1

    def render(self) -> str:
        with self._lock:
            lines = [
                "# HELP faiss_search_requests_total Total search requests",
                "# TYPE faiss_search_requests_total counter",
                f"faiss_search_requests_total {self.search_total}",
                "# HELP faiss_search_errors_total Failed search requests",
                "# TYPE faiss_search_errors_total counter",
                f"faiss_search_errors_total {self.search_errors}",
                "# HELP faiss_search_latency_ms_sum Search latency milliseconds",
                "# TYPE faiss_search_latency_ms_sum counter",
                f"faiss_search_latency_ms_sum {self.search_latency_ms_sum:.4f}",
                "# HELP faiss_search_requests_by_index_total Search requests by index",
                "# TYPE faiss_search_requests_by_index_total counter",
            ]
            for name, count in sorted(self.by_index.items()):
                lines.append(f'faiss_search_requests_by_index_total{{index="{name}"}} {count}')
            return "\n".join(lines) + "\n"


metrics = SearchMetrics()
