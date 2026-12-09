from app.database import insert_query, read_query, update_query
from app.models.notification import Notification, NotificationSettings, NotificationType


def create(user_id: int, type: NotificationType, message: str, link: str) -> int:
    return insert_query(
        "INSERT INTO notifications (user_id, type, message, link) VALUES (?, ?, ?, ?)",
        (user_id, type.value, message, link),
    )


def get_reply_author_ids(topic_id: int) -> list[int]:
    # Everyone who has replied in the topic, each user once
    rows = read_query(
        "SELECT DISTINCT author_id FROM replies WHERE topic_id = ?",
        (topic_id,),
    )
    return [author_id for (author_id,) in rows]


def get_settings(user_id: int) -> NotificationSettings | None:
    rows = read_query(
        "SELECT notify_own_topics, notify_joined_topics FROM notification_settings WHERE user_id = ?",
        (user_id,),
    )
    if not rows:
        return None
    own, joined = rows[0]
    return NotificationSettings(notify_own_topics=bool(own), notify_joined_topics=bool(joined))


# The last column is computed: seconds between created_at and the database's NOW()
_COLUMNS = "id, user_id, type, message, link, is_read, created_at, TIMESTAMPDIFF(SECOND, created_at, NOW())"

def count_unread(user_id: int) -> int:
    rows = read_query(
        "SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = FALSE",
        (user_id,),
    )
    return rows[0][0]


def get_recent(user_id: int, limit: int) -> list[Notification]:
    # Newest first; id breaks ties when two were created in the same second
    rows = read_query(
        f"SELECT {_COLUMNS} FROM notifications WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT ?",
        (user_id, limit),
    )
    return [Notification.from_row(row) for row in rows]


def get_by_id(notification_id: int) -> Notification | None:
    rows = read_query(f"SELECT {_COLUMNS} FROM notifications WHERE id = ?", (notification_id,))
    return Notification.from_row(rows[0]) if rows else None


def mark_read(notification_id: int) -> int:
    return update_query("UPDATE notifications SET is_read = TRUE WHERE id = ?", (notification_id,))


def mark_all_read(user_id: int) -> int:
    return update_query(
        "UPDATE notifications SET is_read = TRUE WHERE user_id = ? AND is_read = FALSE",
        (user_id,),
    )



def save_settings(user_id: int, settings: NotificationSettings) -> None:
    # Insert the row the first time, update it every time after that
    insert_query(
        """INSERT INTO notification_settings (user_id, notify_own_topics, notify_joined_topics)
           VALUES (?, ?, ?)
           ON DUPLICATE KEY UPDATE
               notify_own_topics = VALUES(notify_own_topics),
               notify_joined_topics = VALUES(notify_joined_topics)""",
        (user_id, settings.notify_own_topics, settings.notify_joined_topics),
    )