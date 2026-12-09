from app.database import insert_query, read_query
from app.models.notification import NotificationSettings, NotificationType

def create(user_id: int, type: NotificationType, message: str, link: str) -> int:
    return insert_query(
        "insert into notifications (user_id, type, message, link) VALUES (?, ?, ?, ?)",
        (user_id, type.value, message, link),
    )

def get_reply_author_ids(topic_id: int) -> list[int]:
    # Everyone who has replied in the topic, each user once
    rows = read_query(
        "select distinct author_id from replies where topic_id = ?",
        (topic_id,),
    )
    return [author_id for (author_id,) in rows]

def get_settings(user_id: int) -> NotificationSettings | None:
    rows = read_query(
        "select notify_own_topics, notify_joined_topics from notification_settings where user_id = ?",
        (user_id,),
    )
    if not rows:
        return None
    own, joined = rows[0]
    return NotificationSettings(notify_own_topics=bool(own), notify_joined_topics=bool(joined))