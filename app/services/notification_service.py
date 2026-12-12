from app.common.exceptions import NotFoundError
from app.models.notification import Notification, NotificationSettings, NotificationType
from app.models.reply import Reply
from app.models.topic import Topic
from app.models.user import User
from app.repositories import notification_repository


def get_settings(user: User) -> NotificationSettings:
    return _settings_for(user.id)


def update_settings(user: User, settings: NotificationSettings) -> NotificationSettings:
    notification_repository.save_settings(user.id, settings)
    return settings


def notify_new_reply(topic: Topic, reply: Reply, replier: User) -> int:
    """Create notifications for a new reply. Returns how many were created."""
    link = f"/topics/{topic.id}"
    created = 0

    # 1.The topic author, unless they wrote the reply themselves
    if topic.author_id != replier.id and _settings_for(topic.author_id).notify_own_topics:
        notification_repository.create(
            topic.author_id,
            NotificationType.REPLY,
            f'{replier.username} replied to your take "{topic.title}"',
            link,
        )
        created += 1

    # 2.Everyone who replied before - except the replier and the author (already handled above)
    for user_id in notification_repository.get_reply_author_ids(topic.id):
        if user_id in (replier.id, topic.author_id):
            continue
        if _settings_for(user_id).notify_joined_topics:
            notification_repository.create(
                user_id,
                NotificationType.REPLY,
                f'{replier.username} replied in "{topic.title}"',
                link,
            )
            created += 1
    return created

def notify_best_reply(
        topic: Topic,
        reply: Reply,
        user: User
) -> None:
    if reply.author_id == user.id:
        return

    if not _settings_for(reply.author_id).notify_joined_topics:
        return

    notification_repository.create(
        reply.author_id,
        NotificationType.REPLY,
        f'{user.username} selected your argument as the Most Convincing Argument in "{topic.title}".',
        f"/topics/{topic.id}"
    )

def get_unread_count(user: User) -> int:
    return notification_repository.count_unread(user.id)


def get_recent(user: User, limit: int = 10) -> list[Notification]:
    return notification_repository.get_recent(user.id, limit)


def mark_read(user: User, notification_id: int) -> Notification | None:
    notification = notification_repository.get_by_id(notification_id)
    # Someone else's notification looks exactly like a missing one,
    # so nobody can find out which ids exist
    if notification is None or notification.user_id != user.id:
        raise NotFoundError("Notification not found")
    notification_repository.mark_read(notification_id)
    return notification_repository.get_by_id(notification_id)


def mark_all_read(user: User) -> int:
    return notification_repository.mark_all_read(user.id)

def _settings_for(user_id: int) -> NotificationSettings:
    # No saved row means the default settings are on
    return notification_repository.get_settings(user_id) or NotificationSettings()