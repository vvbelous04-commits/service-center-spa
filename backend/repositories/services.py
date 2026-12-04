import db


def get_all():
    """Все услуги справочника по алфавиту."""
    return db.query('SELECT * FROM services ORDER BY name')


def find_by_id(service_id):
    return db.query('SELECT * FROM services WHERE id = %s', (service_id,), fetch='one')


def find_by_name(name):
    """Услуга с таким названием без учёта регистра (названия уникальные) или None."""
    return db.query('SELECT * FROM services WHERE LOWER(name) = LOWER(%s)', (name,), fetch='one')


def create(name, price):
    return db.query('INSERT INTO services (name, price) VALUES (%s, %s) RETURNING *',
                    (name, price), fetch='one')


def update(service_id, name, price):
    # цены в уже оформленных заказах не меняются: они хранятся в order_services
    return db.query('UPDATE services SET name = %s, price = %s WHERE id = %s RETURNING *',
                    (name, price, service_id), fetch='one')


def is_used(service_id):
    """Есть ли услуга хотя бы в одном заказе (такую услугу удалять нельзя)."""
    row = db.query('SELECT 1 FROM order_services WHERE service_id = %s LIMIT 1',
                   (service_id,), fetch='one')
    return row is not None


def delete(service_id):
    db.query('DELETE FROM services WHERE id = %s', (service_id,), fetch='none')
