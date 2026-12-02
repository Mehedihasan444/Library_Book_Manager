from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.database import init_db


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    CORS(app)
    init_db(app.config["DATABASE_PATH"])
    return app