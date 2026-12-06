"""Authenticated identities for product management and interop routes."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Annotated

from fastapi import Depends, HTTPException, status
from libpvarki.middleware import MTLSHeader
from libpvarki.schemas.product import UserCRUDRequest

from ..config import RMCryptPadSettings


def client_cn(identity: Annotated[Mapping[str, str], Depends(MTLSHeader())]) -> str:
    """Get the verified peer identity decoded by the platform mTLS dependency."""
    cn = identity.get("CN")
    if not cn:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Missing client identity")
    return cn


def require_rm_caller(cn: Annotated[str, Depends(client_cn)]) -> None:
    """Only Rasenmaeher may deliver product management requests."""
    if cn != RMCryptPadSettings.singleton().rmcn:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Unexpected product API caller")


def certified_user(user: UserCRUDRequest) -> UserCRUDRequest:
    """Lifecycle and admin callbacks include a certificate; user proxy calls omit it."""
    if not user.x509cert.strip():
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Missing enrollment certificate"
        )
    return user
