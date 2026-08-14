#!/usr/bin/env bash
set -euo pipefail

ALERTMANAGER_URL="${1:-http://localhost:9093}"
TEST_ALERT_NAME="${TEST_ALERT_NAME:-PipelineSlackIntegrationTest}"

echo "Dispatching synthetic alert to ${ALERTMANAGER_URL}"
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "${ALERTMANAGER_URL}/api/v2/alerts" \
  -H "Content-Type: application/json" \
  -d "[
    {
      \"labels\": {
        \"alertname\": \"${TEST_ALERT_NAME}\",
        \"severity\": \"warning\"
      },
      \"annotations\": {
        \"summary\": \"Automated Slack integration test\"
      }
    }
  ]")

if [ "$HTTP_STATUS" -eq 200 ]; then
  echo "Alert dispatched (HTTP 200)."
  exit 0
fi

echo "Alert dispatch failed (HTTP ${HTTP_STATUS})."
exit 1
