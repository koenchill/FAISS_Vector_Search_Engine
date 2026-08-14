from app.benchmark import run_benchmark


def test_list_corpus(client, engine):
    response = client.get("/corpus")
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == len(engine.corpus)
    assert body["documents"][0]["doc_id"] == 0


def test_reindex_rebuilds_in_memory(client, engine):
    before = engine.indexes["flat"].ntotal
    response = client.post("/reindex")
    assert response.status_code == 200
    body = response.json()
    assert body["indexed_vectors"] == before
    assert body["index_source"] == "memory"


def test_benchmark_returns_per_index_stats(engine):
    records = run_benchmark(engine, ["lost baggage", "great movie"], runs=2, warmup=1)
    names = {row["index_name"] for row in records}
    assert "flat" in names
    assert all(row["queries"] == 2 for row in records)
    assert all(row["avg_latency_ms_per_query"] >= 0 for row in records)
