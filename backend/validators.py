import math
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


# статусы заказа в порядке выполнения ремонта (совпадают с CHECK в базе)
ORDER_STATUSES = ['принят', 'диагностика', 'в ремонте', 'готов', 'выдан', 'отменён']


def to_int(value):
    """Число из строки или числа; None, если это не целое число."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def validate_order(data):
    """Проверяет поля заказа (кроме существования клиента, мастера и типа устройства).

    Возвращает текст ошибки или None.
    """
    if to_int(data.get('client_id')) is None:
        return 'Выберите клиента'
    if to_int(data.get('device_type_id')) is None:
        return 'Выберите тип устройства'
    if data.get('master_id') not in (None, '') and to_int(data.get('master_id')) is None:
        return 'Некорректный мастер'
    model = clean(data.get('device_model'))
    if not model:
        return 'Укажите модель устройства'
    if len(model) > 100:
        return 'Модель не длиннее 100 символов'
    if not clean(data.get('problem')):
        return 'Опишите неисправность'
    if 'status' in data and data['status'] not in ORDER_STATUSES:
        return 'Некорректный статус'
    return None


def to_price(value):
    """Цена из строки или числа (округляется до копеек); None, если это не число."""
    try:
        price = float(str(value).replace(',', '.'))
    except (TypeError, ValueError):
        return None
    # «nan» и «inf» Python тоже считает числами — отсекаем их
    if not math.isfinite(price):
        return None
    return round(price, 2)


def validate_service(data):
    """Проверяет услугу справочника. Возвращает текст ошибки или None."""
    name = clean(data.get('name'))
    price = to_price(data.get('price'))
    if not name:
        return 'Укажите название услуги'
    if len(name) > 100:
        return 'Название не длиннее 100 символов'
    if price is None or price < 0 or price > 9999999:
        return 'Цена — число от 0 до 9 999 999'
    return None
