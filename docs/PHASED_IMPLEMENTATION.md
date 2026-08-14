# Phased implementation

Follow the golden path: keep `frontend/`, `backend/`, and `nginx/` working as one system.

```text
Browser → nginx :8080
            ├── /        static UI
            ├── /ui/     Gradio
            └── /api/    FastAPI + FAISS
```

## Phase 1 — Testable golden path (done)

**Checkpoint:** `python -m pytest` without MiniLM.

## Phase 2 — Persist FAISS indexes (done)

**Checkpoint:** save → reload → same hits.

## Phase 3 — Docker smoke path (done)

- Compose builds backend, frontend, and nginx images
- `scripts/smoke_compose.py` waits for `/nginx-health`, `/api/health`, `/`, and a Travel search

**Checkpoint:** `docker compose up --build -d` then `python scripts/smoke_compose.py`

## Phase 4 — CI on `dev` / PRs (done)

- `.github/workflows/pytest.yml` runs the same `python -m pytest` command
- Does not install `sentence-transformers`

**Checkpoint:** workflow file matches the local pytest command.

## Phase 5 — Helm for the same topology (done)

- `infra/helm/faiss-search` deploys `backend`, `frontend`, and `nginx` services
- Ingress fronts nginx so routing stays identical to compose

**Checkpoint:** `helm lint ./infra/helm/faiss-search`

## Phase 6 — Security and monitoring manifests (done)

- Kyverno image policies, Falco rules, Prometheus/Grafana, External Secrets
- Placeholders use `koenchill`; no secrets in git

**Checkpoint:** layout tests assert owner name and no key material.

## Phase 7 — Terraform and scan workflows (done)

- `infra/terraform` scaffold for VPC/EKS/Karpenter
- tfsec, checkov, and manual terraform validate workflows

**Checkpoint:** terraform files exist; scans are path-filtered and do not apply infrastructure.
