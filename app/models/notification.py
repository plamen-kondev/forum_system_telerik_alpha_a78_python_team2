from datetime import datetime
from enum import Enum
from pydantic import BaseModel

class NotificationType(str, Enum):
    REPLY = "reply"
    REPORT = "report"
    MESSAGE = "message"


class Notification(BaseModel):
    id: int
    user_id: int
    type: NotificationEnum
    message: str
    link: str
    is_read: bool
    created_at: datetime

    @classmethod
    def from_row(cls, row: tuple) -> "Notification":
        id, user_id, type, message, link, is_read, created_at = row
        return cls(
            id=id,
            user_id=user_id,
            type=NotificationEnum(type),
            message=message,
            link=link,
            is_read=bool(is_read),
            created_at=created_at,
        )

class NotificationSettings(BaseModel):
    # Both on by default: a new user gets every notification until they turn it off
    notify_own_topics: bool = True
    notify_joined_topics: bool = True