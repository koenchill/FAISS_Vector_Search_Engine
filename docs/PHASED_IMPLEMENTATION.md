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

## Phase 8 — Search API metrics (done)

- `GET /metrics` exposes Prometheus counters for search volume, errors, and latency
- Every response includes `x-request-id`

**Checkpoint:** pytest covers `/metrics` after a Travel search.

## Phase 9 — Helm PVC and ServiceMonitor (done)

- Backend indexes mount a PVC
- ServiceMonitor scrapes `/metrics`

**Checkpoint:** Helm templates include `PersistentVolumeClaim` and `ServiceMonitor`.

## Phase 10 — Supply-chain scan and CPU torch (done)

- Backend image installs CPU torch before Sentence Transformers
- Trivy filesystem scan runs on push/PR

**Checkpoint:** Dockerfile contains the CPU wheel index; `trivy-fs.yml` exists.

## Phase 11 — Expanded corpus (done)

- 16 review documents across Entertainment, Travel, Food, and Tech

**Checkpoint:** Tech queries stay in Tech; health count matches corpus size.

## Phase 12 — Edge hardening (done)

- nginx rate-limits `/api/`
- Empty search queries return 422

**Checkpoint:** nginx conf has `limit_req`; API tests reject blank queries.

## Phase 13 — Crossplane and provenance (done)

- `infra/crossplane/crossplane-eks.yaml` scaffold
- Manual in-toto/provenance workflow

**Checkpoint:** files exist and contain no cloud secrets.

## Phase 14 — Helm production hardening (done)

- NetworkPolicy, HPA, PodDisruptionBudget, and non-root securityContext

**Checkpoint:** Helm policy templates include those kinds.

## Phase 15 — FAISS search monitoring (done)

- PrometheusRule and Grafana dashboard for `faiss_search_*` metrics

**Checkpoint:** monitoring manifests reference search counters.

## Phase 16 — Corpus and reindex API (done)

- `GET /corpus` and `POST /reindex`

**Checkpoint:** API tests list documents and rebuild indexes.

## Phase 17 — Terraform remote state and Karpenter NodePool (done)

- S3 backend, bootstrap stack, and Karpenter NodePool/EC2NodeClass

**Checkpoint:** files exist and contain no cloud keys.

## Phase 18 — Benchmark CLI (done)

- `scripts/benchmark.py` and `app.benchmark.run_benchmark`

**Checkpoint:** benchmark tests return per-index latency/QPS.

## Phase 19 — Structured logs and Slack alert script (done)

- JSON search logs
- `scripts/test-slack-alert.sh`

**Checkpoint:** slack script posts to Alertmanager; search path logs JSON.
