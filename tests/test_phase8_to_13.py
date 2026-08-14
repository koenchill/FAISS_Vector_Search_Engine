from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_nginx_rate_limits_api():
    conf = (ROOT / "nginx" / "nginx.conf").read_text(encoding="utf-8")
    assert "limit_req_zone" in conf
    assert "limit_req zone=api" in conf
    assert "X-Request-ID" in conf


def test_helm_persists_indexes_and_scrapes_metrics():
    backend = (ROOT / "infra" / "helm" / "faiss-search" / "templates" / "backend.yaml").read_text(encoding="utf-8")
    values = (ROOT / "infra" / "helm" / "faiss-search" / "values.yaml").read_text(encoding="utf-8")
    assert "kind: PersistentVolumeClaim" in backend
    assert "kind: ServiceMonitor" in backend
    assert "path: /metrics" in backend
    assert "persistence:" in values


def test_backend_dockerfile_pins_cpu_torch():
    dockerfile = (ROOT / "backend" / "Dockerfile").read_text(encoding="utf-8")
    assert "download.pytorch.org/whl/cpu" in dockerfile


def test_corpus_has_tech_and_more_than_eight_docs():
    import json

    corpus = json.loads((ROOT / "backend" / "app" / "data" / "corpus.json").read_text(encoding="utf-8"))
    assert len(corpus) >= 16
    assert {doc["category"] for doc in corpus} >= {"Entertainment", "Travel", "Food", "Tech"}


def test_supply_chain_and_crossplane_files_exist():
    assert (ROOT / ".github" / "workflows" / "trivy-fs.yml").exists()
    assert (ROOT / ".github" / "workflows" / "intoto-attestation.yml").exists()
    crossplane = (ROOT / "infra" / "crossplane" / "crossplane-eks.yaml").read_text(encoding="utf-8")
    assert "kind: Cluster" in crossplane
    assert "AKIA" not in crossplane
