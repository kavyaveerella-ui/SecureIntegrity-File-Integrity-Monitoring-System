from flask import Blueprint

monitor_bp = Blueprint('monitor', __name__)

from app.monitor import routes  # noqa: F401, E402
