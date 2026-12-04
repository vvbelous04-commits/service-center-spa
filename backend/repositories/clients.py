import db


def get_list(search, page, per_page):
    """Страница списка клиентов с поиском по ФИО и телефону.

    Возвращает (список клиентов, общее количество найденных).
    """
    where = ''
    params = []
    if search:
        where = 'WHERE c.full_name ILIKE %s OR c.phone ILIKE %s'
        params = [f'%{search}%', f'%{search}%']

    total = db.query(f'SELECT COUNT(*) AS n FROM clients c {where}', params, fetch='one')['n']
    rows = db.query(
        f'SELECT c.*, (SELECT COUNT(*) FROM orders o WHERE o.client_id = c.id) AS orders_count '
        f'FROM clients c {where} ORDER BY c.full_name LIMIT %s OFFSET %s',
        params + [per_page, (page - 1) * per_page],
    )
    return rows, total


def find_by_id(client_id):
    """Клиент по id или None."""
    return db.query('SELECT * FROM clients WHERE id = %s', (client_id,), fetch='one')


def find_by_phone(phone):
    """Клиент по телефону или None (телефон у клиентов уникальный)."""
    return db.query('SELECT * FROM clients WHERE phone = %s', (phone,), fetch='one')


def create(full_name, phone, email):
    return db.query(
        'INSERT INTO clients (full_name, phone, email) VALUES (%s, %s, %s) RETURNING *',
        (full_name, phone, email),
        fetch='one',
    )


def update(client_id, full_name, phone, email):
    return db.query(
        'UPDATE clients SET full_name = %s, phone = %s, email = %s WHERE id = %s RETURNING *',
        (full_name, phone, email, client_id),
        fetch='one',
    )


def count_orders(client_id):
    """Сколько заказов у клиента (клиента с заказами удалять нельзя)."""
    return db.query('SELECT COUNT(*) AS n FROM orders WHERE client_id = %s',
                    (client_id,), fetch='one')['n']


def delete(client_id):
    db.query('DELETE FROM clients WHERE id = %s', (client_id,), fetch='none')
