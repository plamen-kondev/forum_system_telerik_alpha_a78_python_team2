from typing import Literal
import logging
from app.models.home import TopicPreview
from app.models.reply import Reply
from app.models.topic import Topic,TopicCreate, TopicDetail, TopicUpdate
from app.repositories import reply_repository, topic_repository
from app.common.exceptions import AppError, NotFoundError, ForbiddenError, BadRequestError
from app.common.auth import User
from app.repositories import tag_repository
from app.services import notification_service

logger = logging.getLogger(__name__)

def create_topic(data: TopicCreate, author_id: int) -> Topic:
    if not topic_repository.category_exists(data.category_id):
        raise NotFoundError('Category not found')

    tags = tag_repository.get_tags_by_ids(data.tag_ids)

    if len(tags) != len(data.tag_ids):
        raise BadRequestError('One or more selected tags do not exist')


    topic_id = topic_repository.create_topic_with_tags(
        author_id,
        data.category_id,
        data.title,
        data.content,
        data.tag_ids
    )
    topic = topic_repository.get_topic_by_id(topic_id)
    if topic is None:
        raise AppError('Failed to retrieve newly created topic')
    
    return topic

def get_topic_by_id(topic_id : int , user : User | None) -> Topic:
    topic = topic_repository.get_topic_by_id(topic_id)
    if topic is None:
        raise NotFoundError('Topic not found')

    if not topic.is_private:
        return topic

    if user is None:
        raise ForbiddenError('Access Denied')

    if (
        user.is_admin
        or topic.author_id == user.id
        or topic_repository.is_topic_member(topic.id, user.id)
        ):
            return topic

    raise ForbiddenError('Access Denied')


def get_public_topics(
                    search: str | None = None,
                    category_id: int | None = None,
                    sort_order: Literal['asc', 'desc'] = 'desc',
                    sort_by: Literal['created_at', 'reply_count'] = 'created_at') -> list[Topic]:

    return topic_repository.get_public_topics(search, category_id, sort_order, sort_by)

def update_topic(
        topic_id: int,
        data: TopicUpdate,
        user: User
) -> Topic:
    topic = get_editable_topic(topic_id, user)

    if data.title is None and data.content is None and data.tag_ids is None:
        raise BadRequestError('No fields provided for update')

    if data.tag_ids is not None:
        tags = tag_repository.get_tags_by_ids(data.tag_ids)

        if len(tags) != len(data.tag_ids):
            raise BadRequestError('One or more selected tags do not exist')

        topic_repository.set_topic_tags(topic.id, data.tag_ids)

    topic_repository.update_topic(topic.id, data.title, data.content)

    return get_topic_by_id(topic_id, user)

def get_editable_topic(topic_id: int, user: User) -> Topic:

    topic = get_topic_by_id(topic_id, user)

    if topic.author_id != user.id:
        raise ForbiddenError('You can only edit your own topics.')
    if topic.is_locked:
        raise ForbiddenError('Cannot edit a locked topic.')

    return topic

def delete_topic(
        topic_id: int,
        user: User
) -> None:
    topic = get_topic_by_id(topic_id, user)

    if user.id != topic.author_id and not user.is_admin:
        raise ForbiddenError('You cannot delete another authors topic.')

    topic_repository.delete_topic(topic_id)


def get_public_topic_previews(
        search: str | None = None,
        category_id: int | None = None,
        sort_order: Literal['asc', 'desc'] = 'desc',
        sort_by: Literal['created_at', 'reply_count'] = 'created_at',
        tag_id: int | None = None
) -> list[TopicPreview]:

    return topic_repository.get_public_previews(
        search=search,
        category_id=category_id,
        sort_order=sort_order,
        sort_by=sort_by,
        tag_id=tag_id
    )

def get_topic_detail(topic_id: int, user: User | None ) -> TopicDetail:
    get_topic_by_id(topic_id, user)

    topic = topic_repository.get_topic_detail(topic_id)

    if topic is None:
        raise NotFoundError('Topic is not found')

    return topic

def set_topic_locked(
        topic_id: int,
        is_locked: bool,
        user: User
):
    if not user.is_admin:
        raise ForbiddenError(
            'Only an administrator can lock topics.'
        )
    get_topic_by_id(topic_id, user) # We use this to verify that the topic exists before attempting to update it
    topic_repository.set_topic_locked(topic_id, is_locked)
    
    return get_topic_by_id(topic_id, user)


def set_best_reply(
        topic_id: int,
        reply_id: int | None,
        user: User
) -> Topic:
    topic = get_editable_topic(topic_id, user)
    
    if reply_id is not None:
        reply = reply_repository.get_by_id(reply_id)

        if reply is None:
            raise NotFoundError('Reply does not exist.')

        if reply.topic_id != topic.id:
            raise BadRequestError('Reply belongs to another topic.')

    topic_repository.set_best_reply(topic_id, reply_id)
    if reply_id is not None and reply_id != topic.best_reply_id:
        _notify_best_reply(topic, reply, user)
        
    return get_topic_by_id(topic_id, user)

def _notify_best_reply(
        topic: Topic,
        reply: Reply,
        user: User
) -> None:
    try:
        notification_service.notify_best_reply(topic, reply, user)
    except Exception:
        logger.exception('Could not create notifications for best reply %s', reply.id)