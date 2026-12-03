from typing import Literal

from app.models.topic import Topic,TopicCreate
from app.repositories import topic_repository
from app.common.exceptions import AppError, NotFoundError, ForbiddenError
from app.common.auth import User


def create_topic(data: TopicCreate, author_id: int) -> Topic:
    if not topic_repository.category_exists(data.category_id):
        raise NotFoundError('Category not found')

    topic_id = topic_repository.create_topic(author_id, data.category_id, data.title, data.content)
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
