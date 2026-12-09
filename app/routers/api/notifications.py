from fastapi import APIRouter, Depends, Path
from app.common.auth import get_current_user
from app.models.notification import Notification
from app.models.user import User
from app.services import notification_service

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])

# Fixed paths go before "/{notification_id}/read", same rule as /me in users.py
@router.get(
    "/unread-count",
    summary="Number of unread notifications",
    description="The bell in the navbar calls this every 15s",
)
def unread_count(user: User = Depends(get_current_user)):
    return {"count": notification_service.get_unread_count(user)}


@router.get(
    "",
    response_model=list[Notification],
    summary="Latest notifications",
    description="The 10 newest notifications of the logged in user, newest first",
)
def latest(user: User = Depends(get_current_user)):
    return notification_service.get_recent(user)


@router.post(
    "/read-all",
    summary="Mark all notifications as read",
)
def read_all(user: User = Depends(get_current_user)):
    return {"updated": notification_service.mark_all_read(user)}


@router.post(
    "/{notification_id}/read",
    response_model=Notification,
    summary="Mark one notification as read",
    description="404 if the notification doesn't exist or belongs to someone else",
)
def read_one(notification_id: int = Path(gt=0), user: User = Depends(get_current_user)):
    return notification_service.mark_read(user, notification_id)

