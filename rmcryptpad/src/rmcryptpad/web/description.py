"""Localized descriptions for the Deploy App product card."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from libpvarki.schemas.product import ProductDescription

from ..config import RMCryptPadSettings
from ..schema import ProductComponent, ProductDescriptionExtended
from .security import require_rm_caller

router = APIRouter(dependencies=[Depends(require_rm_caller)])
router_v2 = APIRouter(dependencies=[Depends(require_rm_caller)])

DESCRIPTIONS = {
    "en": "Edit documents together and share encrypted files.",
    "fi": "Muokkaa asiakirjoja yhdessä ja jaa salattuja tiedostoja.",
    "sv": "Redigera dokument tillsammans och dela krypterade filer.",
}


@router.get("/description/{language}")
async def product_description(language: str) -> ProductDescription:
    """Version one accepts only the base product fields."""
    language = language if language in DESCRIPTIONS else "en"
    return ProductDescription(
        shortname="cryptpad",
        title="CryptPad",
        icon=None,
        description=DESCRIPTIONS[language],
        language=language,
    )


@router_v2.get("/description/{language}")
async def product_card(language: str) -> ProductDescriptionExtended:
    """The card opens the embedded guide and links to the localized full guide."""
    description = await product_description(language)
    description.icon = "/ui/cryptpad/cryptpad-mark.svg"
    return ProductDescriptionExtended(
        **description.model_dump(),
        docs=RMCryptPadSettings.singleton().docs_for(description.language),
        component=ProductComponent(ref="/ui/cryptpad/remoteEntry.js"),
    )
