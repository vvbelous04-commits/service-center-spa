import math

from flask import Blueprint, jsonify, request

from repositories import clients
from security import admin_required, login_required
from validators import clean, clean_phone, validate_client

bp = Blueprint('clients', __name__, url_prefix='/api/clients')

PER_PAGE = 10


def get_page():
    """Номер страницы из параметра ?page= (не меньше 1)."""
    try:
        return max(int(request.args.get('page', 1)), 1)
    except ValueError:
        return 1


@bp.get('')
@login_required
def list_clients():
    """Список клиентов: поиск ?search= и пагинация ?page=."""
    search = clean(request.args.get('search'))
    page = get_page()
    items, total = clients.get_list(search, page, PER_PAGE)
    return jsonify({
        'items': items,
        'total': total,
        'page': page,
        'pages': max(math.ceil(total / PER_PAGE), 1),
    })


@bp.get('/<int:client_id>')
@login_required
def get_client(client_id):
    client = clients.find_by_id(client_id)
    if client is None:
        return jsonify({'error': 'Клиент не найден'}), 404
    return jsonify(client)


@bp.post('')
@login_required
def create_client():
    data = request.get_json(silent=True) or {}
    error = validate_client(data)
    if error:
        return jsonify({'error': error}), 400

    phone = clean_phone(data['phone'])
    if clients.find_by_phone(phone):
        return jsonify({'error': 'Клиент с таким телефоном уже есть'}), 409

    client = clients.create(clean(data['full_name']), phone, clean(data.get('email')) or None)
    return jsonify(client), 201


@bp.put('/<int:client_id>')
@login_required
def update_client(client_id):
    if clients.find_by_id(client_id) is None:
        return jsonify({'error': 'Клиент не найден'}), 404

    data = request.get_json(silent=True) or {}
    error = validate_client(data)
    if error:
        return jsonify({'error': error}), 400

    phone = clean_phone(data['phone'])
    same_phone = clients.find_by_phone(phone)
    if same_phone and same_phone['id'] != client_id:
        return jsonify({'error': 'Клиент с таким телефоном уже есть'}), 409

    client = clients.update(client_id, clean(data['full_name']), phone,
                            clean(data.get('email')) or None)
    return jsonify(client)


@bp.delete('/<int:client_id>')
@admin_required
def delete_client(client_id):
    """Удаление клиента — только администратор и только если у клиента нет заказов."""
    if clients.find_by_id(client_id) is None:
        return jsonify({'error': 'Клиент не найден'}), 404
    if clients.count_orders(client_id) > 0:
        return jsonify({'error': 'Нельзя удалить клиента, у которого есть заказы'}), 409
    clients.delete(client_id)
    return jsonify({'result': 'ok'})
