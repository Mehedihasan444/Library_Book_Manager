from app.database import get_connection
from app.models.book import row_to_book
from app.validators.book_validator import validate_sort_params
from app.errors import ApiError


SORT_EXPRESSIONS = {
    "id": "id",
    "title": "LOWER(title)",
    "author": "LOWER(author)",
    "category": "LOWER(category)",
    "published_year": "published_year",
    "status": "is_borrowed",
}
SORT_DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


def list_books(
    search=None,
    category=None,
    sort_by=None,
    sort_order=None,
    availability=None,
):
    sort_by, sort_order = validate_sort_params(sort_by, sort_order)
    where_clause = " FROM books WHERE 1=1"
    params = []

    if search and search.strip():
        pattern = f"%{search.strip().lower()}%"
        where_clause += " AND (LOWER(title) LIKE ? OR LOWER(author) LIKE ?)"
        params.extend([pattern, pattern])

    if category and category.strip():
        where_clause += " AND category = ?"
        params.append(category.strip())

    if availability == "available":
        where_clause += " AND is_borrowed = 0"
    elif availability == "borrowed":
        where_clause += " AND is_borrowed = 1"

    sort_expr = SORT_EXPRESSIONS[sort_by]
    order_sql = SORT_DIRECTIONS[sort_order]
    query = (
        "SELECT *"
        + where_clause
        + f" ORDER BY {sort_expr} {order_sql}, id DESC"
    )

    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        return {"books": [row_to_book(row) for row in rows]}
    finally:
        conn.close()


def get_book(book_id):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if row is None:
            raise ApiError("Book not found", 404)
        return row_to_book(row)
    finally:
        conn.close()


def create_book(book_data):
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO books (title, author, category, published_year)
            VALUES (?, ?, ?, ?)
            """,
            (
                book_data["title"],
                book_data["author"],
                book_data["category"],
                book_data["published_year"],
            ),
        )
        conn.commit()
        new_id = cursor.lastrowid
    finally:
        conn.close()

    return get_book(new_id)


def _run_update(query, params):
    conn = get_connection()
    try:
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()


def update_book(book_id, book_data):
    get_book(book_id)

    _run_update(
        """
        UPDATE books
        SET title = ?, author = ?, category = ?, published_year = ?
        WHERE id = ?
        """,
        (
            book_data["title"],
            book_data["author"],
            book_data["category"],
            book_data["published_year"],
            book_id,
        ),
    )

    return get_book(book_id)


def delete_book(book_id):
    book = get_book(book_id)
    if book["is_borrowed"]:
        raise ApiError("Cannot delete a borrowed book until it is returned", 409)

    _run_update("DELETE FROM books WHERE id = ?", (book_id,))


def borrow_book(book_id, borrower_name):
    book = get_book(book_id)
    if book["is_borrowed"]:
        raise ApiError("Book is already borrowed", 409)

    # The is_borrowed check in the WHERE clause stops two simultaneous
    # borrow requests from both succeeding.
    updated_rows = _run_update(
        "UPDATE books SET is_borrowed = 1, borrower_name = ? WHERE id = ? AND is_borrowed = 0",
        (borrower_name, book_id),
    )
    if updated_rows == 0:
        raise ApiError("Book is already borrowed", 409)

    return get_book(book_id)



def return_book(book_id):
    book = get_book(book_id)
    if not book["is_borrowed"]:
        raise ApiError("Book is not currently borrowed", 409)

    updated_rows = _run_update(
        "UPDATE books SET is_borrowed = 0, borrower_name = '' WHERE id = ? AND is_borrowed = 1",
        (book_id,),
    )
    if updated_rows == 0:
        raise ApiError("Book is not currently borrowed", 409)

    return get_book(book_id)
