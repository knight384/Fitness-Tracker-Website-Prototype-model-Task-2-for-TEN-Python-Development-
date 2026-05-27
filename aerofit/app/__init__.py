import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_name: str | None = None):
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # ── Load configuration ─────────────────────────────────────────────────────
    from config import config_map
    cfg_name = config_name or os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_map.get(cfg_name, config_map["default"]))

    # ── Extensions ────────────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view         = "auth.login"
    login_manager.login_message      = "Please log in to access this page."
    login_manager.login_message_category = "info"

    # ── Blueprints ────────────────────────────────────────────────────────────
    from app.routes.main      import main_bp
    from app.routes.auth      import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.workouts  import workouts_bp
    from app.routes.bmi       import bmi_bp
    from app.routes.water     import water_bp
    from app.routes.analytics import analytics_bp
    from app.routes.profile   import profile_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp,       url_prefix="/auth")
    app.register_blueprint(dashboard_bp,  url_prefix="/dashboard")
    app.register_blueprint(workouts_bp,   url_prefix="/workouts")
    app.register_blueprint(bmi_bp,        url_prefix="/bmi")
    app.register_blueprint(water_bp,      url_prefix="/water")
    app.register_blueprint(analytics_bp,  url_prefix="/analytics")
    app.register_blueprint(profile_bp,    url_prefix="/profile")

    # ── Custom Jinja2 globals / filters ───────────────────────────────────────
    @app.template_filter("commify")
    def commify(value):
        try:
            return f"{int(value):,}"
        except (ValueError, TypeError):
            return value

    @app.context_processor
    def inject_globals():
        from datetime import datetime
        return {"now": datetime.utcnow()}

    # ── Error handlers ─────────────────────────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template("errors/500.html"), 500

    # ── Ensure instance folder + DB tables exist ───────────────────────────────
    with app.app_context():
        os.makedirs(app.instance_path, exist_ok=True)
        db.create_all()

    return app
