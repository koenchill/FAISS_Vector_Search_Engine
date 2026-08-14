import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import INDEX_DIR, MAX_CPU_THREADS, PERSIST_INDEXES
from .engine import SearchEngine
from .schemas import HealthResponse, MetaResponse, SearchRequest, SearchResponse

engine: SearchEngine | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global engine
    owned = engine is None
    if owned:
        engine = SearchEngine(index_dir=INDEX_DIR, persist=PERSIST_INDEXES)
    yield
    if owned:
        engine = None


app = FastAPI(
    title="FAISS Semantic Search API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _engine() -> SearchEngine:
    if engine is None:
        raise HTTPException(status_code=503, detail="Search engine is not ready")
    return engine


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    current = _engine()
    return HealthResponse(
        status="healthy",
        indexed_vectors=int(current.indexes["flat"].ntotal),
        dimensions=current.dimensions,
        indexes=list(current.indexes),
        index_source="disk" if current.loaded_from_disk else "memory",
    )


@app.get("/meta", response_model=MetaResponse)
def meta() -> MetaResponse:
    current = _engine()
    return MetaResponse(
        categories=current.categories(),
        max_threads=MAX_CPU_THREADS,
        indexed_vectors=int(current.indexes["flat"].ntotal),
        dimensions=current.dimensions,
        default_index=current.default_index,
        indexes=list(current.indexes),
    )


@app.post("/search", response_model=SearchResponse)
def search(req: SearchRequest) -> SearchResponse:
    current = _engine()
    started = time.perf_counter()
    try:
        results = current.search(
            query=req.query,
            category=req.category,
            min_rating=req.min_rating,
            min_year=req.min_year,
            top_k=req.top_k,
            num_threads=req.num_threads,
            index_name=req.index_name,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return SearchResponse(
        query=req.query,
        latency_ms=round((time.perf_counter() - started) * 1000, 2),
        results_count=len(results),
        index_name=req.index_name,
        results=results.to_dict(orient="records"),
    )
