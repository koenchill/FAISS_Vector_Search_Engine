from pathlib import Path

from app.engine import SearchEngine
from tests.conftest import KeywordEncoder


def _make_engine(corpus, tmp_path: Path, persist: bool) -> SearchEngine:
    return SearchEngine(
        corpus=corpus,
        encoder=KeywordEncoder(),
        index_dir=tmp_path,
        persist=persist,
        encoder_id="keyword-v1",
    )


def test_persisted_index_reloads_without_rebuild(corpus, tmp_path: Path):
    original = _make_engine(corpus, tmp_path, persist=True)
    assert original.loaded_from_disk is False
    assert (tmp_path / "flat.faiss").exists()
    first = original.search("lost baggage and delayed flight", category="Travel", top_k=1)

    reloaded = _make_engine(corpus, tmp_path, persist=True)
    assert reloaded.loaded_from_disk is True
    assert reloaded.embeddings is None
    second = reloaded.search("lost baggage and delayed flight", category="Travel", top_k=1)

    assert first.iloc[0]["Text"] == second.iloc[0]["Text"]
    assert int(original.indexes["flat"].ntotal) == int(reloaded.indexes["flat"].ntotal)


def test_fingerprint_mismatch_rebuilds(corpus, tmp_path: Path):
    _make_engine(corpus, tmp_path, persist=True)
    changed = corpus.copy()
    changed.loc[0, "text"] = "Completely different wording about alpine hiking"
    rebuilt = SearchEngine(
        corpus=changed,
        encoder=KeywordEncoder(),
        index_dir=tmp_path,
        persist=True,
        encoder_id="keyword-v1",
    )
    assert rebuilt.loaded_from_disk is False
