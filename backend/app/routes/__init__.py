from app.routes.books import books_bp


def register_routes(app):
    app.register_blueprint(books_bp)
