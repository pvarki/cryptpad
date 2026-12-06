"""Product-to-product interop credentials."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from libpvarki.schemas.generic import OperationResultResponse

from ..db.errors import Deleted, NotFound
from ..db.product import Product
from ..schema.interop import ProductAddRequest, ProductAuthzResponse
from .security import client_cn, require_rm_caller

interoprouter = APIRouter()


@interoprouter.post("/add", dependencies=[Depends(require_rm_caller)])
async def add_product(product: ProductAddRequest) -> OperationResultResponse:
    """Register a peer on behalf of Rasenmaeher."""
    await Product.create_or_update(certcn=product.certcn)
    return OperationResultResponse(success=True)


@interoprouter.get("/authz")
async def get_authz(cn: Annotated[str, Depends(client_cn)]) -> ProductAuthzResponse:
    """Release credentials only to the registered caller's own identity."""
    try:
        product = await Product.by_cn(cn)
    except (NotFound, Deleted) as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Unregistered product") from exc
    return ProductAuthzResponse(
        type="basic", username=product.api_username, password=product.api_password
    )
