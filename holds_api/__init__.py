import os
from flask import Flask
from .extensions import db, migrate
from .main import bp as main_bp

def create_app(config_name: str = "default"):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "sqlite:///dev.db" if config_name != "production" else "sqlite:///prod.db",
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(main_bp)
    return app
