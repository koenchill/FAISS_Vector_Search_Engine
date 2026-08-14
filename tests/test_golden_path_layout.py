from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_nginx_routes_frontend_and_api():
    conf = (ROOT / "nginx" / "nginx.conf").read_text(encoding="utf-8")
    assert "location /api/" in conf
    assert "limit_req zone=api" in conf
    assert "proxy_pass http://backend:8000/" in conf
    assert "location /ui/" in conf
    assert "proxy_pass http://frontend:7860/" in conf
    assert "location /" in conf


def test_static_frontend_calls_nginx_api_prefix():
    script = (ROOT / "frontend" / "public" / "assets" / "app.js").read_text(encoding="utf-8")
    assert 'const API_BASE = "/api"' in script
    assert "${API_BASE}/health" in script
    assert "${API_BASE}/search" in script


def test_gradio_frontend_uses_backend_url():
    app = (ROOT / "frontend" / "app.py").read_text(encoding="utf-8")
    assert 'BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")' in app
    assert 'f"{BACKEND_URL}/search"' in app


def test_compose_wires_three_services():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    for name in ("backend:", "frontend:", "nginx:"):
        assert name in compose
    assert "8080:80" in compose
    assert "dockerfile: nginx/Dockerfile" in compose
