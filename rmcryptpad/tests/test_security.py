"""Authorization tests for direct mesh and proxy identities."""

import pytest
from conftest import rm_headers
from fastapi.testclient import TestClient

from rmcryptpad.web.application import get_app_no_init


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"X-ClientCert-DN": "CN=rasenmaeher", "X-SSL-Client-Verify": "SUCCESS"},
        {"l5d-client-id": "another-service", "X-ClientCert-DN": "CN=rasenmaeher"},
    ],
)
def test_management_requires_real_rm_mesh_identity(headers: dict[str, str]) -> None:
    """A missing or different service identity does not authorize management."""
    client = TestClient(get_app_no_init())
    response = client.get("/api/v2/description/en", headers=headers)
    assert response.status_code == 403
    assert client.get("/api/v2/description/en", headers=rm_headers()).status_code == 200


def test_adapter_does_not_publish_oidc_provider() -> None:
    """Keycloak is the sole source of discovery and tokens."""
    client = TestClient(get_app_no_init())
    for path in (
        "/.well-known/openid-configuration",
        "/oidc/jwks.json",
        "/oidc/authorize",
    ):
        assert client.get(path).status_code == 404
    assert client.post("/oidc/token").status_code == 404
