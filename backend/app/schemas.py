from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .config import MAX_CPU_THREADS


class SearchRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "lost baggage and delayed flight",
                "category": "Travel",
                "min_rating": 1.0,
                "min_year": 2020,
                "top_k": 3,
                "index_name": "flat",
            }
        }
    )

    query: str = Field(..., min_length=1)
    category: str = "All"
    min_rating: float = Field(1.0, ge=1.0, le=5.0)
    min_year: int = Field(2020, ge=2000, le=2100)
    top_k: int = Field(3, ge=1, le=10)
    num_threads: int | None = Field(default=None, ge=1, le=MAX_CPU_THREADS)
    index_name: str = "flat"

    @field_validator("query")
    @classmethod
    def query_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("query must not be empty")
        return cleaned


class SearchResponse(BaseModel):
    query: str
    latency_ms: float
    results_count: int
    index_name: str
    results: list[dict[str, Any]]


class HealthResponse(BaseModel):
    status: str
    indexed_vectors: int
    dimensions: int
    indexes: list[str]
    index_source: str


class MetaResponse(BaseModel):
    categories: list[str]
    max_threads: int
    indexed_vectors: int
    dimensions: int
    default_index: str
    indexes: list[str]


class CorpusResponse(BaseModel):
    count: int
    documents: list[dict[str, Any]]


class ReindexResponse(BaseModel):
    indexed_vectors: int
    index_source: str
