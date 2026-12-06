"""Product API readiness."""

from __future__ import annotations

from fastapi import APIRouter
from libpvarki.schemas.product import ProductHealthCheckResponse
from sqlalchemy import text

from ..db.engine import EngineWrapper

router = APIRouter()


@router.get("/healthcheck")
async def healthcheck() -> ProductHealthCheckResponse:
    """Verify that the adapter can reach its database."""
    with EngineWrapper.get_session() as session:
        session.execute(text("SELECT 1"))
    return ProductHealthCheckResponse(healthy=True)
