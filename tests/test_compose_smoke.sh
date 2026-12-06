#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP_DIR="$(mktemp -d)"
WORK_DIR="${TMP_DIR}/repo"
PROJECT_NAME="cryptpad-smoke-$$"
PORT="${CPAD_HTTPS_PORT:-18443}"

compose() {
  docker compose -p "${PROJECT_NAME}" -f compose.yaml -f tests/compose.keycloak.yaml "$@"
}

cleanup() {
  local status=$?
  if [ -f "${WORK_DIR}/tests/compose.keycloak.yaml" ]; then
    cd "${WORK_DIR}"
    if [ "$status" -ne 0 ]; then
      compose logs --no-color --tail=80 || true
    fi
    compose down -v --remove-orphans || true
  fi
  # The PostgreSQL bind mount is owned by the container user on Linux runners.
  docker run --rm -v "${TMP_DIR}:/work" alpine:3.21 sh -c 'rm -rf /work/repo' || true
  rm -rf "${TMP_DIR}"
  exit "$status"
}
trap cleanup EXIT

export CPAD_HTTPS_PORT="$PORT"
export CPAD_MAIN_DOMAIN="https://cryptpad.localhost:${PORT}"
export CPAD_SANDBOX_DOMAIN="https://sandbox.cryptpad.localhost:${PORT}"
export RMCRYPTPAD_PUBLIC_URL="$CPAD_MAIN_DOMAIN"
export RMCRYPTPAD_PUBLIC_SANDBOX_URL="$CPAD_SANDBOX_DOMAIN"
export CPAD_SSO_ISSUER="http://keycloak:8080/realms/RASENMAEHER"
SMOKE_PASSWORD="$(openssl rand -hex 24)"
export SMOKE_PASSWORD

mkdir -p "$WORK_DIR"
rsync -a --exclude .git --exclude .env --exclude .venv --exclude .worktrees \
  --exclude .pytest_cache --exclude volumes --exclude node_modules --exclude dist \
  "${ROOT_DIR}/" "${WORK_DIR}/"
cd "$WORK_DIR"

# A real Keycloak realm and a confidential client scoped to this disposable Compose project.
# Kubernetes covers dynamic registration with Kraftwerk and enrolled client certificates.
python3 - <<'PY'
import json
import os
import secrets
from pathlib import Path

client = "cryptpad-smoke"
secret = secrets.token_urlsafe(32)
registration = Path("volumes/cryptpad/data/oidc/registration.json")
registration.parent.mkdir(parents=True)
registration.write_text(json.dumps({"client_id": client, "client_secret": secret}))
registration.chmod(0o600)
realm = {
    "realm": "RASENMAEHER", "enabled": True, "sslRequired": "none",
    "clients": [{
        "clientId": client, "secret": secret, "protocol": "openid-connect",
        "standardFlowEnabled": True, "publicClient": False,
        "redirectUris": [os.environ["CPAD_MAIN_DOMAIN"] + "/ssoauth"],
        "attributes": {"pkce.code.challenge.method": "S256"},
    }],
    "users": [{
        "username": "smoke", "enabled": True, "email": "smoke@example.invalid",
        "emailVerified": True, "firstName": "Smoke", "lastName": "User",
        "credentials": [{"type": "password", "value": os.environ["SMOKE_PASSWORD"], "temporary": False}],
    }],
}
Path("tests/smoke-realm.json").write_text(json.dumps(realm))
PY

compose up -d --build --wait --wait-timeout 240
CERT="${WORK_DIR}/volumes/nginx/certs/cryptpad.local.pem"
for url in "https://cryptpad.localhost:${PORT}/login/" \
           "https://sandbox.cryptpad.localhost:${PORT}/" \
           "https://rmcryptpad.localhost:${PORT}/api/v1/healthcheck" \
           "https://rmcryptpad.localhost:${PORT}/ui/cryptpad/remoteEntry.js"; do
  host="${url#https://}"
  host="${host%%:*}"
  curl --fail --silent --show-error --retry 10 --retry-connrefused --retry-delay 2 \
    --cacert "$CERT" --resolve "${host}:${PORT}:127.0.0.1" "$url" -o /dev/null
done

# Exercise the exact OIDC provider module shipped with CryptPad, including
# discovery, the PKCE authorization request, Keycloak login, and the token exchange.
compose exec -T -e SMOKE_PASSWORD cryptpad node - < tests/test_keycloak_login.js
compose exec -T cryptpad node - < tests/test_websocket_renewal.js
