# Сервисный центр — курсовой проект

Одностраничное веб-приложение (SPA) для автоматизации работы сервисного центра по ремонту
техники: приём устройств в ремонт, учёт клиентов, заказов и выполненных услуг, смена статусов
ремонта, справочник услуг, управление доступом сотрудников.

## Технологии

- **Интерфейс:** React 19, Vite, Tailwind CSS 4, React Router
- **Сервер:** Python 3 + Flask (REST API, ответы в JSON)
- **База данных:** PostgreSQL, psycopg2
- **Безопасность:** хеширование паролей (werkzeug), сессии, CSRF-токен, параметризованные SQL-запросы

## Структура

```
backend/              серверная часть (Flask)
  app.py              точка входа
  config.py           настройки (база данных, секретный ключ)
  db.py               подключение к базе и выполнение запросов
  security.py         проверка входа, ролей и CSRF-токена
  validators.py       проверка данных форм
  routes/             маршруты API
  repositories/       SQL-запросы к таблицам
  migrations/         создание таблиц
  seed.sql            тестовые данные
  tests/              автотесты
frontend/             клиентская часть (React + Tailwind)
  src/pages/          экраны приложения
  src/components/     общие компоненты
docs/                 ТЗ, ER-диаграмма, Postman-коллекция, пояснительная записка
```

## Запуск

1. Установить [Python 3.10+](https://www.python.org/downloads/) (галочка *Add to PATH*),
   [Node.js 20+](https://nodejs.org/) и [PostgreSQL](https://www.postgresql.org/download/windows/),
   запомнить пароль пользователя `postgres`.
2. Скачать проект:
   ```bash
   git clone https://github.com/vvbelous04-commits/service-center-spa.git
   cd service-center-spa
   ```
3. Создать базу данных и заполнить её тестовыми данными:
   ```bash
   psql -U postgres -c "CREATE DATABASE service_center"
   psql -U postgres -d service_center -f backend/migrations/001_create_tables.sql
   psql -U postgres -d service_center -f backend/seed.sql
   ```
4. Если пароль пользователя `postgres` не `postgres`, задать его (после команды открыть новую консоль):
   ```bash
   setx DB_PASSWORD "ваш_пароль"
   ```
5. Запустить сервер API (адрес http://127.0.0.1:5000):
   ```bash
   cd backend
   pip install -r requirements.txt
   python app.py
   ```
6. В другой консоли запустить интерфейс и открыть http://localhost:5173:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

### Настройки

Значения по умолчанию заданы в `backend/config.py`, их можно переопределить переменными окружения:

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `DB_HOST` | `localhost` | адрес сервера PostgreSQL |
| `DB_PORT` | `5432` | порт PostgreSQL |
| `DB_NAME` | `service_center` | имя базы данных |
| `DB_USER` | `postgres` | пользователь PostgreSQL |
| `DB_PASSWORD` | `postgres` | пароль пользователя |
| `SECRET_KEY` | задан в config.py | ключ подписи cookie сессии |

## Тестовые учётные записи

| Email | Пароль | Роль |
|---|---|---|
| admin@example.com | admin123 | администратор |
| petrov@example.com | user123 | сотрудник |
| kozlov@example.com | user123 | сотрудник |
| novikov@example.com | new123 | сотрудник, ожидает активации |

Новый сотрудник регистрируется сам, но войти может только после активации администратором
(раздел «Сотрудники»).

## Роли

- **Гость** — вход и регистрация.
- **Сотрудник** — клиенты, заказы, услуги в заказе, смена статусов, просмотр справочника услуг.
- **Администратор** — всё, что может сотрудник, а также удаление клиентов и заказов,
  редактирование справочника услуг, активация и отключение сотрудников.

## Тесты

Тесты используют отдельную базу `service_center_test`, она создаётся автоматически,
рабочая база не меняется.

```bash
cd backend
python -m unittest discover -s tests -t .    # все тесты
python -m tests.response_time                # время отклика API
```

## API

Коллекция запросов для Postman — `docs/postman_collection.json`
(импортировать в Postman, запустить сервер API, выполнить запросы по порядку).
