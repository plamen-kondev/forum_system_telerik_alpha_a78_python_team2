from app.models.notification import NotificationSettings, NotificationType
from app.models.reply import Reply
from app.models.topic import Topic
from app.models.user import User
from app.repositories import notification_repository


def get_settings(user: User) -> NotificationSettings:
    return _settings_for(user.id)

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

def _settings_for(user_id: int) -> NotificationSettings:
    # No saved row means the default settings are on
    return notification_repository.get_settings(user_id) or NotificationSettings()