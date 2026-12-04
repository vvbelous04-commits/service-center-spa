from flask import Blueprint, jsonify

from repositories import reference
from security import login_required
from validators import ORDER_STATUSES

bp = Blueprint('reference', __name__, url_prefix='/api')


@bp.get('/reference')
@login_required
def get_reference():
    """Справочники для форм и фильтров: типы устройств, мастера, статусы заказа."""
    return jsonify({
        'device_types': reference.get_device_types(),
        'masters': reference.get_masters(),
        'statuses': ORDER_STATUSES,
    })
