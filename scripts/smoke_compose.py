"""Phase 3 checkpoint: hit nginx, API health, and a Travel search."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("SMOKE_BASE", "http://localhost:8080").rstrip("/")
ATTEMPTS = int(os.environ.get("SMOKE_ATTEMPTS", "60"))
DELAY_SEC = float(os.environ.get("SMOKE_DELAY_SEC", "5"))


def _request(method: str, path: str, payload: dict | None = None) -> tuple[int, bytes]:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.status, response.read()


def wait_for(path: str) -> None:
    last_error = "unreachable"
    for _ in range(ATTEMPTS):
        try:
            status, _ = _request("GET", path)
            if status == 200:
                print(f"ok {path}")
                return
            last_error = f"status {status}"
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = str(exc)
        time.sleep(DELAY_SEC)
    raise SystemExit(f"timeout waiting for {BASE}{path}: {last_error}")


def main() -> int:
    wait_for("/nginx-health")
    wait_for("/api/health")

    status, body = _request("GET", "/")
    if status != 200 or b"Vector Search Engine" not in body:
        raise SystemExit("static UI did not load through nginx")
    print("ok /")

    status, body = _request(
        "POST",
        "/api/search",
        {
            "query": "lost baggage and delayed flight",
            "category": "Travel",
            "top_k": 3,
            "index_name": "flat",
        },
    )
    payload = json.loads(body.decode("utf-8"))
    if status != 200 or payload.get("results_count", 0) < 1:
        raise SystemExit(f"search failed: {payload}")
    if any(row.get("Category") != "Travel" for row in payload.get("results", [])):
        raise SystemExit(f"expected Travel results, got {payload}")
    print(f"ok /api/search ({payload['results_count']} travel hits)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
