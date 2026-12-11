# CryptPad for OpenDefence

This repository packages CryptPad, its Keycloak SSO configuration, and the Rasenmaeher product adapter and Deploy App guide. OpenDefence provides the Keycloak realm, mTLS ingress, and product registration. The default quota is 250 MB per personal or team CryptDrive. Operators can configure individual quotas through CryptPad.

The `2026.10.0-261211` server image packages CryptPad 2026.10.2 and SSO 1.0.0. The optional Euro-Office binaries are omitted. Rich text, code, and Markdown slides are available. [CryptPad release](https://github.com/cryptpad/cryptpad/releases/tag/2026.10.2) · [SSO release](https://github.com/cryptpad/sso/releases/tag/1.0.0)

The Keycloak integration supports fresh deployments. Returning users are identified by their Keycloak subject. Keep the product data, login salt, client registration, and realm when restarting the deployment. [OpenDefence user guide](https://docs.opendefence.fi/en/guides/cryptpad-guide)

## Local verification

From this checkout, run the image tests and the standalone Compose integration test with Docker running.

```bash
sh tests/test_cryptpad_image.sh
bash tests/test_compose_smoke.sh
```

The Compose test starts an isolated Keycloak test realm, signs a user in with the packaged SSO plugin, and checks that the browser worker reconnects after certificate revalidation. It removes its temporary project on completion. The OpenDefence platform repository runs the full Kubernetes enrollment and browser tests.

For an interactive Compose session with a registered Keycloak client, see the [local setup manual](Manual.MD).
