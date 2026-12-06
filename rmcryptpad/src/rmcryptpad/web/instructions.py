"""User and legacy fragment contracts of the Rasenmaeher product API."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from libpvarki.schemas.product import UserCRUDRequest, UserInstructionFragment

from ..config import RMCryptPadSettings
from ..schema import Instruction, InstructionsResponse
from .description import product_description
from .security import require_rm_caller

router = APIRouter(dependencies=[Depends(require_rm_caller)])


@router.post("/instructions/{language}")
async def user_instructions(
    user: UserCRUDRequest, language: str
) -> InstructionsResponse:
    """Return localized guidance and the login link for this enrollment."""
    description = await product_description(language)
    return InstructionsResponse(
        callsign=user.callsign,
        language=description.language,
        instructions=[
            Instruction(type="paragraph", body=description.description),
            Instruction(type="link", body=RMCryptPadSettings.singleton().login_url),
        ],
    )


@router.post("/clients/fragment", deprecated=True)
async def client_fragment(_user: UserCRUDRequest) -> list[dict[str, str]]:
    """CryptPad starts in the browser without client configuration files."""
    return []


@router.get("/admins/fragment", deprecated=True)
async def admin_fragment() -> UserInstructionFragment:
    """Platform admins use the same embedded guide."""
    return UserInstructionFragment(html="")
