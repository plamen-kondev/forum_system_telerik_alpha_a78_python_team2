from typing import Literal

from app.database import read_query, insert_query, update_query, execute_transaction, execute_transaction_with_insert
from app.models.topic import Topic, TopicDetail
from app.models.home import TopicPreview
from app.models.tag import Tag
from app.common.exceptions import BadRequestError

_TOPIC_COLUMNS = 'id, author_id, category_id, title, content, is_locked, is_private, best_reply_id, created_at, updated_at'

def _first_or_none(rows: list[tuple]) -> Topic | None:
    return Topic.from_row(rows[0]) if rows else None


def create_topic(author_id: int, category_id: int, title: str, content: str) -> int:

    return insert_query(
    '''INSERT INTO topics (author_id, category_id, title, content)
        VALUES (?, ?, ?, ?)''',
        (author_id, category_id, title, content)
    )


def create_topic_with_tags(
    author_id: int,
    category_id: int,
    title: str,
    content: str,
    tag_ids: list[int]
) -> int:
    if not 1 <= len(tag_ids) <= 8:
        raise BadRequestError("A topic must have between 1 and 8 tags")

    def tag_queries(topic_id: int) -> list[tuple[str, tuple]]:
        return [
            (
                'INSERT INTO topic_tags (topic_id, tag_id) VALUES (?, ?)',
                (topic_id, tag_id)
            )
            for tag_id in tag_ids
        ]

    return execute_transaction_with_insert(
        '''INSERT INTO topics (author_id, category_id, title, content)
           VALUES (?, ?, ?, ?)''',
        (author_id, category_id, title, content),
        tag_queries
    )


def get_topic_by_id(topic_id: int) -> Topic | None:
    rows = read_query(
        f'SELECT {_TOPIC_COLUMNS} FROM topics WHERE id = ?',
        (topic_id,)
    )

    topic = _first_or_none(rows)

    if topic is None:
        return None

    topic.tags = get_topic_tags(topic_id)
    return topic


def category_exists(category_id: int) -> bool:
    rows = read_query('SELECT 1 from categories where id = ?', (category_id,))
    return bool(rows)

def is_topic_member(topic_id : int, user_id: int) -> bool:
    rows = read_query('SELECT 1 from topic_members where user_id = ? AND topic_id = ?', (user_id, topic_id))
    return bool(rows)

def get_public_topics(
                    search : str | None = None,
                    category_id: int | None = None,
                    sort_order: Literal['asc','desc'] = 'desc',
                    sort_by: Literal['created_at', 'reply_count'] = 'created_at') -> list[Topic]:

    sql = f'SELECT {_TOPIC_COLUMNS} FROM topics WHERE is_private = 0'
    params = []
    # filtering by search/category
    if search:
        pattern = f'%{search}%'
        sql += ' AND (title LIKE ? OR content LIKE ?)'
        params.extend([pattern, pattern])
    if category_id is not None:
        sql += ' AND category_id = ?'
        params.append(category_id)

    # sorting by reply count/created at
    if sort_by == 'reply_count':
        sql +='''
            ORDER BY (
                SELECT COUNT(*)
                FROM replies
                WHERE replies.topic_id = topics.id
            )
        '''
    else:
        sql += ' ORDER BY created_at'
    # sorting by asc/desc
    if sort_order == 'asc':
        sql += ' ASC'
    else:
        sql += ' DESC'
        
    rows = read_query(sql, tuple(params))

    topics = [Topic.from_row(row) for row in rows]

    for topic in topics:
        topic.tags = get_topic_tags(topic.id)

    return topics


def update_topic(
        topic_id: int,
        title: str | None = None,
        content: str | None = None
    ) -> int:
    updates = []
    params = []

    if title is not None:
        updates.append('title = ?')
        params.append(title)
    if content is not None:
        updates.append('content = ?')
        params.append(content)
    if not updates:
        return 0
    
    sql = f'UPDATE topics SET {', '.join(updates)} WHERE id = ?'
    params.append(topic_id)
    return update_query(sql, tuple(params))

def delete_topic(
        topic_id: int
) -> int:

    sql = 'DELETE FROM topics WHERE id = ?'
    return update_query(sql, (topic_id,))


def get_public_previews(
        search: str | None = None,
        category_id: int | None = None,
        sort_order: Literal['asc', 'desc'] = 'desc',
        sort_by: Literal['created_at', 'reply_count'] = 'created_at',
        tag_id: int | None = None
) -> list[TopicPreview]:

    sql = """
        SELECT t.id, t.title, u.username, c.name,
               t.created_at, COUNT(r.id), t.is_locked
        FROM topics t
        JOIN users u ON u.id = t.author_id
        JOIN categories c ON c.id = t.category_id
        LEFT JOIN replies r ON r.topic_id = t.id
        WHERE t.is_private = FALSE
    """

    params = []

    if search:
        pattern = f'%{search}%'
        sql += ' AND (t.title LIKE ? OR t.content LIKE ?)'
        params.extend([pattern, pattern])

    if category_id is not None:
        sql += ' AND t.category_id = ?'
        params.append(category_id)

    if tag_id is not None:
        sql += """
            AND EXISTS (
                SELECT 1
                FROM topic_tags tt
                WHERE tt.topic_id = t.id
                  AND tt.tag_id = ?
            )
        """
        params.append(tag_id)

    sql += """
        GROUP BY t.id, t.title, u.username, c.name,
                 t.created_at, t.is_locked
    """

    if sort_by == 'reply_count':
        sql += ' ORDER BY COUNT(r.id)'
    else:
        sql += ' ORDER BY t.created_at'

    if sort_order == 'asc':
        sql += ' ASC'
    else:
        sql += ' DESC'

    sql += ', t.id DESC'

    rows = read_query(sql, tuple(params))

    return [
        TopicPreview(
            id=id,
            title=title,
            author_username=username,
            category_name=category,
            created_at=created_at,
            reply_count=reply_count,
            is_locked=bool(is_locked)
        )
        for id, title, username, category, created_at,
            reply_count, is_locked in rows
    ]


def get_topic_detail(topic_id: int) -> TopicDetail | None:
    rows = read_query(
        """
        SELECT t.id, t.author_id, t.category_id,
               t.title, t.content, t.is_locked,
               t.is_private, t.best_reply_id,
               t.created_at, t.updated_at,
               u.username, c.name
        FROM topics t
        JOIN users u ON u.id = t.author_id
        JOIN categories c ON c.id = t.category_id
        WHERE t.id = ?
        """,
        (topic_id,)
    )

    if not rows:
        return None

    row = rows[0]
    topic = Topic.from_row(row[:10])
    topic.tags = get_topic_tags(topic_id)

    return TopicDetail(
        **topic.model_dump(),
        author_username=row[10],
        category_name=row[11]
    )


def set_topic_locked(topic_id: int, is_locked: bool) -> int:
    sql = 'UPDATE topics SET is_locked = ? WHERE id = ?'
    return update_query(sql, (is_locked, topic_id))


def set_topic_tags(topic_id: int, tag_ids: list[int]) -> None:
    if not 1 <= len(tag_ids) <= 8:
        raise BadRequestError("A topic must have between 1 and 8 tags")

    queries = [
        (
            'DELETE FROM topic_tags WHERE topic_id = ?',
            (topic_id,)
        )
    ]

    for tag_id in tag_ids:
        queries.append((
            'INSERT INTO topic_tags (topic_id, tag_id) VALUES (?, ?)',
            (topic_id, tag_id)
        ))

    execute_transaction(queries)


def get_topic_tags(topic_id: int) -> list[Tag]:
    rows = read_query(
        """
        SELECT t.id, t.name, t.created_at
        FROM tags t
        JOIN topic_tags tt ON tt.tag_id = t.id
        WHERE tt.topic_id = ?
        ORDER BY t.name
        """,
        (topic_id,)
    )

    return [
        Tag(id=id, name=name, created_at=created_at)
        for id, name, created_at in rows
    ]

def set_best_reply(
        topic_id: int,
        reply_id: int | None
) -> int:
    sql = 'UPDATE topics SET best_reply_id = ? WHERE id = ?'

    return update_query(sql, (reply_id, topic_id))
    