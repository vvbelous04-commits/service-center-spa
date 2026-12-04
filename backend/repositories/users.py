import db

# поля, которые можно отдавать клиенту (без хеша пароля)
PUBLIC_FIELDS = 'id, email, full_name, role, is_active, created_at'


def find_by_id(user_id):
    """Пользователь по id (без хеша пароля) или None."""
    return db.query(f'SELECT {PUBLIC_FIELDS} FROM users WHERE id = %s', (user_id,), fetch='one')


def find_by_email(email):
    """Пользователь по email вместе с хешем пароля (нужен для входа) или None."""
    return db.query('SELECT * FROM users WHERE email = %s', (email,), fetch='one')


def create(email, password_hash, full_name):
    """Регистрирует сотрудника: роль employee, учётная запись неактивна."""
    return db.query(
        f'INSERT INTO users (email, password_hash, full_name) VALUES (%s, %s, %s) '
        f'RETURNING {PUBLIC_FIELDS}',
        (email, password_hash, full_name),
        fetch='one',
    )


def get_list(search):
    """Все пользователи для раздела «Сотрудники» с поиском по ФИО и email.

    Сначала неактивные (ожидают активации), затем по ФИО.
    """
    where = ''
    params = []
    if search:
        where = 'WHERE full_name ILIKE %s OR email ILIKE %s'
        params = [f'%{search}%', f'%{search}%']
    return db.query(f'SELECT {PUBLIC_FIELDS} FROM users {where} ORDER BY is_active, full_name', params)


def set_active(user_id, is_active):
    """Активирует или отключает учётную запись."""
    return db.query(
        f'UPDATE users SET is_active = %s WHERE id = %s RETURNING {PUBLIC_FIELDS}',
        (is_active, user_id),
        fetch='one',
    )
