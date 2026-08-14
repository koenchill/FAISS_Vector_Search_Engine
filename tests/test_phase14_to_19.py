from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_helm_has_network_policy_and_hpa():
    policy = (ROOT / "infra" / "helm" / "faiss-search" / "templates" / "policy.yaml").read_text(encoding="utf-8")
    values = (ROOT / "infra" / "helm" / "faiss-search" / "values.yaml").read_text(encoding="utf-8")
    assert "kind: NetworkPolicy" in policy
    assert "kind: HorizontalPodAutoscaler" in policy
    assert "kind: PodDisruptionBudget" in policy
    assert "autoscaling:" in values
    backend = (ROOT / "infra" / "helm" / "faiss-search" / "templates" / "backend.yaml").read_text(encoding="utf-8")
    assert "allowPrivilegeEscalation: false" in backend


def test_faiss_monitoring_targets_search_metrics():
    rules = (ROOT / "infra" / "monitoring" / "faiss-search-prometheusrules.yaml").read_text(encoding="utf-8")
    dashboard = (ROOT / "infra" / "monitoring" / "faiss-search-grafana-dashboard.yaml").read_text(encoding="utf-8")
    assert "faiss_search_errors_total" in rules
    assert "faiss_search_requests_total" in dashboard


def test_terraform_remote_state_and_karpenter_nodepool():
    backend = (ROOT / "infra" / "terraform" / "backend.tf").read_text(encoding="utf-8")
    bootstrap = (ROOT / "infra" / "terraform" / "bootstrap" / "main.tf").read_text(encoding="utf-8")
    nodepool = (ROOT / "infra" / "karpenter" / "nodepool.yaml").read_text(encoding="utf-8")
    assert 'backend "s3"' in backend
    assert "aws_dynamodb_table" in bootstrap
    assert "kind: NodePool" in nodepool
    assert "AKIA" not in backend + bootstrap + nodepool


def test_benchmark_and_slack_scripts_exist():
    benchmark = (ROOT / "scripts" / "benchmark.py").read_text(encoding="utf-8")
    slack = (ROOT / "scripts" / "test-slack-alert.sh").read_text(encoding="utf-8")
    assert "run_benchmark" in benchmark
    assert "ALERTMANAGER_URL" in slack
