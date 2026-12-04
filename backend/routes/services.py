from flask import Blueprint, jsonify, request

from repositories import services
from security import admin_required, login_required
from validators import clean, to_price, validate_service

bp = Blueprint('services', __name__, url_prefix='/api/services')


@bp.get('')
@login_required
def list_services():
    """Справочник услуг — просматривать могут все сотрудники."""
    return jsonify(services.get_all())


@bp.post('')
@admin_required
def create_service():
    data = request.get_json(silent=True) or {}
    error = validate_service(data)
    if error:
        return jsonify({'error': error}), 400

    name = clean(data['name'])
    if services.find_by_name(name):
        return jsonify({'error': 'Услуга с таким названием уже есть'}), 409
    return jsonify(services.create(name, to_price(data['price']))), 201


@bp.put('/<int:service_id>')
@admin_required
def update_service(service_id):
    if services.find_by_id(service_id) is None:
        return jsonify({'error': 'Услуга не найдена'}), 404

    data = request.get_json(silent=True) or {}
    error = validate_service(data)
    if error:
        return jsonify({'error': error}), 400

    name = clean(data['name'])
    same_name = services.find_by_name(name)
    if same_name and same_name['id'] != service_id:
        return jsonify({'error': 'Услуга с таким названием уже есть'}), 409
    return jsonify(services.update(service_id, name, to_price(data['price'])))


@bp.delete('/<int:service_id>')
@admin_required
def delete_service(service_id):
    """Удалить можно только услугу, которой нет ни в одном заказе."""
    if services.find_by_id(service_id) is None:
        return jsonify({'error': 'Услуга не найдена'}), 404
    if services.is_used(service_id):
        return jsonify({'error': 'Услуга используется в заказах, удалить её нельзя'}), 409
    services.delete(service_id)
    return jsonify({'result': 'ok'})
