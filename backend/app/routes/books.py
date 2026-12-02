from flask import Blueprint, jsonify, request


from app.services import book_service
from app.validators.book_validator import (
    validate_book_id,
    validate_book_payload,
    validate_availability,
    validate_borrow_payload,
    validate_sort_params,
)
from app.errors import ApiError

books_bp = Blueprint("books", __name__, url_prefix="/api/books")


def _read_json_body():
    if request.is_json:
        return request.get_json()
    if not request.data and not request.form and not request.files:
        return None
    raise ApiError("Request body must be JSON", 400)



@books_bp.get("")
def get_books():
    search = request.args.get("search")
    category = request.args.get("category")
    availability = validate_availability(request.args.get("availability"))
    sort_by, sort_order = validate_sort_params(
        request.args.get("sort"),
        request.args.get("order"),
    )
    books = book_service.list_books(
        search=search,
        category=category,
        availability=availability,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return jsonify({"books": books}), 200


@books_bp.post("")
def add_book():
    data = _read_json_body()
    book_data = validate_book_payload(data)
    book = book_service.create_book(book_data)
    return jsonify({"book": book}), 201



@books_bp.get("/<raw_id>")
def get_one_book(raw_id):
    book_id = validate_book_id(raw_id)
    book = book_service.get_book(book_id)
    return jsonify({"book": book}), 200


@books_bp.put("/<raw_id>")
def edit_book(raw_id):
    book_id = validate_book_id(raw_id)
    data = _read_json_body()
    book_data = validate_book_payload(data)
    book = book_service.update_book(book_id, book_data)
    return jsonify({"book": book}), 200


@books_bp.delete("/<raw_id>")
def remove_book(raw_id):
    book_id = validate_book_id(raw_id)
    book_service.delete_book(book_id)
    return "", 204



@books_bp.post("/<raw_id>/borrow")
def borrow_one_book(raw_id):
    book_id = validate_book_id(raw_id)
    data = _read_json_body()
    borrower_name = validate_borrow_payload(data)
    book = book_service.borrow_book(book_id, borrower_name)
    return jsonify({"book": book}), 200


@books_bp.post("/<raw_id>/return")
def return_one_book(raw_id):
    book_id = validate_book_id(raw_id)
    book = book_service.return_book(book_id)
    return jsonify({"book": book}), 200
