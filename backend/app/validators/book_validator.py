from datetime import datetime

from app.errors import ApiError


MAX_TITLE_LENGTH = 200
MAX_AUTHOR_LENGTH = 160
MAX_CATEGORY_LENGTH = 80
MIN_PUBLISHED_YEAR = 1900
MAX_SQLITE_INTEGER = 2**63 - 1

ALLOWED_SORT_FIELDS = {"id", "title", "author", "category", "published_year", "status"}
ALLOWED_SORT_ORDERS = {"asc", "desc"}
ALLOWED_AVAILABILITY_FILTERS = {"available", "borrowed"}


def validate_sort_params(sort_by=None, sort_order=None):
    cleaned_field = "id"
    if sort_by is not None:
        if not isinstance(sort_by, str):
            raise ApiError("Sort field must be a string", 400)
        if sort_by.strip():
            cleaned_field = sort_by.strip().lower()
            if cleaned_field not in ALLOWED_SORT_FIELDS:
                allowed = ", ".join(sorted(ALLOWED_SORT_FIELDS))
                raise ApiError(f"Sort field must be one of: {allowed}", 400)

    default_order = "desc" if cleaned_field == "id" else "asc"
    cleaned_order = default_order
    if sort_order is not None:
        if not isinstance(sort_order, str):
            raise ApiError("Sort order must be a string", 400)
        if sort_order.strip():
            cleaned_order = sort_order.strip().lower()
            if cleaned_order not in ALLOWED_SORT_ORDERS:
                raise ApiError("Sort order must be asc or desc", 400)

    return cleaned_field, cleaned_order


def validate_availability(value=None):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ApiError("Availability must be a string", 400)

    cleaned = value.strip().lower()
    if not cleaned:
        return None
    if cleaned not in ALLOWED_AVAILABILITY_FILTERS:
        raise ApiError("Availability must be available or borrowed", 400)
    return cleaned


def validate_book_id(raw_id):
    if not (raw_id.isascii() and raw_id.isdigit()):
        raise ApiError("Book id must be a positive integer", 400)
    # Check the length before int() so an extremely long value cannot raise
    # Python's integer-conversion limit error, and keep the value inside
    # SQLite's signed 64-bit range.
    if len(raw_id) > 19:
        raise ApiError("Book id must be a positive integer", 400)
    book_id = int(raw_id)
    if book_id <= 0 or book_id > MAX_SQLITE_INTEGER:
        raise ApiError("Book id must be a positive integer", 400)
    return book_id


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


def _validate_optional_text(data, field_name, label, default, max_length=None):
    value = data.get(field_name)
    if value is None:
        return default
    if not isinstance(value, str):
        raise ApiError(f"{label} must be a string", 400)

    cleaned = value.strip()
    if not cleaned:
        return default
    if max_length is not None and len(cleaned) > max_length:
        raise ApiError(f"{label} must be {max_length} characters or fewer", 400)
    return cleaned


def validate_book_payload(data):
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object", 400)

    title = _validate_required_text(data, "title", "Title", MAX_TITLE_LENGTH)
    author = _validate_required_text(data, "author", "Author", MAX_AUTHOR_LENGTH)
    category = _validate_optional_text(
        data, "category", "Category", "Other", MAX_CATEGORY_LENGTH
    )

    published_year = data.get("published_year")
    if isinstance(published_year, bool) or not isinstance(published_year, int):
        raise ApiError("Published year must be an integer", 400)

    current_year = datetime.now().year
    if published_year < MIN_PUBLISHED_YEAR or published_year > current_year:
        raise ApiError(
            f"Published year must be between {MIN_PUBLISHED_YEAR} and {current_year}",
            400,
        )

    return {
        "title": title,
        "author": author,
        "category": category,
        "published_year": published_year,
    }


def validate_borrow_payload(data):
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object", 400)

    return _validate_required_text(data, "borrower_name", "Borrower name")
