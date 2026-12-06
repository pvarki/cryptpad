"""Tests for package metadata and default settings."""

import pytest

from rmcryptpad import __version__
from rmcryptpad.config import RMCryptPadSettings


def test_version() -> None:
    """Verify the package version string."""
    assert __version__ == "2.0.0+261206"


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify default settings values are sensible."""
    monkeypatch.delenv("RMCRYPTPAD_RMCN")
    settings = RMCryptPadSettings()
    assert settings.rmcn == "rasenmaeher"
    assert settings.public_url == "https://cryptpad.localhost:8443"
    assert settings.public_sandbox_url == "https://sandbox.cryptpad.localhost:8443"
    assert settings.oidc_issuer == "https://keycloak.localhost:9443/realms/RASENMAEHER"
    assert settings.login_url.endswith("/login/")
