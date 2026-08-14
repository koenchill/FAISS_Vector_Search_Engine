import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.engine import SearchEngine, load_corpus
from app.main import app
from app.metrics import metrics
import app.main as main


class KeywordEncoder:
    """Deterministic bag-of-words encoder so tests do not download MiniLM."""

    vocab = [
        "movie",
        "fight",
        "baggage",
        "flight",
        "hotel",
        "food",
        "restaurant",
        "airline",
        "cinematic",
        "service",
        "laptop",
        "battery",
        "coffee",
        "beach",
        "resort",
        "refund",
    ]

    def encode(self, texts: list[str], show_progress_bar: bool = False) -> np.ndarray:
        matrix = np.zeros((len(texts), len(self.vocab)), dtype=np.float32)
        for row, text in enumerate(texts):
            tokens = set(text.lower().replace(",", "").replace(".", "").split())
            for col, word in enumerate(self.vocab):
                if word in tokens:
                    matrix[row, col] = 1.0
            if matrix[row].sum() == 0:
                matrix[row, 0] = 0.05
        return matrix


@pytest.fixture
def corpus() -> pd.DataFrame:
    return load_corpus()


@pytest.fixture
def engine(corpus: pd.DataFrame) -> SearchEngine:
    return SearchEngine(
        corpus=corpus,
        encoder=KeywordEncoder(),
        persist=False,
        encoder_id="keyword-v1",
    )


@pytest.fixture
def client(engine: SearchEngine):
    main.engine = engine
    metrics.search_total = 0
    metrics.search_errors = 0
    metrics.search_latency_ms_sum = 0.0
    metrics.by_index.clear()
    with TestClient(app) as test_client:
        yield test_client
    main.engine = None
