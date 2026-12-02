import seed
from app.database import get_connection


def test_seed_books_populates_empty_database_and_skips_existing_books(
    monkeypatch, tmp_path
):
    database_path = str(tmp_path / "seed.sqlite")
    monkeypatch.setattr(seed.Config, "DATABASE_PATH", database_path)

    seed.seed_books()
    seed.seed_books()

    conn = get_connection(database_path)
    try:
        rows = conn.execute(
            "SELECT title, is_borrowed, borrower_name FROM books ORDER BY id"
        ).fetchall()
    finally:
        conn.close()

    assert len(rows) == len(seed.SAMPLE_BOOKS)
    assert rows[1]["is_borrowed"] == 1
    assert rows[1]["borrower_name"] == "Amina Rahman"
