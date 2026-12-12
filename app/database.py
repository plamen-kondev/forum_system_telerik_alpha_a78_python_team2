import mariadb
from app import config
from collections.abc import Callable


def _get_connection():
    return mariadb.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
    )


def read_query(sql: str, params: tuple = ()) -> list[tuple]:
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        return list(cursor)


def insert_query(sql: str, params: tuple = ()) -> int:
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor.lastrowid


def update_query(sql: str, params: tuple = ()) -> int:
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount


def execute_transaction(queries: list[tuple[str, tuple]]) -> None:
    with _get_connection() as conn:
        cursor = conn.cursor()

        try:
            for sql, params in queries:
                cursor.execute(sql, params)

            conn.commit()

        except Exception:
            conn.rollback()
            raise


def execute_transaction_with_insert(
    insert_sql: str,
    insert_params: tuple,
    queries_factory: Callable[[int], list[tuple[str, tuple]]],
) -> int:
    with _get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(insert_sql, insert_params)
            inserted_id = cursor.lastrowid

            for sql, params in queries_factory(inserted_id):
                cursor.execute(sql, params)

            conn.commit()
            return inserted_id
        except Exception:
            conn.rollback()
            raise