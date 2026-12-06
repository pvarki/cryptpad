"""Localized product metadata and instructions."""

import pytest
from conftest import rm_headers
from fastapi.testclient import TestClient

from rmcryptpad.web.application import get_app_no_init


@pytest.mark.parametrize(
    ("language", "resolved"), [("en", "en"), ("fi", "fi"), ("sv", "sv"), ("xx", "en")]
)
def test_card_guides_and_instructions(language: str, resolved: str) -> None:
    """Each card opens its federated guide and links to the localized full guide."""
    client = TestClient(get_app_no_init())
    v1 = client.get(f"/api/v1/description/{language}", headers=rm_headers()).json()
    assert v1["shortname"] == "cryptpad"
    assert set(v1) == {"shortname", "title", "icon", "description", "language"}
    card = client.get(f"/api/v2/description/{language}", headers=rm_headers()).json()
    assert card["component"] == {
        "type": "component",
        "ref": "/ui/cryptpad/remoteEntry.js",
    }
    assert card["language"] == resolved
    assert (
        card["docs"] == f"https://docs.opendefence.fi/{resolved}/guides/cryptpad-guide"
    )
    assert (
        client.get(
            f"/api/v2/admin/description/{language}", headers=rm_headers()
        ).status_code
        == 404
    )
    response = client.post(
        f"/api/v1/instructions/{language}",
        headers=rm_headers(),
        json={"callsign": "VIRTA", "uuid": "uuid-1", "x509cert": ""},
    )
    assert response.json() == {
        "callsign": "VIRTA",
        "language": resolved,
        "instructions": [
            {"type": "paragraph", "body": v1["description"]},
            {"type": "link", "body": "https://cryptpad.localhost:8443/login/"},
        ],
    }


def test_healthcheck_is_available(dbinstance: None) -> None:
    """Product health includes database connectivity."""
    _ = dbinstance
    client = TestClient(get_app_no_init())
    assert client.get("/api/v1/healthcheck").json()["healthy"] is True
