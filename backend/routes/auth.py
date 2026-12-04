from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from repositories import users
from security import current_user, get_csrf_token
from validators import clean, validate_registration

bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@bp.get('/me')
def me():
    """Текущий пользователь (или null для гостя) и CSRF-токен для запросов."""
    return jsonify({'user': current_user(), 'csrf_token': get_csrf_token()})


@bp.post('/register')
def register():
    """Регистрация сотрудника. Войти можно после активации администратором."""
    data = request.get_json(silent=True) or {}
    error = validate_registration(data)
    if error:
        return jsonify({'error': error}), 400

    email = clean(data['email']).lower()
    if users.find_by_email(email):
        return jsonify({'error': 'Пользователь с таким email уже зарегистрирован'}), 409

    # в базе хранится только хеш пароля, сам пароль нигде не сохраняется
    user = users.create(email, generate_password_hash(data['password']), clean(data['full_name']))
    return jsonify({'user': user}), 201


@bp.post('/login')
def login():
    """Вход по email и паролю."""
    data = request.get_json(silent=True) or {}
    email = clean(data.get('email')).lower()
    password = data.get('password') or ''

    user = users.find_by_email(email)
    # одинаковое сообщение для «нет такого email» и «неверный пароль»,
    # чтобы по ответу нельзя было подобрать существующие email
    if user is None or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Неверный email или пароль'}), 401
    if not user['is_active']:
        return jsonify({'error': 'Учётная запись ожидает активации администратором'}), 403

    # новая сессия после входа (и новый CSRF-токен)
    session.clear()
    session['user_id'] = user['id']
    return jsonify({'user': users.find_by_id(user['id']), 'csrf_token': get_csrf_token()})


@bp.post('/logout')
def logout():
    """Выход: сессия очищается, гостю выдаётся новый CSRF-токен."""
    session.clear()
    return jsonify({'csrf_token': get_csrf_token()})
