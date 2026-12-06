"""Client data schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ClientDataPayload(BaseModel):  # pylint: disable=too-few-public-methods
    """Client data payload."""

    model_config = ConfigDict(extra="forbid")

    url: str
    sandbox_url: str
    docs_url: str
    oidc_issuer: str


class ClientDataResponse(BaseModel):  # pylint: disable=too-few-public-methods
    """Nested client data response."""

    model_config = ConfigDict(extra="forbid")

    data: ClientDataPayload


class AdminClientDataPayload(ClientDataPayload):
    """Additional context supplied only through the platform admin callback."""

    admin: bool


class AdminClientDataResponse(BaseModel):  # pylint: disable=too-few-public-methods
    """Admin metadata for the Deploy App."""

    data: AdminClientDataPayload
