from flask import Flask, jsonify

from routes import auth, clients, health
from security import check_csrf

app = Flask(__name__)
# загружаем настройки из config.py (секретный ключ сессии и параметры БД)
app.config.from_object('config')
# русский текст в JSON-ответах выводится как есть, без \u-кодов
app.json.ensure_ascii = False

# подключаем маршруты API
app.register_blueprint(health.bp)
app.register_blueprint(auth.bp)
app.register_blueprint(clients.bp)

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
