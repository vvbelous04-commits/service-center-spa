from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

import config

# Пул соединений с базой: открытие нового соединения с PostgreSQL занимает
# около 70–100 мс, поэтому соединения не закрываются после запроса,
# а возвращаются в пул и используются повторно.
pool = None


def get_pool():
    """Пул соединений; создаётся при первом обращении к базе."""
    global pool
    if pool is None:
        pool = ThreadedConnectionPool(
            1, 10,
            host=config.DB_HOST,
            port=config.DB_PORT,
            dbname=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
        )
    return pool


def close_pool():
    """Закрывает все соединения пула (нужно тестам при пересоздании базы)."""
    global pool
    if pool is not None:
        pool.closeall()
        pool = None


def query(sql, params=(), fetch='all'):
    """Выполняет SQL-запрос с параметрами (защита от SQL-инъекций).

    fetch='all'  — вернуть список строк (словари),
    fetch='one'  — вернуть одну строку (словарь) или None,
    fetch='none' — ничего не возвращать (INSERT/UPDATE/DELETE).
    """
    conn = get_pool().getconn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            result = None
            if fetch == 'all':
                result = cur.fetchall()
            elif fetch == 'one':
                result = cur.fetchone()
            conn.commit()
            return result
    except Exception:
        # при ошибке отменяем незавершённую транзакцию, чтобы соединение можно было использовать дальше
        if not conn.closed:
            conn.rollback()
        raise
    finally:
        # разорванное соединение пул закрывает, а не выдаёт повторно
        get_pool().putconn(conn, close=bool(conn.closed))
