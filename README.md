# FAISS Vector Search Engine

Semantic search over a small review corpus. The browser hits nginx; nginx serves the frontend and proxies `/api` to FastAPI + FAISS.

```text
Browser
   │
   ▼
nginx :8080
   ├── /        → frontend/public  (static UI)
   ├── /ui/     → frontend Gradio
   └── /api/    → backend FastAPI :8000
                    └── SentenceTransformer + FAISS indexes
```

## Golden-path layout

```text
backend/                 FastAPI search service
  app/main.py            /health /meta /search
  app/engine.py          embeddings, FAISS indexes, metadata filters
  app/data/corpus.json   demo documents
  Dockerfile
frontend/                UIs that call the API
  public/                static site served by nginx
  app.py                 Gradio client
  Dockerfile
nginx/nginx.conf         reverse proxy
notebooks/               original Colab notebook
docker-compose.yml       local golden path
```

## Run with Docker (recommended)

```bash
docker compose up --build
```

Then open:

- http://localhost:8080 — static search UI
- http://localhost:8080/ui/ — Gradio UI
- http://localhost:8080/api/health — API health
- http://localhost:8080/api/docs — OpenAPI docs

First backend start downloads `all-MiniLM-L6-v2` during the image build.

Smoke test after the stack is up:

```bash
python scripts/smoke_compose.py
```

## Run locally without Docker

Terminal 1:

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Terminal 2 (Gradio):

```bash
cd frontend
pip install -r requirements.txt
set BACKEND_URL=http://localhost:8000
python app.py
```

The static UI expects `/api` on the same origin, so use nginx or Docker for that path.

## Tests (Phase 1 checkpoint)

```bash
py -3.11 -m venv .venv
.\.venv\Scripts\pip install faiss-cpu fastapi pydantic pandas numpy pytest httpx
.\.venv\Scripts\python -m pytest
```

Phased plan: [docs/PHASED_IMPLEMENTATION.md](docs/PHASED_IMPLEMENTATION.md)

## Activity checklist

- [x] Review notebook and split UI from search API
- [x] Create `backend/` FastAPI service with FAISS retrieval
- [x] Create `frontend/` static UI + Gradio client
- [x] Add `nginx/` reverse proxy linking `/`, `/ui/`, and `/api/`
- [x] Add `docker-compose.yml` golden path
- [x] Commit and push the layout to `dev`
- [x] Phase 1: injectable engine + pytest checkpoints
- [x] Phase 2: persist FAISS indexes
- [x] Phase 3: Docker compose smoke test
- [x] Phase 4: CI workflow
- [x] Phase 5: Helm chart for the same topology
- [x] Phase 6: Kyverno, Falco, monitoring manifests
- [x] Phase 7: Terraform scaffold and scan workflows
- [x] Phase 8: search API Prometheus metrics
- [x] Phase 9: Helm PVC and ServiceMonitor
- [x] Phase 10: Trivy scan and CPU torch pin
- [x] Phase 11: expanded review corpus
- [x] Phase 12: nginx rate limit and query validation
- [x] Phase 13: Crossplane scaffold and provenance workflow
- [x] Phase 14: Helm NetworkPolicy, HPA, and securityContext
- [x] Phase 15: FAISS search Prometheus/Grafana
- [x] Phase 16: corpus list and reindex API
- [x] Phase 17: Terraform remote state and Karpenter NodePool
- [x] Phase 18: benchmark CLI
- [x] Phase 19: structured search logs and Slack alert script

## License

MIT. See [LICENSE](LICENSE).
