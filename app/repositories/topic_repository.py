from typing import Literal

from app.database import read_query, insert_query, update_query
from app.models.topic import Topic

_TOPIC_COLUMNS = 'id, author_id, category_id, title, content, is_locked, is_private, best_reply_id, created_at, updated_at'

def _first_or_none(rows: list[tuple]) -> Topic | None:
    return Topic.from_row(rows[0]) if rows else None

def create_topic(author_id: int, category_id: int, title: str, content: str) -> int:

    return insert_query(
    '''INSERT INTO topics (author_id, category_id, title, content)
        VALUES (?, ?, ?, ?)''',
        (author_id, category_id, title, content)
    )


def get_topic_by_id(topic_id: int) -> Topic | None:
    rows = read_query(f'SELECT {_TOPIC_COLUMNS} FROM topics where id = ?', (topic_id,))
    return _first_or_none(rows)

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
    return [Topic.from_row(row) for row in rows]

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