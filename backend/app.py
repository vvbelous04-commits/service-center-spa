from datetime import date, datetime

from flask import Flask, jsonify
from flask.json.provider import DefaultJSONProvider

from routes import auth, clients, health, orders, reference, services, users
from security import check_csrf


class JSONProvider(DefaultJSONProvider):
    """Даты в JSON-ответах — в формате ISO (2026-12-03T14:20:00).

    Стандартный формат Flask помечает время как GMT, и браузер сдвигал бы его
    на разницу часовых поясов.
    """
    def default(self, value):
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        return super().default(value)


app = Flask(__name__)
app.json = JSONProvider(app)
# загружаем настройки из config.py (секретный ключ сессии и параметры БД)
app.config.from_object('config')
# русский текст в JSON-ответах выводится как есть, без \u-кодов
app.json.ensure_ascii = False

# подключаем маршруты API
app.register_blueprint(health.bp)
app.register_blueprint(auth.bp)
app.register_blueprint(clients.bp)
app.register_blueprint(orders.bp)
app.register_blueprint(reference.bp)
app.register_blueprint(services.bp)
app.register_blueprint(users.bp)

# перед каждым запросом проверяем CSRF-токен (для POST, PUT, DELETE)
app.before_request(check_csrf)


# ошибки API всегда возвращаются в JSON, а не HTML-страницей
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Не найдено'}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'error': 'Метод не поддерживается'}), 405


if __name__ == '__main__':
    app.run(debug=True)
