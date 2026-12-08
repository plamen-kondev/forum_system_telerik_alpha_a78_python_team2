from fastapi import APIRouter, Depends, Path, Request
from fastapi.responses import HTMLResponse

from app.common.auth import get_optional_user
from app.common.templates import templates
from app.models.user import User
from app.services import topic_service, stats_service, reply_service

# include_in_schema=False -> HTML pages don't show up in the Swagger API docs
router = APIRouter(prefix='/topics', include_in_schema=False)


@router.get("", response_class=HTMLResponse)
def list_topics(request: Request, user: User | None = Depends(get_optional_user)):
    return templates.TemplateResponse(
        request,
        "topics/list.html",
        {
            "user": user,
            "topics": topic_service.get_public_topic_previews(),
            "categories": stats_service.get_categories(),
        },
    )


@router.get('/{topic_id}', response_class=HTMLResponse)
def topic_detail(request: Request, topic_id: int = Path(gt=0), user: User | None = Depends(get_optional_user)):
    topic = topic_service.get_topic_detail(topic_id, user)
    replies = reply_service.get_reply_previews(topic_id, user)
    
    return templates.TemplateResponse(
        request,
        'topics/detail.html',
        {
            'user': user,
            'topic': topic,
            'replies': replies
        }
    )