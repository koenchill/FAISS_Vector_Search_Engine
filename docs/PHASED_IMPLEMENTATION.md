# Phased implementation

Follow the golden path: keep `frontend/`, `backend/`, and `nginx/` working as one system. Do not add Kubernetes or Terraform until the local path is tested.

```text
Browser → nginx :8080
            ├── /        static UI
            ├── /ui/     Gradio
            └── /api/    FastAPI + FAISS
```

## Phase 1 — Testable golden path (done)

Goal: prove retrieval, API contracts, and nginx routing without downloading the embedding model.

- Inject a fake encoder so unit tests stay fast
- Cover search, metadata filters, and `/health` `/meta` `/search`
- Assert frontend and nginx still talk over `/api`

**Checkpoint:** `py -3.11 -m pytest` is green.

## Phase 2 — Persist FAISS indexes (done)

Goal: skip rebuild on every backend start.

- Write indexes and a corpus/model fingerprint to disk
- Load on startup when the fingerprint matches
- Keep rebuild as the fallback

**Checkpoint:** persistence tests pass (save → new process/engine → same hits).

## Phase 3 — Docker smoke path

Goal: verify the three compose services as users run them.

- `docker compose up --build`
- Hit `/`, `/api/health`, and `/api/search` through nginx

**Checkpoint:** compose healthchecks pass and a Travel query returns travel documents.

## Phase 4 — CI on `dev` / PRs

Goal: run Phase 1 tests on every push.

- GitHub Actions: Python 3.11, `pytest`
- Do not download MiniLM in CI

**Checkpoint:** workflow file exists and the same pytest command is used locally and in CI.

## Phase 5 — Helm for the same topology

Goal: deploy the same three roles (frontend, backend, nginx) to Kubernetes.

- Complete `Chart.yaml`, values, Deployment, Service, Ingress
- `helm lint` and `helm template`

**Checkpoint:** `helm lint ./infra/helm/faiss-search` succeeds.

## Phase 6 — Notebook infra (later)

Extract Kyverno, Falco, Terraform, and supply-chain workflows only after Phases 1–5.

**Checkpoint:** each extracted manifest is linted in isolation; no secrets in git.
