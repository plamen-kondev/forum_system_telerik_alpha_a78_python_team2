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
    type: NotificationType
    message: str
    link: str
    is_read: bool
    created_at: datetime
    # How long ago it was created, measured by the database's own clock,
    # so the browser can show "5 min ago" without caring about time zones
    seconds_ago: int = 0

    @classmethod
    def from_row(cls, row: tuple) -> "Notification":
        id, user_id, type, message, link, is_read, created_at, seconds_ago = row
        return cls(
            id=id,
            user_id=user_id,
            type=type,
            message=message,
            link=link,
            is_read=bool(is_read),   # MariaDB returns 0/1
            created_at=created_at,
            seconds_ago=seconds_ago,
        )


class NotificationSettings(BaseModel):
    # Both on by default: a new user gets every notification until they turn it off
    notify_own_topics: bool = True
    notify_joined_topics: bool = True