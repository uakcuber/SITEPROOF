import os
from pathlib import Path
from flask import Flask
from .db import close_db

def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(exist_ok=True)
    app.config.update(
        SECRET_KEY=os.environ.get("SITEPROOF_SECRET", "dev-only-change-me"),
        DATABASE=os.path.join(app.instance_path, "siteproof.db"),
        UPLOAD_DIR=os.path.join(app.instance_path, "uploads"),
        MAX_CONTENT_LENGTH=9 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        PROJECT_NAME="Riverside Clinic Extension")
    if config: app.config.update(config)
    app.teardown_appcontext(close_db)
    from .web import bp
    app.register_blueprint(bp)
    return app
