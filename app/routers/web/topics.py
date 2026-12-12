from fastapi import APIRouter, Depends, Path, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from typing import Literal
from pydantic import ValidationError
from app.models.topic import TopicCreate, TopicUpdate
from app.common.auth import get_optional_user, require_admin, require_not_blocked
from app.common.templates import templates
from app.models.user import User
from app.services import topic_service, stats_service, reply_service, tag_service
from app.common.exceptions import BadRequestError
from app.models.reply import ReplyCreate
from app.services import reply_vote_service
# include_in_schema=False -> HTML pages don't show up in the Swagger API docs
router = APIRouter(prefix='/topics', include_in_schema=False)


@router.get(
        '/new',
        response_class=HTMLResponse
)
def create_topic_page(
    request: Request,
    user: User = Depends(require_not_blocked)
):
    return templates.TemplateResponse(
        request,
        'topics/create.html',
        {
            'user': user,
            'categories': stats_service.get_categories(),
            'tags': tag_service.get_all_tags(),
            'errors': {},
            'form': {}
        }
    )

@router.post(
        '/{topic_id}/edit',
        response_class=HTMLResponse
)
def edit_topic_submit(
    request: Request,
    topic_id: int = Path(gt=0),
    title: str = Form(''),
    content: str = Form(''),
    tag_ids: list[int] = Form([]),
    user: User = Depends(require_not_blocked)
):
    topic = topic_service.get_editable_topic(topic_id, user)

    form = {
    'title': title,
    'content': content,
    'tag_ids': [str(tag_id) for tag_id in tag_ids]
}

    try:
        data = TopicUpdate.model_validate({
            'title': title,
            'content': content,
            'tag_ids': tag_ids
        })

    except ValidationError as exc:
        errors = {
            error['loc'][0]: error['msg']
            for error in exc.errors()
        }        
        return templates.TemplateResponse(
            request,
            'topics/edit.html',
            {
                'user': user,
                'topic': topic,
                'errors': errors,
                'tags': tag_service.get_all_tags(),
                'form': form
            },
            status_code=422
        )
    try:
        topic_service.update_topic(topic_id, data, user)
    except BadRequestError as exc:
        return templates.TemplateResponse(
        request,
        'topics/edit.html',
        {
            'user': user,
            'topic': topic,
            'errors': {'tag_ids': str(exc)},
            'tags': tag_service.get_all_tags(),
            'form': form
        },
        status_code=422
    )

    return RedirectResponse(
        url=f'/topics/{topic.id}',
        status_code=303
    )

@router.post(
        '/{topic_id}/delete'
)
def delete_topic_submit(
    topic_id: int = Path(gt=0),
    user: User = Depends(require_not_blocked)
):
    topic_service.delete_topic(topic_id, user)

    return RedirectResponse(
        url='/topics',
        status_code=303
    )



@router.post(
        '/new',
        response_class=HTMLResponse
)
def create_topic_submit(
    request: Request,
    title: str = Form(''),
    content: str = Form(''),
    category_id: str = Form(''),
    tag_ids: list[int] = Form([]),
    user: User = Depends(require_not_blocked)
):
    form = {
        'title': title,
        'content': content,
        'category_id': category_id,
        'tag_ids': [str(tag_id) for tag_id in tag_ids]
    }

    try:
        data = TopicCreate(
            title=title,
            content=content,
            category_id=category_id,
            tag_ids=tag_ids
        )

    except ValidationError as exc:
        errors = {
            error['loc'][0]: error['msg']
            for error in exc.errors()
        }
        return templates.TemplateResponse(
            request,
            'topics/create.html',
            {
                'user': user,
                'categories': stats_service.get_categories(),
                'errors': errors,
                'tags': tag_service.get_all_tags(),
                'form': form
            },
            status_code=422
        )

    try:
        topic = topic_service.create_topic(data, user.id)
    except BadRequestError as exc:
        return templates.TemplateResponse(
        request,
        'topics/create.html',   
        {
            'user': user,
            'categories': stats_service.get_categories(),
            'errors': {'tag_ids': str(exc)},
            'tags': tag_service.get_all_tags(),
            'form': form
        },
        status_code=422
    )

    return RedirectResponse(
        url=f'/topics/{topic.id}',
        status_code=303
    )

@router.get('', response_class=HTMLResponse)
def list_topics(
    request: Request,
    search: str | None = None,
    category: str | None = None,
    sort_by: Literal['created_at', 'reply_count'] = 'created_at',
    sort_order: Literal['asc', 'desc'] = 'desc',
    tag: str | None = None,
    user: User | None = Depends(get_optional_user)
):
    category_id = None
    tag_id = None

    if category:
        try:
            category_id = int(category)
        except ValueError:
            raise BadRequestError('Category must be an integer')

        if category_id <= 0:
            raise BadRequestError('Category must be a positive integer')

    if tag:
        try:
            tag_id = int(tag)
        except ValueError:
            raise BadRequestError('Tag must be an integer')

        if tag_id <= 0:
            raise BadRequestError('Tag must be a positive integer')

    return templates.TemplateResponse(
        request,
        'topics/list.html',
        {
            'user': user,
            'topics': topic_service.get_public_topic_previews(
                search=search,
                category_id=category_id,
                sort_order=sort_order,
                sort_by=sort_by,
                tag_id=tag_id
            ),
            'categories': stats_service.get_categories(),
            'tags': tag_service.get_all_tags(),
            'search': search,
            'selected_category': category_id,
            'selected_tag': tag_id,
            'sort_by': sort_by,
            'sort_order': sort_order
        },
    )

@router.get('/{topic_id}', response_class=HTMLResponse)
def topic_detail(
    request: Request,
    topic_id: int = Path(gt=0),
    user: User | None = Depends(get_optional_user)
):
    topic = topic_service.get_topic_detail(topic_id, user)
    replies = reply_service.get_reply_previews(topic_id, user)

    reply_votes = {
        reply.id: reply_vote_service.get_vote_summary(reply.id, user)
        for reply in replies
    }

    return templates.TemplateResponse(
        request,
        'topics/detail.html',
        {
            'user': user,
            'topic': topic,
            'replies': replies,
            'reply_votes': reply_votes,
        }
    )

@router.get(
    '/{topic_id}/edit',
    response_class=HTMLResponse
)
def edit_topic_page(
    request: Request,
    topic_id: int = Path(gt=0),
    user: User = Depends(require_not_blocked)
):
    topic = topic_service.get_editable_topic(topic_id, user)

    return templates.TemplateResponse(
        request,
        'topics/edit.html',
        {
            'user': user,
            'topic': topic,
            'errors': {},
            'tags': tag_service.get_all_tags(),
            'form': 
            {
                'title': topic.title,
                'tag_ids': [str(tag.id) for tag in topic.tags],
                'content': topic.content
            }
        }
    )

@router.post('/{topic_id}/lock')
def set_topic_locked_submit(
    topic_id: int = Path(gt=0),
    is_locked: bool = Form(...),
    user: User = Depends(require_admin)
):
    topic_service.set_topic_locked(topic_id, is_locked, user)

    return RedirectResponse(
        url=f'/topics/{topic_id}',
        status_code=303
    )


@router.post("/{topic_id}/replies")
def create_reply_submit(
    topic_id: int = Path(gt=0),
    content: str = Form(""),
    user: User = Depends(require_not_blocked),
):
    data = ReplyCreate(content=content)
    reply_service.create_reply(topic_id, data, user)

    return RedirectResponse(
        url=f"/topics/{topic_id}",
        status_code=303,
    )


@router.post(
    '/{topic_id}/best-reply'
)
def set_best_reply(
    topic_id:int,
    reply_id: int | None = Form(None),
    user: User= Depends(require_not_blocked)
):
    topic_service.set_best_reply(topic_id, reply_id, user)

    return RedirectResponse(
        url=f'/topics/{topic_id}',
        status_code=303
    )