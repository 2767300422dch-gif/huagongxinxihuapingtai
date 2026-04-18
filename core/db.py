import pymysql

from .config import get_settings


def get_conn():
    return pymysql.connect(**get_settings().platform_db_config)


def query_one(sql: str, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()
    finally:
        conn.close()


def query_all(sql: str, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    finally:
        conn.close()


def execute(sql: str, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount, cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_in_txn(fn):
    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            result = fn(conn, cursor)
        conn.commit()
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
