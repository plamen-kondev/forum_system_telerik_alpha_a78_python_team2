from app.database import read_query
from app.models.home import TopicPreview


# Shared SELECT for both lists. The reply count is a subquery, so it always counts
# every reply in the topic, not only the rows matched by a JOIN.
_PREVIEW_COLUMNS = """t.id, t.title, u.username, c.name, t.created_at, t.is_private, t.is_locked,
       (SELECT COUNT(*) FROM replies r WHERE r.topic_id = t.id)"""

def _to_previews(rows) -> list[TopicPreview]:
    return [
        TopicPreview(
            id=id,
            title=title,
            author_username=username,
            category_name=category,
            created_at=created_at,
            is_private=bool(is_private),
            is_locked=bool(is_locked),
            reply_count=reply_count,
        )
        for id, title, username, category, created_at, is_private, is_locked, reply_count in rows
    ]

def get_topics_by_author(user_id: int) -> list[TopicPreview]:
    # All topics the user wrote, private ones too (only the owner sees this list)
    rows = read_query(
        f"""select {_PREVIEW_COLUMNS}
            from topics t
            join users u on u.id = t.author_id
            join categories c on c.id = t.category_id
            where t.author_id = ?
            order by t.created_at desc, t.id desc""",
        (user_id,),
    )
    return _to_previews(rows)

def get_participated_topics(user_id: int) -> list[TopicPreview]:
    # Topics where the user replied at least once but is not the author,
    # newest reply of the user first
    rows = read_query(
        f"""select {_PREVIEW_COLUMNS}
            from topics t
            join users u on u.id = t.author_id
            join categories c on c.id = t.category_id
            join replies mine on mine.topic_id = t.id and mine.author_id = ?
            where t.author_id <> ?
            group by t.id, t.title, u.username, c.name, t.created_at, t.is_private, t.is_locked
            order by max(mine.created_at) desc, t.id desc""",
        (user_id, user_id),
    )
    return _to_previews(rows)