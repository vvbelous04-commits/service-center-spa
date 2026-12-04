import re

# простая проверка формата email: что-то@что-то.что-то
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def clean(value):
    """Строка без пробелов по краям; не строку превращает в пустую строку."""
    return value.strip() if isinstance(value, str) else ''


def validate_registration(data):
    """Проверяет данные формы регистрации. Возвращает текст ошибки или None."""
    full_name = clean(data.get('full_name'))
    email = clean(data.get('email')).lower()
    password = data.get('password') or ''

    if not full_name:
        return 'Укажите ФИО'
    if len(full_name) > 100:
        return 'ФИО не длиннее 100 символов'
    if not EMAIL_RE.match(email) or len(email) > 100:
        return 'Некорректный email'
    if not isinstance(password, str) or len(password) < 6:
        return 'Пароль должен быть не короче 6 символов'
    return None
