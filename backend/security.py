import secrets
from functools import wraps

from flask import jsonify, request, session

from repositories import users


def current_user():
    """Текущий пользователь по сессии или None.

    Пользователь читается из базы при каждом запросе, поэтому отключённый
    администратором сотрудник теряет доступ сразу.
    """
    if 'user_id' not in session:
        return None
    user = users.find_by_id(session['user_id'])
    if user is None or not user['is_active']:
        session.clear()
        return None
    return user


def login_required(view):
    """Декоратор: маршрут доступен только вошедшим сотрудникам (иначе 401)."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            return jsonify({'error': 'Требуется вход в систему'}), 401
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    """Декоратор: маршрут доступен только администратору (иначе 401 или 403)."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify({'error': 'Требуется вход в систему'}), 401
        if user['role'] != 'admin':
            return jsonify({'error': 'Недостаточно прав'}), 403
        return view(*args, **kwargs)
    return wrapper


def get_csrf_token():
    """CSRF-токен из сессии; если его ещё нет — создаёт новый."""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)
    return session['csrf_token']


def check_csrf():
    """Проверка CSRF для изменяющих запросов (POST, PUT, DELETE).

    Клиент получает токен из /api/auth/me и передаёт его в заголовке
    X-CSRF-Token. Чужой сайт не может прочитать токен, поэтому не сможет
    отправить запрос от имени пользователя.
    """
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        token = request.headers.get('X-CSRF-Token')
        if not token or token != session.get('csrf_token'):
            return jsonify({'error': 'Неверный CSRF-токен, обновите страницу'}), 403
    return None
