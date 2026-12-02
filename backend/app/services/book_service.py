from app.database import get_connection
from app.models.book import row_to_book


SORT_EXPRESSIONS = {
    "id": "id",
    "title": "LOWER(title)",
    "author": "LOWER(author)",
    "category": "LOWER(category)",
    "published_year": "published_year",
    "status": "is_borrowed",
}
SORT_DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


def list_books(search=None, category=None, sort_by="id", sort_order="desc"):
    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if search and search.strip():
        pattern = f"%{search.strip().lower()}%"
        query += " AND (LOWER(title) LIKE ? OR LOWER(author) LIKE ?)"
        params.extend([pattern, pattern])

    if category and category.strip():
        query += " AND category = ?"
        params.append(category.strip())

    sort_expr = SORT_EXPRESSIONS.get(sort_by, "id")
    order_sql = SORT_DIRECTIONS.get(sort_order, "DESC")
    query += f" ORDER BY {sort_expr} {order_sql}, id DESC"

    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        return [row_to_book(row) for row in rows]
    finally:
        conn.close()