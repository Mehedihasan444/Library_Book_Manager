def row_to_book(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "author": row["author"],
        "category": row["category"],
        "year": row["published_year"],
        "is_available": not bool(row["is_borrowed"]),
        "borrower_name": row["borrower_name"] or "",
        "created_at": row["created_at"],
    }