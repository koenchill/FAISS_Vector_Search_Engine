"""Phase 18 checkpoint: latency/QPS benchmark against a SearchEngine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.benchmark import run_benchmark
from app.engine import SearchEngine, load_corpus


DEFAULT_QUERIES = [
    "lost baggage and delayed flight",
    "great movie fight scene",
    "laptop battery service",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--persist", action="store_true")
    args = parser.parse_args()
    engine = SearchEngine(corpus=load_corpus(), persist=args.persist)
    records = run_benchmark(engine, DEFAULT_QUERIES)
    print(json.dumps(records, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
