#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-faiss-backend:local}"
HELM_CHART_PATH="${HELM_CHART_PATH:-./infra/helm/faiss-search}"

echo "=== 1. Checking local tools ==="
for cmd in docker helm; do
  command -v "$cmd" >/dev/null || { echo "Missing $cmd"; exit 1; }
done

echo "=== 2. Helm lint ==="
helm lint "$HELM_CHART_PATH"

if command -v trivy >/dev/null; then
  echo "=== 3. Trivy image scan ==="
  trivy image --severity HIGH,CRITICAL --ignore-unfixed "$IMAGE_NAME"
else
  echo "Skipping Trivy; install it to scan $IMAGE_NAME"
fi
