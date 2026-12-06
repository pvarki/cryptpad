"""Contract tests for the five Rasenmaeher lifecycle notifications."""

import pytest
from conftest import make_user_payload, rm_headers
from fastapi.testclient import TestClient

from rmcryptpad.web.application import get_app_no_init


def test_lifecycle_deliveries_may_be_repeated_or_reordered() -> None:
    """Keycloak owns membership, including after a late create or promote callback."""
    user = make_user_payload("VIRTA-1")
    client = TestClient(get_app_no_init())
    for action in (
        "created",
        "promoted",
        "updated",
        "demoted",
        "revoked",
        "revoked",
        "promoted",
        "created",
    ):
        method = "PUT" if action == "updated" else "POST"
        response = client.request(
            method, f"/api/v1/users/{action}", headers=rm_headers(), json=user
        )
        assert response.status_code == 200
        assert response.json()["success"] is True


@pytest.mark.parametrize(
    "action", ["created", "promoted", "demoted", "revoked", "updated"]
)
def test_lifecycle_rejects_end_user_proxy_requests(action: str) -> None:
    """User-proxy payloads do not include the certificate sent by lifecycle calls."""
    client = TestClient(get_app_no_init())
    response = client.request(
        "PUT" if action == "updated" else "POST",
        f"/api/v1/users/{action}",
        headers=rm_headers(),
        json={"uuid": "uuid-1", "callsign": "VIRTA", "x509cert": ""},
    )
    assert response.status_code == 400
