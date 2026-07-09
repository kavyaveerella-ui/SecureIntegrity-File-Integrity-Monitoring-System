from flask import Flask, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()


def create_app(config_name='default'):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)

    # Extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Login manager settings
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please sign in to access SecureIntegrity.'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from app.auth import auth_bp
    from app.dashboard import dashboard_bp
    from app.monitor import monitor_bp
    from app.integrity import integrity_bp
    from app.reports import reports_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(monitor_bp, url_prefix='/monitor')
    app.register_blueprint(integrity_bp, url_prefix='/integrity')
    app.register_blueprint(reports_bp, url_prefix='/reports')

    # Root redirect
    @app.route('/')
    def index():
        return redirect(url_for('dashboard.index'))

    return app
