from flask import Blueprint, jsonify, request

from repositories import users
from security import admin_required
from validators import clean

bp = Blueprint('users', __name__, url_prefix='/api/users')


@bp.get('')
@admin_required
def list_users():
    """Список сотрудников (только администратор), поиск ?search= по ФИО и email."""
    return jsonify(users.get_list(clean(request.args.get('search'))))


@bp.put('/<int:user_id>/active')
@admin_required
def set_active(user_id):
    """Активация или отключение сотрудника. Отключённый сразу теряет доступ."""
    user = users.find_by_id(user_id)
    if user is None:
        return jsonify({'error': 'Пользователь не найден'}), 404
    if user['role'] == 'admin':
        return jsonify({'error': 'Учётную запись администратора отключить нельзя'}), 400

    is_active = (request.get_json(silent=True) or {}).get('is_active')
    if not isinstance(is_active, bool):
        return jsonify({'error': 'Некорректное значение'}), 400
    return jsonify(users.set_active(user_id, is_active))
