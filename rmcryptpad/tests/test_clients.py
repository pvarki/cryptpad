"""Public client settings and certified platform admin metadata."""

from conftest import make_user_payload, rm_headers
from fastapi.testclient import TestClient

from rmcryptpad.web.application import get_app_no_init


def test_client_metadata_points_to_keycloak_and_login() -> None:
    """The end-user proxy supplies the enrolled callsign and an empty certificate."""
    client = TestClient(get_app_no_init())
    user = {"uuid": "uuid-1", "callsign": "VIRTA", "x509cert": ""}
    response = client.post("/api/v2/clients/data", headers=rm_headers(), json=user)
    assert response.status_code == 200
    assert response.json()["data"] == {
        "url": "https://cryptpad.localhost:8443/login/",
        "sandbox_url": "https://sandbox.cryptpad.localhost:8443",
        "docs_url": "https://docs.opendefence.fi/en/guides/cryptpad-guide",
        "oidc_issuer": "https://keycloak.localhost:9443/realms/RASENMAEHER",
    }
    admin = client.post("/api/v2/admin/clients/data", headers=rm_headers(), json=user)
    assert admin.status_code == 400


def test_certified_admin_metadata() -> None:
    """Only direct certified Rasenmaeher requests receive the platform admin marker."""
    client = TestClient(get_app_no_init())
    admin = client.post(
        "/api/v2/admin/clients/data",
        headers=rm_headers(),
        json=make_user_payload("ADMIN"),
    )
    assert admin.status_code == 200
    assert admin.json()["data"]["admin"] is True
