#!/bin/sh
set -eu

CPAD_DECREE_DIR="${CPAD_DECREE_DIR:-/cryptpad/data/decrees}"
CPAD_DECREE_FILE="${CPAD_DECREE_FILE:-${CPAD_DECREE_DIR}/decree.ndjson}"

: "${CPAD_SSO_ISSUER:?Set the platform Keycloak realm issuer}"
OIDC_DIR=/cryptpad/data/oidc
MANIFEST=/pvarki/kraftwerk-init.json
if [ ! -f "$OIDC_DIR/registration.json" ]; then
  [ -r "$MANIFEST" ] || { echo "Missing Keycloak registration manifest: $MANIFEST" >&2; exit 1; }
  (
    umask 077
    mkdir -p "$OIDC_DIR"
    staging=$(mktemp -d "$OIDC_DIR/.register.XXXXXX")
    trap 'rm -rf "$staging"' EXIT
    mkdir "$staging/public" "$staging/oidc"
    /kc_client_init get_jwt --datapath "$staging" "$MANIFEST"
    /kc_client_init register_oidc --datapath "$staging" "$MANIFEST"
    node -e "const r = require(process.argv[1]); if (!r.client_id || !r.client_secret) throw new Error('Incomplete Keycloak registration')" "$staging/oidc/registration.json"
    mv "$staging/oidc/registration.json" "$OIDC_DIR/registration.json"
  )
fi
# CryptPad's plugin loader catches configuration exceptions. Fail startup if
# registration is incomplete, before the service can accept browser traffic.
node -e "require('/cryptpad/config/sso')"

# ── loginSalt: generate once, persist in data volume ─────────────────────────
CPAD_SALT_FILE="/cryptpad/data/.login-salt"
if [ ! -f "$CPAD_SALT_FILE" ]; then
  node -e "process.stdout.write(require('crypto').randomBytes(32).toString('hex'))" > "$CPAD_SALT_FILE"
  echo "Generated new loginSalt (stored in $CPAD_SALT_FILE)" >&2
fi
LOGIN_SALT="$(cat "$CPAD_SALT_FILE")"

# ── Assemble /cryptpad/customize from read-only source with salt injected ────
CPAD_CUSTOMIZE_SRC="/cryptpad/customize.local"
if [ -d "$CPAD_CUSTOMIZE_SRC" ]; then
  cp -R "$CPAD_CUSTOMIZE_SRC"/. /cryptpad/customize/
  if [ -f /cryptpad/customize/application_config.js ]; then
    sed -i "s/__LOGIN_SALT__/${LOGIN_SALT}/" /cryptpad/customize/application_config.js
    echo "Injected loginSalt into application_config.js" >&2
  fi
fi

mkdir -p "$CPAD_DECREE_DIR"
if [ ! -f "$CPAD_DECREE_FILE" ] || ! grep -q '"SET_BEARER_SECRET"' "$CPAD_DECREE_FILE"; then
  bearer_secret="$(node -e "process.stdout.write(require('crypto').randomBytes(32).toString('base64'))")"
  decree_time="$(node -e "process.stdout.write(String(Date.now()))")"
  node -e "
    const fs = require('node:fs');
    const decreeFile = process.argv[1];
    const bearerSecret = process.argv[2];
    const decreeTime = Number(process.argv[3]);
    const decree = ['SET_BEARER_SECRET', [bearerSecret], 'INTERNAL', decreeTime];
    fs.appendFileSync(decreeFile, JSON.stringify(decree) + '\n');
  " "$CPAD_DECREE_FILE" "$bearer_secret" "$decree_time"
fi

# One-shot boolean decrees; appended once, then persisted in the data volume.
for config in REMOVE_DONATE_BUTTON BLOCK_DAILY_CHECK RESTRICT_REGISTRATION; do
  grep -q "\"$config\"" "$CPAD_DECREE_FILE" 2>/dev/null && continue
  printf '["%s",[true],"INTERNAL",%s]\n' "$config" "$(node -e 'process.stdout.write(String(Date.now()))')" >> "$CPAD_DECREE_FILE"
done

exec "$@"
