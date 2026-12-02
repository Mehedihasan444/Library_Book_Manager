from datetime import datetime

from app.errors import ApiError


MAX_TITLE_LENGTH = 200
MAX_AUTHOR_LENGTH = 160
MAX_CATEGORY_LENGTH = 80
MIN_PUBLISHED_YEAR = 0


def _validate_required_text(data, field_name, label, max_length=None):
    value = data.get(field_name)
    if not isinstance(value, str):
        raise ApiError(f"{label} must be a string", 400)

    cleaned = value.strip()
    if not cleaned:
        raise ApiError(f"{label} is required", 400)
    if max_length is not None and len(cleaned) > max_length:
        raise ApiError(f"{label} must be {max_length} characters or fewer", 400)
    return cleaned


def validate_book_payload(data):
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object", 400)

    title = _validate_required_text(data, "title", "Title", MAX_TITLE_LENGTH)
    author = _validate_required_text(data, "author", "Author", MAX_AUTHOR_LENGTH)
    category = _validate_required_text(
        data, "category", "Category", MAX_CATEGORY_LENGTH
    )

    year = data.get("year", data.get("published_year"))
    if isinstance(year, bool) or not isinstance(year, int):
        raise ApiError("Published year must be an integer", 400)

    current_year = datetime.now().year
    if year < MIN_PUBLISHED_YEAR or year > current_year:
        raise ApiError(
            f"Published year must be between {MIN_PUBLISHED_YEAR} and {current_year}",
            400,
        )

    return {
        "title": title,
        "author": author,
        "category": category,
        "published_year": year,
    }


def validate_borrow_payload(data):
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object", 400)

    return _validate_required_text(data, "borrower_name", "Borrower name")
