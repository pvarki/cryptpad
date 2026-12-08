# CryptPad local setup manual

## OpenDefence deployment

Deploy the CryptPad overlays using the platform's phased deployment tasks. On first boot the server reads `/pvarki/kraftwerk-init.json`. It obtains the product registration token from Rasenmaeher, registers a confidential client in the platform Keycloak realm, and saves the registration under `/cryptpad/data/oidc/registration.json`. The data volume also holds the login salt and CryptPad's SSO account records.

The Deploy App product card opens the guide. **Open CryptPad** goes to the main origin's `/login/` page. Keycloak handles authentication. Enrolled users create their CryptPad account on first sign-in. The server requires the Keycloak flow for new accounts. The registered callback is requested at `/ssoauth` on the main origin.

The server rechecks the certificate of each open WebSocket once a minute through the RASENMAEHER API (`CRYPTPAD_CERT_CHECK_URL`) and closes the socket when the certificate is revoked or expired. A healthy socket stays open. Without `CRYPTPAD_CERT_CHECK_URL`, the server closes each socket after 59 s so that the ingress rechecks the certificate, and the editor briefly shows **Reconnecting**.

HTTP and WebSocket traffic share port 3000. Set `CRYPTPAD_PUBLIC_ORIGIN` and `CRYPTPAD_SANDBOX_ORIGIN` to the public HTTPS origins. The frontend, core and storage processes communicate inside the pod over loopback. Set `CRYPTPAD_WEBSOCKET_URL` (for example `wss://<host>/cryptpad_websocket`) to serve the WebSocket from another host; unset, browsers use `/cryptpad_websocket` on the public origin.

## Interactive standalone Compose

Use a fresh data directory. Register a confidential OpenID Connect client in a Keycloak realm reachable by both your browser and the CryptPad container. Enable the authorization code flow and S256 PKCE. The default local main origin requires the redirect URI `https://cryptpad.localhost:8443/ssoauth`.

1. Set `CPAD_SSO_ISSUER` in the repository's `.env` file to the full realm URL, for example `https://kc.localmaeher.dev.pvarki.fi:9443/realms/RASENMAEHER`.
2. Save the client's registration JSON, containing `client_id` and `client_secret`, at `volumes/cryptpad/data/oidc/registration.json` with file mode `0600`. Keep that file private.
3. If the realm uses a private CA, save its PEM bundle at `volumes/ca_public/ca_chain.pem` and set `CPAD_CA_FILE=/ca_public/ca_chain.pem` in `.env`.
4. Start the services from the checkout.

```bash
docker compose up -d --build --wait
docker compose ps
```

Open `https://cryptpad.localhost:8443/login/` in a browser. Trust the standalone TLS certificate at `volumes/nginx/certs/cryptpad.local.pem` for the main and sandbox origins. The standalone listener serves the adapter health check and the UI bundle at `rmcryptpad.localhost`. Platform-managed lifecycle calls use the internal service in Kubernetes.

## Checks

```bash
curl --cacert volumes/nginx/certs/cryptpad.local.pem -I https://cryptpad.localhost:8443/login/
curl --cacert volumes/nginx/certs/cryptpad.local.pem -I https://sandbox.cryptpad.localhost:8443/
curl --cacert volumes/nginx/certs/cryptpad.local.pem https://rmcryptpad.localhost:8443/api/v1/healthcheck
curl --cacert volumes/nginx/certs/cryptpad.local.pem -I https://rmcryptpad.localhost:8443/ui/cryptpad/remoteEntry.js
```

CryptPad's diagnostics are available at `https://cryptpad.localhost:8443/checkup/`. If an editor opens to a blank screen, check browser trust for the sandbox origin and the WebSocket connection on the main origin.
