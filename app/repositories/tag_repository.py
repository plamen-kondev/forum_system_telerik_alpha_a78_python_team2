from app.database import read_query, insert_query, update_query
from app.models.tag import Tag, TagRequest


def get_all_tags() -> list[Tag]:
    rows = read_query(
        """
        SELECT id, name, created_at
        FROM tags
        ORDER BY name
        """
    )
    return [
        Tag(id=id, name=name, created_at=created_at)
        for id, name, created_at in rows
    ]


def get_tag_by_id(tag_id: int) -> Tag | None:
    rows = read_query(
        """
        SELECT id, name, created_at
        FROM tags
        WHERE id = ?
        """,
        (tag_id,),
    )

    if not rows:
        return None

    id, name, created_at = rows[0]
    return Tag(id=id, name=name, created_at=created_at)


def get_tags_by_ids(tag_ids: list[int]) -> list[Tag]:
    if not tag_ids:
        return []

    placeholders = ", ".join("?" for _ in tag_ids)

    rows = read_query(
        f"""
        SELECT id, name, created_at
        FROM tags
        WHERE id IN ({placeholders})
        ORDER BY name
        """,
        tuple(tag_ids),
    )

    return [
        Tag(id=id, name=name, created_at=created_at)
        for id, name, created_at in rows
    ]


def create_tag(name: str) -> int:
    return insert_query(
        "INSERT INTO tags (name) VALUES (?)",
        (name,),
    )


def delete_tag(tag_id: int) -> int:
    return update_query(
        "DELETE FROM tags WHERE id = ?",
        (tag_id,),
    )


def create_tag_request(name: str, user_id: int) -> int:
    return insert_query(
        """
        INSERT INTO tag_requests (name, requested_by)
        VALUES (?, ?)
        """,
        (name, user_id),
    )


def get_tag_request_by_id(request_id: int) -> TagRequest | None:
    rows = read_query(
        """
        SELECT id, name, requested_by, status,
               reviewed_by, created_at, reviewed_at
        FROM tag_requests
        WHERE id = ?
        """,
        (request_id,),
    )

    if not rows:
        return None

    return TagRequest(
        id=rows[0][0],
        name=rows[0][1],
        requested_by=rows[0][2],
        status=rows[0][3],
        reviewed_by=rows[0][4],
        created_at=rows[0][5],
        reviewed_at=rows[0][6],
    )


def get_pending_tag_requests() -> list[TagRequest]:
    rows = read_query(
        """
        SELECT id, name, requested_by, status,
               reviewed_by, created_at, reviewed_at
        FROM tag_requests
        WHERE status = 'pending'
        ORDER BY created_at
        """
    )

    return [
        TagRequest(
            id=row[0],
            name=row[1],
            requested_by=row[2],
            status=row[3],
            reviewed_by=row[4],
            created_at=row[5],
            reviewed_at=row[6],
        )
        for row in rows
    ]


def review_tag_request(
    request_id: int,
    admin_id: int,
    status: str,
) -> int:
    return update_query(
        """
        UPDATE tag_requests
        SET status = ?,
            reviewed_by = ?,
            reviewed_at = CURRENT_TIMESTAMP
        WHERE id = ? AND status = 'pending'
        """,
        (status, admin_id, request_id),
    )


def tag_exists(name: str) -> bool:
    rows = read_query(
        "SELECT 1 FROM tags WHERE LOWER(name) = LOWER(?)",
        (name,),
    )
    return bool(rows)


def pending_request_exists(name: str) -> bool:
    rows = read_query(
        """
        SELECT 1 FROM tag_requests
        WHERE LOWER(name) = LOWER(?)
          AND status = 'pending'
        """,
        (name,),
    )
    return bool(rows)


def get_topic_tags(topic_id: int) -> list[Tag]:
    rows = read_query(
        """
        SELECT t.id, t.name, t.created_at
        FROM tags t
        JOIN topic_tags tt ON tt.tag_id = t.id
        WHERE tt.topic_id = ?
        ORDER BY t.name
        """,
        (topic_id,),
    )

    return [
        Tag(id=id, name=name, created_at=created_at)
        for id, name, created_at in rows
    ]