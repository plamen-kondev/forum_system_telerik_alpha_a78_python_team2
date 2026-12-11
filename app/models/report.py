from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class ReportTarget(str, Enum):
    TOPIC = "topic"
    REPLY = "reply"
    USER = "user"


class ReportReason(str, Enum):
    SPAM = "spam"
    OFFENSIVE = "offensive"
    HARASSMENT = "harassment"
    OFF_TOPIC = "off_topic"
    OTHER = "other"

    @property
    def label(self) -> str:
        # Human-friendly text for the UI and the notifications
        return {
            "spam": "Spam",
            "offensive": "Offensive language",
            "harassment": "Harassment",
            "off_topic": "Off-topic",
            "other": "Other",
        }[self.value]


class ReportStatus(str, Enum):
    OPEN = "open"
    RESOLVED = "resolved"


class ReportAction(str, Enum):
    DISMISSED = "dismissed"
    DELETED = "deleted"
    LOCKED = "locked"
    BLOCKED = "blocked"

class ReportCreate(BaseModel):
    # What the user sends when they press "Send report"
    target_type: ReportTarget
    target_id: int
    reason: ReportReason
    comment: str = Field(default="", max_length=500)


class ReportResolve(BaseModel):
    action: ReportAction


class Report(BaseModel):
    id: int
    reporter_id: int
    reporter_username: str
    target_type: ReportTarget
    target_id: int
    reported_user_id: int
    reported_username: str
    reason: ReportReason
    comment: str
    snapshot: str
    link: str
    status: ReportStatus
    action: ReportAction | None = None
    resolved_by: int | None = None
    created_at: datetime
    resolved_at: datetime | None = None
    # Measured by the database clock, like in notifications
    seconds_ago: int = 0
    resolved_by_username: str | None = None

    @classmethod
    def from_row(cls, row: tuple) -> "Report":
        (id, reporter_id, reporter_username, target_type, target_id, reported_user_id,
         reported_username, reason, comment, snapshot, link, status, action,
         resolved_by, created_at, resolved_at, seconds_ago, resolved_by_username) = row
        return cls(
            id=id, reporter_id=reporter_id, reporter_username=reporter_username,
            target_type=target_type, target_id=target_id,
            reported_user_id=reported_user_id, reported_username=reported_username,
            reason=reason, comment=comment, snapshot=snapshot, link=link,
            status=status, action=action, resolved_by=resolved_by,
            created_at=created_at, resolved_at=resolved_at, seconds_ago=seconds_ago,resolved_by_username=resolved_by_username,
        )