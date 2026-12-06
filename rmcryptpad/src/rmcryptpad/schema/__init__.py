"""CryptPad extensions to the shared product schemas."""

from __future__ import annotations

from typing import Literal

from libpvarki.schemas.product import ProductDescription
from pydantic import BaseModel, ConfigDict


class ProductComponent(BaseModel):  # pylint: disable=too-few-public-methods
    """Federated Deploy App component."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["component"] = "component"
    ref: str


class ProductDescriptionExtended(ProductDescription):
    """Version two adds the localized guide and embedded component."""

    docs: str
    component: ProductComponent


class Instruction(BaseModel):  # pylint: disable=too-few-public-methods
    """An instruction shown by the Deploy App."""

    type: Literal["paragraph", "link"]
    body: str


class InstructionsResponse(BaseModel):  # pylint: disable=too-few-public-methods
    """Localized product instructions for the enrolled user."""

    callsign: str
    instructions: list[Instruction]
    language: str
