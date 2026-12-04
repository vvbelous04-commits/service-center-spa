import db

# Справочные данные для форм и фильтров: типы устройств и мастера


def get_device_types():
    return db.query('SELECT * FROM device_types ORDER BY name')


def find_device_type(type_id):
    return db.query('SELECT * FROM device_types WHERE id = %s', (type_id,), fetch='one')


def get_masters():
    """Активные сотрудники (не администраторы), которых можно назначить мастером."""
    return db.query(
        "SELECT id, full_name FROM users WHERE is_active AND role = 'employee' ORDER BY full_name")


def find_master(user_id):
    return db.query(
        "SELECT id FROM users WHERE id = %s AND is_active AND role = 'employee'",
        (user_id,), fetch='one')
