"""CropVision – Smart Farming Decision Support System (Flask Application Entry Point)."""

import os
from flask import Flask
from config import Config, INSTANCE_DIR
from database import db
from database.db_init import init_db
from services.i18n import t, translate_option, SUPPORTED_LANGUAGES

from routes.auth_routes import auth_bp
from routes.main_routes import main_bp
from routes.crop_routes import crop_bp
from routes.weather_routes import weather_bp
from routes.health_routes import health_bp
from routes.finance_routes import finance_bp
from routes.soil_routes import soil_bp
from routes.history_routes import history_bp


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["INSTANCE_DIR"] = INSTANCE_DIR

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    init_db(app)

    # Register Jinja2 translation helpers
    app.jinja_env.globals["t"] = t
    app.jinja_env.globals["t_opt"] = translate_option
    app.jinja_env.globals["SUPPORTED_LANGUAGES"] = SUPPORTED_LANGUAGES

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(crop_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(finance_bp)
    app.register_blueprint(soil_bp)
    app.register_blueprint(history_bp)

    @app.errorhandler(413)
    def file_too_large(error):
        return "Uploaded file exceeds the 5 MB size limit.", 413

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)
