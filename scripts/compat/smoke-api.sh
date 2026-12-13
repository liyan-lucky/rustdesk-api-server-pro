#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-${1:-http://127.0.0.1:12345}}"
TOKEN="${TOKEN:-}"
CURRENT_FILE="${CURRENT_FILE:-docs/compat/rustdesk-current.json}"

if ! command -v jq >/dev/null 2>&1; then
  echo "jq is required to read the stable compatibility version" >&2
  exit 2
fi
if [ ! -f "$CURRENT_FILE" ]; then
  echo "Compatibility manifest not found: $CURRENT_FILE" >&2
  exit 2
fi
CLIENT_VERSION="$(jq -er '.client.version' "$CURRENT_FILE")"

failures=0

request() {
  local method="$1"
  local path="$2"
  local expect="$3"
  local url="${BASE_URL%/}${path}"
  local args=(-fsS -X "$method" "$url")
  if [ -n "$TOKEN" ]; then
    args+=(-H "Authorization: Bearer $TOKEN")
  fi

  echo "==> $method $path"
  if out="$(curl "${args[@]}" 2>&1)"; then
    if [ -n "$expect" ] && ! grep -Fq "$expect" <<<"$out"; then
      echo "Expected to find '$expect' but got: $out" >&2
      failures=$((failures + 1))
    else
      echo "OK"
    fi
  else
    echo "FAILED: $out" >&2
    failures=$((failures + 1))
  fi
}

request_json() {
  local method="$1"
  local path="$2"
  local payload="$3"
  local expect="$4"
  local url="${BASE_URL%/}${path}"
  local args=(-fsS -X "$method" "$url" -H "Content-Type: application/json" --data "$payload")
  if [ -n "$TOKEN" ]; then
    args+=(-H "Authorization: Bearer $TOKEN")
  fi

  echo "==> $method $path"
  if out="$(curl "${args[@]}" 2>&1)"; then
    if [ -n "$expect" ] && ! grep -Fq "$expect" <<<"$out"; then
      echo "Expected to find '$expect' but got: $out" >&2
      failures=$((failures + 1))
    else
      echo "OK"
    fi
  else
    echo "FAILED: $out" >&2
    failures=$((failures + 1))
  fi
}

# Public compatibility probes. These should not require login.
request GET  /api/health "ok"
request GET  /api/ping "ok"
request GET  /api/status "compat_target"
request POST /api/status "compat_target"
request GET  /api/version "compat_target"
request GET  /api/info "compat_target"
request GET  /api/features "compat_target"
request GET  /api/capabilities "compat_target"
request GET  /api/compat/features "compat_target"
request GET  /api/config "compat_target"
request GET  /api/client-config "compat_target"
request GET  /api/client_config "compat_target"
request GET  /api/server-config "compat_target"
request GET  /api/server_config "compat_target"
request GET  /api/server/info "compat_target"
request GET  /api/compat-target "$CLIENT_VERSION"
request GET  /api/compat/target "$CLIENT_VERSION"
request GET  /api/compat/version "$CLIENT_VERSION"
request GET  /api/sysinfo_ver "$CLIENT_VERSION"
request GET  /api/login-options "["
request GET  /api/devices/deploy "NOT_ENABLED"

# License/plugin compatibility endpoint. It is a passthrough placeholder but should keep a stable JSON shape.
plugin_sign_payload="$(jq -nc --arg version "$CLIENT_VERSION" '{plugin_id:"compat-smoke",version:$version,msg:"c21va2U="}')"
request_json POST /lic/web/api/plugin-sign "$plugin_sign_payload" "signed_msg"

if [ -n "$TOKEN" ]; then
  request GET  /api/currentUser "data"
  request POST /api/currentUser "data"
  request GET  /api/me "username"
  request GET  /api/devices/current "rustdesk_id"
fi

if [ "$failures" -ne 0 ]; then
  echo "Smoke test failed: $failures failure(s)" >&2
  exit 1
fi

echo "Compatibility smoke test passed"
