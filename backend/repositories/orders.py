import db

# общая часть запроса: заказ вместе с клиентом, типом устройства и мастером
SELECT_ORDERS = '''
    SELECT o.*,
           c.full_name AS client_name, c.phone AS client_phone,
           d.name AS device_type,
           u.full_name AS master_name
    FROM orders o
    JOIN clients c ON c.id = o.client_id
    JOIN device_types d ON d.id = o.device_type_id
    LEFT JOIN users u ON u.id = o.master_id
'''


def get_list(filters, page, per_page):
    """Страница списка заказов с поиском и фильтрами.

    filters — словарь: search, status, master_id, device_type_id
    (пустые значения не учитываются).
    Возвращает (список заказов, общее количество найденных).
    """
    conditions = []
    params = []

    if filters['search']:
        text = f"%{filters['search']}%"
        # поиск по ФИО и телефону клиента, модели устройства и номеру заказа
        conditions.append('(c.full_name ILIKE %s OR c.phone ILIKE %s '
                          'OR o.device_model ILIKE %s OR CAST(o.id AS TEXT) = %s)')
        params += [text, text, text, filters['search']]
    if filters['status']:
        conditions.append('o.status = %s')
        params.append(filters['status'])
    if filters['master_id']:
        conditions.append('o.master_id = %s')
        params.append(filters['master_id'])
    if filters['device_type_id']:
        conditions.append('o.device_type_id = %s')
        params.append(filters['device_type_id'])

    where = ('WHERE ' + ' AND '.join(conditions)) if conditions else ''

    total = db.query(
        f'SELECT COUNT(*) AS n FROM orders o JOIN clients c ON c.id = o.client_id {where}',
        params, fetch='one')['n']
    rows = db.query(
        f'{SELECT_ORDERS} {where} ORDER BY o.created_at DESC LIMIT %s OFFSET %s',
        params + [per_page, (page - 1) * per_page],
    )
    return rows, total


def find_by_id(order_id):
    """Заказ по id (с клиентом, типом устройства и мастером) или None."""
    return db.query(f'{SELECT_ORDERS} WHERE o.id = %s', (order_id,), fetch='one')


def create(data):
    row = db.query(
        'INSERT INTO orders (client_id, device_type_id, master_id, device_model, problem) '
        'VALUES (%s, %s, %s, %s, %s) RETURNING id',
        (data['client_id'], data['device_type_id'], data['master_id'],
         data['device_model'], data['problem']),
        fetch='one',
    )
    return find_by_id(row['id'])


def update(order_id, data):
    db.query(
        'UPDATE orders SET client_id = %s, device_type_id = %s, master_id = %s, '
        'device_model = %s, problem = %s, status = %s, updated_at = CURRENT_TIMESTAMP '
        'WHERE id = %s',
        (data['client_id'], data['device_type_id'], data['master_id'],
         data['device_model'], data['problem'], data['status'], order_id),
        fetch='none',
    )
    return find_by_id(order_id)


def update_status(order_id, status):
    db.query('UPDATE orders SET status = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s',
             (status, order_id), fetch='none')
    return find_by_id(order_id)


def delete(order_id):
    # услуги заказа удалятся автоматически (ON DELETE CASCADE)
    db.query('DELETE FROM orders WHERE id = %s', (order_id,), fetch='none')


# ---------- услуги в заказе (таблица order_services) ----------

def get_services(order_id):
    """Услуги заказа: название, количество и цена на момент добавления."""
    return db.query(
        'SELECT os.service_id, s.name, os.quantity, os.price '
        'FROM order_services os JOIN services s ON s.id = os.service_id '
        'WHERE os.order_id = %s ORDER BY s.name',
        (order_id,),
    )


def has_service(order_id, service_id):
    row = db.query('SELECT 1 FROM order_services WHERE order_id = %s AND service_id = %s',
                   (order_id, service_id), fetch='one')
    return row is not None


def add_service(order_id, service_id, quantity, price):
    db.query('INSERT INTO order_services (order_id, service_id, quantity, price) '
             'VALUES (%s, %s, %s, %s)',
             (order_id, service_id, quantity, price), fetch='none')
    db.query('UPDATE orders SET updated_at = CURRENT_TIMESTAMP WHERE id = %s',
             (order_id,), fetch='none')


def remove_service(order_id, service_id):
    db.query('DELETE FROM order_services WHERE order_id = %s AND service_id = %s',
             (order_id, service_id), fetch='none')
    db.query('UPDATE orders SET updated_at = CURRENT_TIMESTAMP WHERE id = %s',
             (order_id,), fetch='none')
