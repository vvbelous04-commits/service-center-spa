import re

# простая проверка формата email: что-то@что-то.что-то
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
# телефон: необязательный «+» в начале и от 5 до 15 цифр
PHONE_RE = re.compile(r'^\+?\d{5,15}$')


def clean_phone(value):
    """Телефон без пробелов, скобок и дефисов: '+7 (916) 123-45-01' -> '+79161234501'."""
    return re.sub(r'[\s()\-]', '', clean(value))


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


def validate_client(data):
    """Проверяет данные клиента. Возвращает текст ошибки или None."""
    full_name = clean(data.get('full_name'))
    phone = clean_phone(data.get('phone'))
    email = clean(data.get('email'))

    if not full_name:
        return 'Укажите ФИО клиента'
    if len(full_name) > 100:
        return 'ФИО не длиннее 100 символов'
    if not PHONE_RE.match(phone):
        return 'Телефон: от 5 до 15 цифр, можно с «+» в начале'
    if email and (not EMAIL_RE.match(email) or len(email) > 100):
        return 'Некорректный email'
    return None
