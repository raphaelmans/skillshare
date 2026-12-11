#!/usr/bin/env bash
set -euo pipefail

GATEWAY_URL="${OPENCLAW_GATEWAY_HOOK_URL:-https://openclaw.tail903be1.ts.net/hooks}"
INFISICAL_PROJECT_ID="${OPENCLAW_INFISICAL_PROJECT_ID:-bf936b36-912e-4fe8-888f-5a154fbdc317}"
INFISICAL_ENV="${OPENCLAW_INFISICAL_ENV:-dev}"
MODE="wake"
AGENT="kookie"
TITLE="Machine handoff"
THREAD=""
DELIVER="true"
WAIT_FOR_COMPLETION="false"
IDEMPOTENCY_KEY=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode) MODE="$2"; shift 2 ;;
    --agent) AGENT="$2"; shift 2 ;;
    --title) TITLE="$2"; shift 2 ;;
    --thread) THREAD="$2"; shift 2 ;;
    --deliver) DELIVER="$2"; shift 2 ;;
    --wait) WAIT_FOR_COMPLETION="true"; shift ;;
    --idempotency-key) IDEMPOTENCY_KEY="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: send.sh [--mode wake|agent] [--agent kookie] [--title TITLE] [--thread URL] [--deliver true|false] [--wait] [message | stdin]"
      exit 0
      ;;
    --) shift; break ;;
    -*) echo "Unknown option: $1" >&2; exit 2 ;;
    *) break ;;
  esac
done

if [[ $# -gt 0 ]]; then
  BODY="$*"
elif [[ ! -t 0 ]]; then
  BODY="$(cat)"
else
  echo "Error: provide a message argument or pipe text on stdin." >&2
  exit 2
fi

if [[ -z "${OPENCLAW_HOOK_TOKEN:-}" ]]; then
  if command -v infisical >/dev/null 2>&1; then
    OPENCLAW_HOOK_TOKEN="$(infisical secrets get OPENCLAW_HOOK_TOKEN --projectId="$INFISICAL_PROJECT_ID" --env="$INFISICAL_ENV" --plain --silent 2>/dev/null || true)"
  fi
fi

if [[ -z "${OPENCLAW_HOOK_TOKEN:-}" ]]; then
  echo "Error: OPENCLAW_HOOK_TOKEN is not set and could not be fetched from Infisical (project $INFISICAL_PROJECT_ID / env $INFISICAL_ENV). Run 'infisical login'." >&2
  exit 1
fi

HOST_NAME="$(hostname -s 2>/dev/null || hostname)"
if [[ -z "$IDEMPOTENCY_KEY" ]]; then
  IDEMPOTENCY_KEY="send-to-kookie-${HOST_NAME}-$(date -u +%Y%m%dT%H%M%SZ)-$$"
fi

HEADER="[${TITLE}] (from ${HOST_NAME})"
if [[ -n "$THREAD" ]]; then
  FULL_MSG="${HEADER}"$'\n'"Thread: ${THREAD}"$'\n\n'"${BODY}"
else
  FULL_MSG="${HEADER}"$'\n\n'"${BODY}"
fi

if [[ "$MODE" == "wake" ]]; then
  ENDPOINT="${GATEWAY_URL%/}/wake"
  PAYLOAD="$(jq -nc --arg text "$FULL_MSG" --arg agentId "$AGENT" '{text: $text, mode: "now", agentId: $agentId}')"
elif [[ "$MODE" == "agent" ]]; then
  ENDPOINT="${GATEWAY_URL%/}/agent"
  PAYLOAD="$(jq -nc --arg message "$FULL_MSG" --arg name "$TITLE" --arg agentId "$AGENT" --argjson deliver "$DELIVER" --argjson wait "$WAIT_FOR_COMPLETION" '{message: $message, name: $name, agentId: $agentId, deliver: $deliver, waitForCompletion: $wait}')"
else
  echo "Error: --mode must be 'wake' or 'agent'." >&2
  exit 2
fi

HTTP_CODE="$(curl -sS -o /tmp/send-to-kookie-resp.$$ -w '%{http_code}' -X POST "$ENDPOINT" \
  -H "Authorization: Bearer ${OPENCLAW_HOOK_TOKEN}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: ${IDEMPOTENCY_KEY}" \
  --data "$PAYLOAD")"

RESP="$(cat /tmp/send-to-kookie-resp.$$)"
rm -f /tmp/send-to-kookie-resp.$$

if [[ "$HTTP_CODE" -ge 200 && "$HTTP_CODE" -lt 300 ]]; then
  echo "OK (HTTP ${HTTP_CODE}): ${RESP}"
else
  echo "FAILED (HTTP ${HTTP_CODE}): ${RESP}" >&2
  exit 1
fi

