from flask import Flask, jsonify
from config import CONFIG_BY_NAME


def create_app(config_name: str = "development"):
    app = Flask(__name__)
    config_class = CONFIG_BY_NAME.get(config_name, CONFIG_BY_NAME["development"])
    app.config.from_object(config_class)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app
