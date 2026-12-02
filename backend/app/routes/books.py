from flask import Blueprint, jsonify, request

from app.errors import ApiError
from app.services import book_service
from app.validators.book_validator import (
    validate_sort_params,
)

books_bp = Blueprint("books", __name__, url_prefix="/api/books")


@books_bp.get("")
def get_books():
    search = request.args.get("search")
    category = request.args.get("category")
    sort_by, sort_order = validate_sort_params(
        request.args.get("sort"),
        request.args.get("order"),
    )
    books = book_service.list_books(
        search=search,
        category=category,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return jsonify({"books": books}), 200