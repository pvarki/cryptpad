#!/bin/sh
set -eu

IMAGE_TAG="local/cryptpad-sso-test"

docker build -f docker/cryptpad/Dockerfile -t "$IMAGE_TAG" .
docker run --rm --read-only --cpus .5 --memory 500m --entrypoint sh \
  --mount "type=bind,src=$PWD/tests/test_cryptpad_quota.js,dst=/cryptpad/test_cryptpad_quota.js,readonly" \
  --tmpfs /cryptpad/blob:uid=4001,gid=4001 \
  --tmpfs /cryptpad/block:uid=4001,gid=4001 \
  --tmpfs /cryptpad/datastore:uid=4001,gid=4001 \
  --tmpfs /tmp:uid=4001,gid=4001 \
  --tmpfs /cryptpad/data:uid=4001,gid=4001 \
  --tmpfs /cryptpad/customize:uid=0,gid=4001,mode=2775 \
  -e CPAD_SSO_ISSUER=https://kc.example.invalid:9443/realms/RASENMAEHER "$IMAGE_TAG" -ec '
  test -x /kc_client_init
  test -s /etc/ssl/certs/ca-certificates.crt
  if cryptpad-entrypoint.sh true; then exit 1; fi
  mkdir -p /cryptpad/data/oidc
  node -e "require(\"node:fs\").writeFileSync(\"/cryptpad/data/oidc/registration.json\", JSON.stringify({client_id:\"image-test\",client_secret:require(\"node:crypto\").randomUUID()}), {mode:0o600})"
  cryptpad-entrypoint.sh true
  grep -q "\"SET_BEARER_SECRET\"" /cryptpad/data/decrees/decree.ndjson
  exec cryptpad-entrypoint.sh node test_cryptpad_quota.js
'
