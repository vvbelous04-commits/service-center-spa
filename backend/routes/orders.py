import math

from flask import Blueprint, jsonify, request

from repositories import clients, orders, reference
from security import admin_required, login_required
from validators import ORDER_STATUSES, clean, to_int, validate_order

bp = Blueprint('orders', __name__, url_prefix='/api/orders')

PER_PAGE = 10


def read_order_form(data, current_master_id=None):
    """Проверяет данные формы заказа.

    current_master_id — мастер, уже назначенный заказу: его можно оставить,
    даже если учётную запись мастера потом отключили.

    Возвращает (данные для сохранения, None) или (None, текст ошибки).
    """
    error = validate_order(data)
    if error:
        return None, error

    order = {
        'client_id': to_int(data['client_id']),
        'device_type_id': to_int(data['device_type_id']),
        'master_id': to_int(data.get('master_id')),
        'device_model': clean(data['device_model']),
        'problem': clean(data['problem']),
        'status': data.get('status', 'принят'),
    }
    # связанные записи должны существовать (иначе понятная ошибка, а не сбой БД)
    if clients.find_by_id(order['client_id']) is None:
        return None, 'Клиент не найден'
    if reference.find_device_type(order['device_type_id']) is None:
        return None, 'Тип устройства не найден'
    if (order['master_id'] is not None and order['master_id'] != current_master_id
            and reference.find_master(order['master_id']) is None):
        return None, 'Мастер не найден или отключён'
    return order, None


@bp.get('')
@login_required
def list_orders():
    """Список заказов: ?search=, ?status=, ?master_id=, ?device_type_id=, ?page=."""
    filters = {
        'search': clean(request.args.get('search')),
        'status': request.args.get('status') if request.args.get('status') in ORDER_STATUSES else '',
        'master_id': to_int(request.args.get('master_id')),
        'device_type_id': to_int(request.args.get('device_type_id')),
    }
    page = max(to_int(request.args.get('page')) or 1, 1)
    items, total = orders.get_list(filters, page, PER_PAGE)
    return jsonify({
        'items': items,
        'total': total,
        'page': page,
        'pages': max(math.ceil(total / PER_PAGE), 1),
    })


@bp.get('/<int:order_id>')
@login_required
def get_order(order_id):
    order = orders.find_by_id(order_id)
    if order is None:
        return jsonify({'error': 'Заказ не найден'}), 404
    return jsonify(order)


@bp.post('')
@login_required
def create_order():
    """Приём устройства в ремонт: новый заказ всегда со статусом «принят»."""
    data = request.get_json(silent=True) or {}
    data.pop('status', None)
    order, error = read_order_form(data)
    if error:
        return jsonify({'error': error}), 400
    return jsonify(orders.create(order)), 201


@bp.put('/<int:order_id>')
@login_required
def update_order(order_id):
    current = orders.find_by_id(order_id)
    if current is None:
        return jsonify({'error': 'Заказ не найден'}), 404
    data = request.get_json(silent=True) or {}
    # если статус не передан, оставляем текущий
    data.setdefault('status', current['status'])
    order, error = read_order_form(data, current['master_id'])
    if error:
        return jsonify({'error': error}), 400
    return jsonify(orders.update(order_id, order))


@bp.put('/<int:order_id>/status')
@login_required
def change_status(order_id):
    """Быстрая смена статуса из карточки заказа."""
    if orders.find_by_id(order_id) is None:
        return jsonify({'error': 'Заказ не найден'}), 404
    status = (request.get_json(silent=True) or {}).get('status')
    if status not in ORDER_STATUSES:
        return jsonify({'error': 'Некорректный статус'}), 400
    return jsonify(orders.update_status(order_id, status))


@bp.delete('/<int:order_id>')
@admin_required
def delete_order(order_id):
    """Удаление заказа — только администратор."""
    if orders.find_by_id(order_id) is None:
        return jsonify({'error': 'Заказ не найден'}), 404
    orders.delete(order_id)
    return jsonify({'result': 'ok'})
