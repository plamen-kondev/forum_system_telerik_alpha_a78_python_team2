from fastapi import APIRouter, Depends, Path, Query
from pydantic import Field
from app.models.topic import Topic, TopicBestReplyUpdate, TopicCreate, TopicLockUpdate, TopicUpdate
from app.services import topic_service
from app.common.auth import require_admin, require_not_blocked, get_optional_user
from app.models.user import User
from typing import Literal


router = APIRouter(prefix='/api/topics', tags=['Topics'])

@router.post(
    '',
    response_model=Topic,
    status_code=201,
    summary='Create a topic',
    description='Creates a new topic.'
    )
def create(data: TopicCreate, user : User = Depends(require_not_blocked)):
    
    return topic_service.create_topic(data, user.id)


@router.get(
    '/{topic_id}',
    response_model=Topic,
    status_code=200,
    summary='Get a topic',
    description='Get a topic by its unique topic id.'
)
def get_topic_by_id(topic_id : int = Path(gt=0), user: User | None = Depends(get_optional_user)) -> Topic:
    return topic_service.get_topic_by_id(topic_id, user)


@router.get(
    '',
    response_model=list[Topic],
    status_code=200,
    summary='Get public topics',
    description='Get public topics with optional search and category filtering, asc/desc sorting and reply count/created at sorting.'
)
def get_public_topics(search : str | None = None,
                      category_id: int | None = Query(default = None, gt=0),
                      sort_order: Literal['asc', 'desc'] = 'desc',
                      sort_by: Literal['created_at', 'reply_count'] = 'created_at') -> list[Topic]:

    return topic_service.get_public_topics(search, category_id, sort_order, sort_by)

@router.patch(
    '/{topic_id}',
    response_model=Topic,
    status_code=200,
    summary='Update a topic',
    description='Update a topic by title or content'
)
def update_topic(
    data: TopicUpdate,
    topic_id: int = Path(gt=0),
    user: User = Depends(require_not_blocked)
) -> Topic:

    return topic_service.update_topic(topic_id, data, user)


@router.delete(
    '/{topic_id}',
    status_code=204,
    summary='Delete a topic',
    description='Delete a topic by id'
)
def delete_topic(
    topic_id: int = Path(gt=0),
    user: User = Depends(require_not_blocked)
) -> None:
    topic_service.delete_topic(topic_id, user)

@router.patch(
    '/{topic_id}/lock',
    response_model=Topic,
    summary='Lock or unlock a topic',
    description='Allows administrators to lock or unlock a topic. Users cannot reply to locked topics.'
)
def is_locked_topic(
    data: TopicLockUpdate,
    topic_id: int = Path(gt=0),
    user: User = Depends(require_admin)
):
    return topic_service.set_topic_locked(topic_id, data.is_locked, user)


@router.patch(
    '/{topic_id}/best-reply',
    response_model=Topic,
    summary='The best reply.',
    description='Sets the selected reply to be the best reply, chosen by the author.'
)
def set_best_reply(
    data: TopicBestReplyUpdate,
    topic_id: int = Path(gt=0),
    user: User = Depends(require_not_blocked)
):
    return topic_service.set_best_reply(topic_id, data.reply_id, user)