import hashlib
import json
from pathlib import Path
from typing import Any, Protocol

import faiss
import numpy as np
import pandas as pd

from .config import (
    CORPUS_PATH,
    DEFAULT_INDEX,
    INDEX_DIR,
    MAX_CPU_THREADS,
    MODEL_NAME,
    RESULT_COLUMNS,
)


class Encoder(Protocol):
    def encode(self, texts: list[str], show_progress_bar: bool = False) -> Any: ...


def load_corpus(path=CORPUS_PATH) -> pd.DataFrame:
    return pd.DataFrame(json.loads(path.read_text(encoding="utf-8")))


def load_default_encoder(model_name: str = MODEL_NAME) -> Encoder:
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


def corpus_fingerprint(corpus: pd.DataFrame, encoder_id: str) -> str:
    payload = json.dumps(
        {"encoder": encoder_id, "docs": corpus.to_dict(orient="records")},
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class SearchEngine:
    def __init__(
        self,
        corpus: pd.DataFrame | None = None,
        encoder: Encoder | None = None,
        model_name: str = MODEL_NAME,
        index_dir: Path | None = None,
        persist: bool = False,
        encoder_id: str | None = None,
    ) -> None:
        self.corpus = corpus if corpus is not None else load_corpus()
        self.encoder = encoder or load_default_encoder(model_name)
        self.encoder_id = encoder_id or model_name
        self.index_dir = Path(index_dir) if index_dir is not None else INDEX_DIR
        self.persist = persist
        self.loaded_from_disk = False
        self.embeddings: np.ndarray | None = None
        fingerprint = corpus_fingerprint(self.corpus, self.encoder_id)

        if self._try_load(fingerprint):
            self.loaded_from_disk = True
        else:
            embeddings = np.asarray(
                self.encoder.encode(self.corpus["text"].tolist(), show_progress_bar=False),
                dtype=np.float32,
            )
            faiss.normalize_L2(embeddings)
            self.embeddings = embeddings
            self.dimensions = int(embeddings.shape[1])
            self.indexes = self._build_indexes(embeddings)
            if self.persist:
                self.save(self.index_dir, fingerprint)

        self.default_index = DEFAULT_INDEX if DEFAULT_INDEX in self.indexes else "flat"

    def documents(self) -> list[dict]:
        return self.corpus.to_dict(orient="records")

    def rebuild(self) -> int:
        embeddings = np.asarray(
            self.encoder.encode(self.corpus["text"].tolist(), show_progress_bar=False),
            dtype=np.float32,
        )
        faiss.normalize_L2(embeddings)
        self.embeddings = embeddings
        self.dimensions = int(embeddings.shape[1])
        self.indexes = self._build_indexes(embeddings)
        self.loaded_from_disk = False
        if self.persist:
            self.save(self.index_dir, corpus_fingerprint(self.corpus, self.encoder_id))
        return int(self.indexes["flat"].ntotal)

    def _build_indexes(self, embeddings: np.ndarray) -> dict[str, faiss.IndexIDMap]:
        doc_ids = self.corpus["doc_id"].values.astype(np.int64)
        dim = embeddings.shape[1]
        n_docs = embeddings.shape[0]

        flat_base = faiss.IndexFlatIP(dim)
        index_flat = faiss.IndexIDMap(flat_base)
        index_flat.add_with_ids(embeddings, doc_ids)

        nlist = max(1, min(2, n_docs))
        quantizer = faiss.IndexFlatIP(dim)
        ivf_base = faiss.IndexIVFFlat(quantizer, dim, nlist, faiss.METRIC_INNER_PRODUCT)
        index_ivf = faiss.IndexIDMap(ivf_base)
        index_ivf.train(embeddings)
        index_ivf.add_with_ids(embeddings, doc_ids)
        ivf_base.nprobe = nlist

        indexes: dict[str, faiss.IndexIDMap] = {
            "flat": index_flat,
            "ivf": index_ivf,
        }

        try:
            pq_m = 48
            hnsw_base = faiss.IndexHNSWPQ(dim, pq_m, 16, 8, faiss.METRIC_INNER_PRODUCT)
            index_hnsw = faiss.IndexIDMap(hnsw_base)
            index_hnsw.train(embeddings)
            index_hnsw.add_with_ids(embeddings, doc_ids)
            hnsw_base.hnsw.efSearch = 32
            indexes["hnsw_pq"] = index_hnsw
        except Exception:
            # Tiny demo corpora can fail PQ training; exact/IVF search still works.
            pass

        return indexes

    def save(self, index_dir: Path, fingerprint: str) -> None:
        index_dir.mkdir(parents=True, exist_ok=True)
        for name, index in self.indexes.items():
            faiss.write_index(index, str(index_dir / f"{name}.faiss"))
        meta = {
            "fingerprint": fingerprint,
            "indexes": list(self.indexes),
            "dimensions": self.dimensions,
            "encoder_id": self.encoder_id,
        }
        (index_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    def _try_load(self, fingerprint: str) -> bool:
        meta_path = self.index_dir / "meta.json"
        if not meta_path.exists():
            return False
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("fingerprint") != fingerprint:
            return False
        loaded = {}
        for name in meta.get("indexes", []):
            index_path = self.index_dir / f"{name}.faiss"
            if not index_path.exists():
                return False
            loaded[name] = faiss.read_index(str(index_path))
        if not loaded:
            return False
        self.indexes = loaded
        self.dimensions = int(meta["dimensions"])
        return True

    def categories(self) -> list[str]:
        return ["All"] + sorted(self.corpus["category"].unique().tolist())

    @staticmethod
    def _search_params(index: faiss.Index, id_selector: faiss.IDSelector) -> faiss.SearchParameters:
        inner = getattr(index, "index", index)
        try:
            inner = faiss.downcast_index(inner)
        except Exception:
            pass
        if isinstance(inner, faiss.IndexIVF) or hasattr(inner, "nprobe"):
            params = faiss.SearchParametersIVF()
            params.sel = id_selector
            params.nprobe = getattr(inner, "nprobe", 1)
            return params
        params = faiss.SearchParameters()
        params.sel = id_selector
        return params

    def search(
        self,
        query: str,
        category: str = "All",
        min_rating: float = 1.0,
        min_year: int = 2020,
        top_k: int = 3,
        num_threads: int | None = None,
        index_name: str | None = None,
    ) -> pd.DataFrame:
        faiss.omp_set_num_threads(num_threads or MAX_CPU_THREADS)
        selected = index_name or self.default_index
        if selected not in self.indexes:
            raise ValueError(f"Unknown index '{selected}'. Choose from {list(self.indexes)}")

        mask = np.ones(len(self.corpus), dtype=bool)
        if category and category.lower() != "all":
            mask &= self.corpus["category"].str.lower() == category.lower()
        mask &= self.corpus["rating"] >= min_rating
        mask &= self.corpus["year"] >= min_year

        matching_ids = self.corpus.loc[mask, "doc_id"].values.astype(np.int64)
        if len(matching_ids) == 0:
            return pd.DataFrame(columns=RESULT_COLUMNS)

        query_vec = np.asarray(
            self.encoder.encode([query], show_progress_bar=False),
            dtype=np.float32,
        )
        faiss.normalize_L2(query_vec)

        id_selector = faiss.IDSelectorArray(matching_ids)
        params = self._search_params(self.indexes[selected], id_selector)
        fetch_k = min(int(top_k), len(matching_ids))
        distances, indices = self.indexes[selected].search(query_vec, fetch_k, params=params)

        rows = []
        for rank, (score, doc_id) in enumerate(zip(distances[0], indices[0]), start=1):
            if doc_id == -1:
                continue
            row = self.corpus[self.corpus["doc_id"] == doc_id].iloc[0]
            rows.append(
                {
                    "Rank": rank,
                    "Similarity Score": f"{float(score):.4f}",
                    "Category": row["category"],
                    "Rating": row["rating"],
                    "Year": int(row["year"]),
                    "Text": row["text"],
                }
            )
        return pd.DataFrame(rows, columns=RESULT_COLUMNS)
