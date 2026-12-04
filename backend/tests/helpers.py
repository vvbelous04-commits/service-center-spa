"""Общие функции для интеграционных тестов.

Тесты работают с отдельной базой service_center_test, рабочая база не меняется.
Перед каждым набором тестов база создаётся заново из миграции и seed.sql.
"""
import os

# имя тестовой базы задаётся до импорта config и app
os.environ['DB_NAME'] = 'service_center_test'

import psycopg2

import config
import db
from app import app

TEST_DB = 'service_center_test'
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ADMIN = ('admin@example.com', 'admin123')
EMPLOYEE = ('petrov@example.com', 'user123')
INACTIVE = ('novikov@example.com', 'new123')


def read_sql(name):
    with open(os.path.join(BACKEND_DIR, name), encoding='utf-8') as f:
        return f.read()


def reset_test_db():
    """Пересоздаёт тестовую базу: миграция + тестовые данные."""
    # соединения пула со старой базой больше не нужны
    db.close_pool()
    conn = psycopg2.connect(host=config.DB_HOST, port=config.DB_PORT, dbname='postgres',
                            user=config.DB_USER, password=config.DB_PASSWORD)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f'DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)')
        cur.execute(f"CREATE DATABASE {TEST_DB} ENCODING 'UTF8' TEMPLATE template0")
    conn.close()

    conn = psycopg2.connect(host=config.DB_HOST, port=config.DB_PORT, dbname=TEST_DB,
                            user=config.DB_USER, password=config.DB_PASSWORD)
    with conn, conn.cursor() as cur:
        cur.execute(read_sql('migrations/001_create_tables.sql'))
        cur.execute(read_sql('seed.sql'))
    conn.close()


class ApiClient:
    """Тестовый клиент Flask, который сам передаёт CSRF-токен."""

    def __init__(self):
        self.client = app.test_client()
        self.csrf = self.client.get('/api/auth/me').get_json()['csrf_token']

    def request(self, method, url, data=None):
        headers = {} if method == 'GET' else {'X-CSRF-Token': self.csrf}
        return self.client.open(url, method=method, json=data, headers=headers)

    def get(self, url):
        return self.request('GET', url)

    def post(self, url, data=None):
        return self.request('POST', url, data)

    def put(self, url, data=None):
        return self.request('PUT', url, data)

    def delete(self, url):
        return self.request('DELETE', url)

    def login(self, account):
        response = self.post('/api/auth/login', {'email': account[0], 'password': account[1]})
        if response.status_code == 200:
            self.csrf = response.get_json()['csrf_token']
        return response
