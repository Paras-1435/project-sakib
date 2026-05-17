from __future__ import annotations

from flask import Flask

from models.database import init_database
from routes.api import api_bp
from routes.auth import auth_bp
from routes.pages import pages_bp
from utils.paths import ensure_project_folders


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "change-this-secret-key-for-production"
    app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

    ensure_project_folders()
    init_database()

    app.register_blueprint(auth_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
