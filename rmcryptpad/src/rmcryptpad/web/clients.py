"""Client metadata returned to the Deploy App."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from libpvarki.schemas.product import UserCRUDRequest

from ..config import RMCryptPadSettings
from ..schema.clients import (
    AdminClientDataPayload,
    AdminClientDataResponse,
    ClientDataPayload,
    ClientDataResponse,
)
from .security import certified_user, require_rm_caller

router = APIRouter(dependencies=[Depends(require_rm_caller)])


def _client_data() -> ClientDataPayload:
    settings = RMCryptPadSettings.singleton()
    return ClientDataPayload(
        url=settings.login_url,
        sandbox_url=settings.public_sandbox_url,
        docs_url=settings.docs_for("en"),
        oidc_issuer=settings.oidc_issuer,
    )


@router.post("/clients/data")
async def client_data(_user: UserCRUDRequest) -> ClientDataResponse:
    """Return the browser sign-in URL and public service details."""
    return ClientDataResponse(data=_client_data())


@router.post("/admin/clients/data")
async def admin_client_data(
    _user: Annotated[UserCRUDRequest, Depends(certified_user)],
) -> AdminClientDataResponse:
    """Describe the platform admin context without granting CryptPad operator rights."""
    return AdminClientDataResponse(
        data=AdminClientDataPayload(**_client_data().model_dump(), admin=True)
    )
