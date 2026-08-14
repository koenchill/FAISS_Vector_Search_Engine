import time

from .engine import SearchEngine


def run_benchmark(
    engine: SearchEngine,
    queries: list[str],
    top_k: int = 3,
    warmup: int = 1,
    runs: int = 3,
) -> list[dict]:
    if not queries:
        raise ValueError("queries must not be empty")

    records = []
    for index_name in engine.indexes:
        for _ in range(warmup):
            for query in queries:
                engine.search(query, index_name=index_name, top_k=top_k)

        elapsed = []
        for _ in range(runs):
            started = time.perf_counter()
            for query in queries:
                engine.search(query, index_name=index_name, top_k=top_k)
            elapsed.append(time.perf_counter() - started)

        average = sum(elapsed) / len(elapsed)
        records.append(
            {
                "index_name": index_name,
                "queries": len(queries),
                "runs": runs,
                "avg_latency_ms_per_query": round((average / len(queries)) * 1000, 4),
                "qps": round(len(queries) / average, 2) if average else 0,
            }
        )
    return records
