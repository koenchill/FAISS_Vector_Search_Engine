def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert body["indexed_vectors"] == 8
    assert body["dimensions"] == 10
    assert "flat" in body["indexes"]
    assert body["index_source"] == "memory"


def test_meta(client):
    response = client.get("/meta")
    assert response.status_code == 200
    body = response.json()
    assert body["categories"][0] == "All"
    assert {"Entertainment", "Food", "Travel"}.issubset(set(body["categories"]))
    assert body["default_index"] == "flat"


def test_search_travel_query(client):
    response = client.post(
        "/search",
        json={
            "query": "lost baggage and delayed flight",
            "category": "Travel",
            "top_k": 3,
            "index_name": "flat",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["results_count"] >= 1
    assert body["index_name"] == "flat"
    assert all(row["Category"] == "Travel" for row in body["results"])


def test_search_unknown_index_is_400(client):
    response = client.post(
        "/search",
        json={"query": "baggage", "index_name": "missing"},
    )
    assert response.status_code == 400


def test_search_invalid_rating_is_422(client):
    response = client.post(
        "/search",
        json={"query": "baggage", "min_rating": 0},
    )
    assert response.status_code == 422
