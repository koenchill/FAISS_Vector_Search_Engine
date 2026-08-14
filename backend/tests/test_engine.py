import pandas as pd
import pytest

from app.config import RESULT_COLUMNS
from app.engine import SearchEngine


def test_flat_search_ranks_travel_docs_for_baggage_query(engine: SearchEngine):
    results = engine.search("lost baggage and delayed flight", category="Travel", top_k=3)
    assert list(results.columns) == RESULT_COLUMNS
    assert len(results) >= 2
    assert set(results["Category"]) == {"Travel"}
    top_text = results.iloc[0]["Text"].lower()
    assert "baggage" in top_text or "flight" in top_text or "airline" in top_text


def test_category_filter_excludes_other_domains(engine: SearchEngine):
    results = engine.search("great movie", category="Food", top_k=5)
    assert results.empty or set(results["Category"]) == {"Food"}


def test_rating_filter_drops_low_scores(engine: SearchEngine):
    high = engine.search("baggage flight", category="Travel", min_rating=4.0, top_k=5)
    assert not high.empty
    assert (high["Rating"] >= 4.0).all()
    results = engine.search("baggage flight", category="Travel", min_rating=1.0, top_k=5)
    assert not results.empty
    assert (results["Rating"] >= 1.0).all()


def test_year_filter_keeps_recent_docs(engine: SearchEngine):
    results = engine.search("baggage flight", category="Travel", min_year=2024, top_k=5)
    assert not results.empty
    assert (results["Year"] >= 2024).all()


def test_unknown_index_raises(engine: SearchEngine):
    with pytest.raises(ValueError, match="Unknown index"):
        engine.search("baggage", index_name="does-not-exist")


def test_empty_metadata_match_returns_typed_frame(engine: SearchEngine):
    results = engine.search("baggage", category="Travel", min_rating=5.0, min_year=2026)
    assert isinstance(results, pd.DataFrame)
    assert results.empty
    assert list(results.columns) == RESULT_COLUMNS


def test_ivf_index_returns_results(engine: SearchEngine):
    results = engine.search("lost baggage", index_name="ivf", top_k=2)
    assert not results.empty


def test_tech_query_stays_in_tech(engine: SearchEngine):
    results = engine.search("laptop battery service", category="Tech", top_k=3)
    assert not results.empty
    assert set(results["Category"]) == {"Tech"}
