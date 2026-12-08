from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


TagName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=16,
        pattern=r"^[a-zA-Z0-9_-]+$",
    ),
]


class TagCreate(BaseModel):
    name: TagName


class Tag(BaseModel):
    id: int
    name: str
    created_at: datetime


class TagRequestCreate(BaseModel):
    name: TagName


class TagRequest(BaseModel):
    id: int
    name: str
    requested_by: int
    status: Literal["pending", "approved", "rejected"]
    reviewed_by: int | None = None
    created_at: datetime
    reviewed_at: datetime | None = None
