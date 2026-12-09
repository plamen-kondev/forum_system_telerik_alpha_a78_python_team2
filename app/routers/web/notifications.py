from fastapi import APIRouter, Depends, Path
from fastapi.responses import RedirectResponse
from app.common.auth import get_optional_user
from app.common.exceptions import NotFoundError
from app.models.user import User
from app.services import notification_service


router = APIRouter(prefix="/notifications", include_in_schema=False)


@router.get("/{notification_id}")
def open_notification(notification_id: int = Path(gt=0), user: User | None = Depends(get_optional_user)):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        notification = notification_service.mark_read(user, notification_id)
    except NotFoundError:
        return RedirectResponse("/", status_code=303)
    target = notification.link if notification.link.startswith("/") else "/"
    return RedirectResponse(target, status_code=303)
