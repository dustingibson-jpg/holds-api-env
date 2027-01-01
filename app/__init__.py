from flask import Flask, jsonify
from config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app
