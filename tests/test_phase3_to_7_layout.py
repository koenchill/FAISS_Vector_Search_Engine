from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_smoke_script_covers_nginx_and_search():
    script = (ROOT / "scripts" / "smoke_compose.py").read_text(encoding="utf-8")
    assert "/nginx-health" in script
    assert "/api/health" in script
    assert "/api/search" in script
    assert "lost baggage and delayed flight" in script


def test_ci_uses_pytest_without_minilm():
    workflow = (ROOT / ".github" / "workflows" / "pytest.yml").read_text(encoding="utf-8")
    assert "python-version: \"3.11\"" in workflow
    assert "python -m pytest" in workflow
    assert "sentence-transformers" not in workflow


def test_helm_chart_has_three_services():
    chart_dir = ROOT / "infra" / "helm" / "faiss-search"
    assert (chart_dir / "Chart.yaml").exists()
    backend = (chart_dir / "templates" / "backend.yaml").read_text(encoding="utf-8")
    frontend = (chart_dir / "templates" / "frontend.yaml").read_text(encoding="utf-8")
    nginx = (chart_dir / "templates" / "nginx.yaml").read_text(encoding="utf-8")
    assert "name: backend" in backend
    assert "name: frontend" in frontend
    assert "name: nginx" in nginx
    assert "kind: Ingress" in nginx


def test_security_manifests_use_repo_owner_and_no_secrets():
    files = list((ROOT / "infra").rglob("*.yaml")) + list((ROOT / "infra").rglob("*.yml"))
    assert files
    blob = "\n".join(path.read_text(encoding="utf-8") for path in files)
    assert "YOUR_GITHUB_USERNAME" not in blob
    assert "ghcr.io/koenchill" in blob
    assert "AKIA" not in blob
    assert "xoxb-" not in blob
    assert "BEGIN PRIVATE KEY" not in blob


def test_terraform_scaffold_exists():
    tf_dir = ROOT / "infra" / "terraform"
    for name in ("versions.tf", "variables.tf", "vpc.tf", "eks.tf", "outputs.tf"):
        assert (tf_dir / name).exists(), name


def test_compose_builds_nginx_image():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "dockerfile: nginx/Dockerfile" in compose
    assert "PERSIST_INDEXES" in compose
