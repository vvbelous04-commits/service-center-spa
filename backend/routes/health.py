from flask import Blueprint, jsonify

import db

bp = Blueprint('health', __name__, url_prefix='/api')


@bp.get('/health')
def health():
    """Проверка, что сервер запущен и база данных доступна."""
    try:
        db.query('SELECT 1', fetch='one')
        database = 'ok'
    except Exception:
        database = 'недоступна'
    return jsonify({'status': 'ok', 'database': database})
