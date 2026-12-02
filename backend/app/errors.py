import sqlite3
from flask import jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return jsonify({"error": error.message}), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        # Ensure malformed JSON or wrong HTTP methods still return JSON.
        message = error.description or "Request error"
        return jsonify({"error": message}), error.code

    @app.errorhandler(sqlite3.Error)
    def handle_database_error(_error):
        return jsonify({"error": "A database error occurred"}), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(_error):
        return jsonify({"error": "An unexpected error occurred"}), 500
