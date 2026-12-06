"""Design document schema.

Coordinates are normalized to the print area (0..1, origin top-left); rotation is in degrees
around the placement's center. The same schema validates edits proposed by the agent in M4.
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Unit = Annotated[float, Field(ge=0.0, le=1.0)]
Size = Annotated[str, Field(min_length=1, max_length=8)]


class Placement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: uuid.UUID
    area: Annotated[str, Field(max_length=32)]
    method: Literal["print", "embroidery"] = "print"
    x: Unit
    y: Unit
    width: Annotated[float, Field(ge=0.01, le=1.0)]
    height: Annotated[float, Field(ge=0.01, le=1.0)]
    rotation: Annotated[float, Field(ge=-180.0, le=180.0)] = 0.0


class DesignDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    color_code: Annotated[str, Field(max_length=32)]
    placements: Annotated[list[Placement], Field(max_length=10)] = []
    quantities: Annotated[
        dict[Size, Annotated[int, Field(ge=0, le=10_000)]], Field(max_length=10)
    ] = {}


class DesignCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_slug: Annotated[str, Field(max_length=80)]
    document: DesignDocument


class DesignPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_revision: Annotated[int, Field(ge=1)]
    document: DesignDocument


class DesignOut(BaseModel):
    id: uuid.UUID
    product_slug: str
    revision: int
    document: DesignDocument
    updated_at: datetime
