from app.config import Config
from app.database import get_connection, init_db

SAMPLE_BOOKS = [
    ("Clean Code", "Robert C. Martin", "Technology", 2008, 0, ""),
    ("The Pragmatic Programmer", "David Thomas", "Technology", 1999, 1, "Amina Rahman"),
    ("To Kill a Mockingbird", "Harper Lee", "Fiction", 1960, 0, ""),
    ("1984", "George Orwell", "Fiction", 1949, 1, "Tariq Islam"),
    ("A Brief History of Time", "Stephen Hawking", "Science", 1988, 0, ""),
    ("The Selfish Gene", "Richard Dawkins", "Science", 1976, 0, ""),
    ("Sapiens", "Yuval Noah Harari", "History", 2011, 0, ""),
    ("Guns, Germs, and Steel", "Jared Diamond", "History", 1997, 0, ""),
    ("Design Patterns", "Erich Gamma", "Technology", 1994, 0, ""),
    ("Atomic Habits", "James Clear", "Other", 2018, 0, ""),
]


def seed_books():
    database_path = Config.DATABASE_PATH
    init_db(database_path)
    conn = get_connection(database_path)
    try:
        count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
        if count > 0:
            print(f"Database already has {count} books. Skipping seed.")
            return

        conn.executemany(
            """
            INSERT INTO books (
                title, author, category, published_year, is_borrowed, borrower_name
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            SAMPLE_BOOKS,
        )
        conn.commit()
        print(f"Seeded {len(SAMPLE_BOOKS)} books into {database_path}.")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_books()
