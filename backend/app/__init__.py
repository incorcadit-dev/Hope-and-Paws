from pathlib import Path

from flask import Flask

from config import Config

from .extensions import db, migrate

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app(config_class=Config):
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .routes.pets import bp as pets_bp

    app.register_blueprint(pets_bp, url_prefix="/api/pets")

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    return app
