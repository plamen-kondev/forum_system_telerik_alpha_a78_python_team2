from typing import Annotated
from pydantic import BaseModel, Field, field_validator, StringConstraints
from datetime import datetime
from app.models.tag import Tag

Title = Annotated[str, StringConstraints(
    strip_whitespace=True,
    min_length=16,
    max_length=128
)]

Content = Annotated[str, StringConstraints(
    strip_whitespace=True,
    min_length=32,
    max_length=8192
)]


class TopicCreate(BaseModel):
    title: Title
    content: Content
    category_id: int = Field(gt=0)
    tag_ids: list[int] = Field(min_length=1, max_length=8)

    @field_validator("tag_ids")
    @classmethod
    def validate_tag_ids(cls, value):
        if any(tag_id <= 0 for tag_id in value):
            raise ValueError("Tag IDs must be positive")
        if len(value) != len(set(value)):
            raise ValueError("Duplicate tag IDs are not allowed")
        return value


class TopicUpdate(BaseModel):
    title: Title | None = None
    content: Content | None = None
    tag_ids: list[int] | None = Field(default=None, min_length=1, max_length=8)

    @field_validator("tag_ids")
    @classmethod
    def validate_tag_ids(cls, value):
        if value is None:
            return value
        if any(tag_id <= 0 for tag_id in value):
            raise ValueError("Tag IDs must be positive")
        if len(value) != len(set(value)):
            raise ValueError("Duplicate tag IDs are not allowed")
        return value
    
class Topic(BaseModel):
    id: int
    author_id: int = Field(gt=0)
    category_id: int = Field(gt=0)
    title: str
    content: str
    is_locked: bool
    is_private: bool
    best_reply_id: int | None = None
    created_at: datetime
    updated_at: datetime | None = None
    tags: list[Tag] = Field(default_factory=list)

    @classmethod
    def from_row(cls, row: tuple) -> 'Topic':
        id, author_id, category_id, title, content, is_locked, is_private,best_reply_id, created_at, updated_at = row
        return cls(
            id = id,
            author_id=author_id,
            category_id=category_id,
            title=title,
            content=content,
            is_locked=bool(is_locked),
            is_private=bool(is_private),
            best_reply_id=best_reply_id,
            created_at=created_at,
            updated_at=updated_at
        )


class TopicDetail(Topic):
    author_username: str
    category_name: str


class TopicLockUpdate(BaseModel):
    is_locked: bool

class TopicBestReplyUpdate(BaseModel):
    reply_id: int | None = Field(...,gt=0)