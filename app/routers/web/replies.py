from fastapi import APIRouter, Depends, Form, Path
from fastapi.responses import RedirectResponse
from pydantic import ValidationError

from app.common.auth import require_not_blocked
from app.models.user import User
from app.models.reply import ReplyUpdate
from app.services import reply_service


router = APIRouter(prefix="/replies", include_in_schema=False)


@router.post("/{reply_id}/edit")
def edit_reply_submit(
    reply_id: int = Path(gt=0),
    content: str = Form(""),
    user: User = Depends(require_not_blocked),
):
    try:
        data = ReplyUpdate(content=content)
    except ValidationError:
        reply = reply_service.get_reply_for_edit(reply_id, user)
        return RedirectResponse(
            url=f"/topics/{reply.topic_id}?reply_error=invalid",
            status_code=303,
        )
    reply = reply_service.update_reply(reply_id, data, user)

    return RedirectResponse(
        url=f"/topics/{reply.topic_id}",
        status_code=303,
    )


@router.post("/{reply_id}/delete")
def delete_reply_submit(
    reply_id: int = Path(gt=0),
    user: User = Depends(require_not_blocked),
):
    reply = reply_service.get_reply(reply_id)
    topic_id = reply.topic_id

    reply_service.delete_reply(reply_id, user)

    return RedirectResponse(
        url=f"/topics/{topic_id}",
        status_code=303,
    )