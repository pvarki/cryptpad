"""Acknowledge Rasenmaeher user lifecycle notifications."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from libpvarki.schemas.generic import OperationResultResponse
from libpvarki.schemas.product import UserCRUDRequest

from .security import certified_user, require_rm_caller

crudrouter = APIRouter(dependencies=[Depends(require_rm_caller)])


@crudrouter.post("/created")
@crudrouter.post("/revoked")
@crudrouter.post("/promoted")
@crudrouter.post("/demoted")
@crudrouter.put("/updated")
async def user_lifecycle(
    _user: Annotated[UserCRUDRequest, Depends(certified_user)],
) -> OperationResultResponse:
    """Keycloak owns sign-in and Rasenmaeher owns roles. Delivery may be retried."""
    return OperationResultResponse(success=True)
