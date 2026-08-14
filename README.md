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

## Activity checklist

- [x] Review notebook and split UI from search API
- [x] Create `backend/` FastAPI service with FAISS retrieval
- [x] Create `frontend/` static UI + Gradio client
- [x] Add `nginx/` reverse proxy linking `/`, `/ui/`, and `/api/`
- [x] Add `docker-compose.yml` golden path
- [x] Commit and push the layout to `dev`
- [ ] Extract Helm/Terraform/Kyverno cells from the notebook into `infra/`
- [ ] Replace the 8-document demo corpus with a real dataset
- [ ] Persist FAISS indexes instead of rebuilding on every start

## License

MIT. See [LICENSE](LICENSE).
