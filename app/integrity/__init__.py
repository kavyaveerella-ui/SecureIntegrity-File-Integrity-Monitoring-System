from flask import Blueprint

integrity_bp = Blueprint('integrity', __name__)

from app.integrity import routes  # noqa: F401, E402
