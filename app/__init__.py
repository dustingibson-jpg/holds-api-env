from flask import Flask, jsonify
from config import Config
from app.routes.auth import auth_bp
from app.routes.holds import holds_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    app.register_blueprint(auth_bp)
    app.register_blueprint(holds_bp)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app
