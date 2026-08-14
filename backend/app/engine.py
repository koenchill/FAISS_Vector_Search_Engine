import json

import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from .config import (
    CORPUS_PATH,
    DEFAULT_INDEX,
    MAX_CPU_THREADS,
    MODEL_NAME,
    RESULT_COLUMNS,
)


class SearchEngine:
    def __init__(self, model_name: str = MODEL_NAME) -> None:
        self.corpus = pd.DataFrame(json.loads(CORPUS_PATH.read_text(encoding="utf-8")))
        self.encoder = SentenceTransformer(model_name)
        embeddings = self.encoder.encode(
            self.corpus["text"].tolist(),
            show_progress_bar=False,
        ).astype(np.float32)
        faiss.normalize_L2(embeddings)
        self.embeddings = embeddings
        self.dimensions = int(embeddings.shape[1])
        self.indexes = self._build_indexes(embeddings)
        self.default_index = DEFAULT_INDEX if DEFAULT_INDEX in self.indexes else "flat"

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

    def categories(self) -> list[str]:
        return ["All"] + sorted(self.corpus["category"].unique().tolist())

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

        query_vec = self.encoder.encode([query], show_progress_bar=False).astype(np.float32)
        faiss.normalize_L2(query_vec)

        params = faiss.SearchParameters()
        params.sel = faiss.IDSelectorArray(matching_ids)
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
