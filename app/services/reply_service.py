import logging
from app.common.exceptions import (
    ForbiddenError,
    NotFoundError,
    BadRequestError,
)
from app.models.reply import Reply, ReplyCreate, ReplyPreview, ReplyUpdate
from app.models.user import User
from app.repositories import reply_repository
from app.services import notification_service, topic_service

logger = logging.getLogger(__name__)



def get_replies(
    topic_id: int,
    user: User | None = None
) -> list[Reply]:
    topic_service.get_topic_by_id(topic_id, user)
    return reply_repository.get_by_topic(topic_id)


def get_reply(reply_id: int) -> Reply:
    reply = reply_repository.get_by_id(reply_id)

    if reply is None:
        raise NotFoundError("Reply not found")

    return reply


def get_reply_for_edit(reply_id: int, user: User) -> Reply:
    reply = get_reply(reply_id)
    topic = topic_service.get_topic_by_id(reply.topic_id, user)

    if topic.is_locked:
        raise BadRequestError(
            "Replies in a locked topic cannot be edited"
        )

    if reply.author_id != user.id:
        raise ForbiddenError("You can only edit your own replies")

    return reply


def create_reply(topic_id: int, data: ReplyCreate, user: User) -> Reply:
    topic = topic_service.get_topic_by_id(topic_id, user)
    _ensure_topic_not_locked(topic_id, user)

    reply_id = reply_repository.create(
        topic_id=topic_id,
        author_id=user.id,
        content=data.content,
    )

    reply = get_reply(reply_id)
    _notify_about_reply(topic, reply, user)
    return reply


def _notify_about_reply(topic, reply: Reply, user: User) -> None:
    # The reply is already saved; a failing notification must never undo that or show an error
    try:
        notification_service.notify_new_reply(topic, reply, user)
    except Exception:
        logger.exception("Could not create notifications for reply %s", reply.id)



def update_reply(reply_id: int, data: ReplyUpdate, user: User) -> Reply:
    reply = get_reply(reply_id)

    topic = topic_service.get_topic_by_id(reply.topic_id, user)

    if topic.is_locked:
        raise BadRequestError(
            "Replies in a locked topic cannot be edited"
        )

    if reply.author_id != user.id:
        raise ForbiddenError("You can only edit your own replies")

    reply_repository.update(reply_id, data.content)

    return get_reply(reply_id)


def delete_reply(reply_id: int, user: User) -> None:
    reply = get_reply(reply_id)

    # Verify that the user can access the parent topic
    topic_service.get_topic_by_id(reply.topic_id, user)

    if reply.author_id != user.id and not user.is_admin:
        raise ForbiddenError("You can only delete your own replies")

    reply_repository.delete(reply_id)


def _ensure_topic_not_locked(topic_id: int, user: User) -> None:
    topic = topic_service.get_topic_by_id(topic_id, user)

    if topic.is_locked:
        raise BadRequestError(
            "This topic is locked and cannot receive replies"
        )


def get_reply_previews(topic_id: int, user: User | None) -> list[ReplyPreview]:
    topic_service.get_topic_by_id(topic_id, user)
    return reply_repository.get_previews_by_topic(topic_id)