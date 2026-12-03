from datetime import datetime

import pytest

from app.database import get_connection
from app.errors import ApiError
from app.validators.book_validator import validate_sort_params


def test_app_initializes(client):
    assert client.application.testing


def test_get_books_returns_expected_response(client):
    response = client.get("/api/books")

    assert response.status_code == 200
    assert response.get_json() == {"books": []}


def test_get_books_returns_bad_request_for_invalid_sort(client):
    response = client.get("/api/books?sort=unknown")

    assert response.status_code == 400


def test_get_books_filters_by_availability(client):
    payload = {
        "title": "Dune",
        "author": "Frank Herbert",
        "published_year": 1965,
        "category": "Science Fiction",
    }
    available_book = client.post("/api/books", json=payload).get_json()["book"]
    borrowed_book = client.post(
        "/api/books",
        json={**payload, "title": "Dune Messiah"},
    ).get_json()["book"]
    client.post(
        f"/api/books/{borrowed_book['id']}/borrow",
        json={"borrower_name": "Reader"},
    )

    available_response = client.get("/api/books?availability=available")
    borrowed_response = client.get("/api/books?availability=borrowed")

    assert [book["id"] for book in available_response.get_json()["books"]] == [
        available_book["id"]
    ]
    assert [book["id"] for book in borrowed_response.get_json()["books"]] == [
        borrowed_book["id"]
    ]


def test_get_books_rejects_invalid_availability_filter(client):
    response = client.get("/api/books?availability=on-loan")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Availability must be available or borrowed"


def test_create_book_persists_and_can_be_retrieved(client):
    payload = {
        "title": "Dune",
        "author": "Frank Herbert",
        "published_year": 1965,
        "category": "Science Fiction",
    }

    response = client.post("/api/books", json=payload)

    assert response.status_code == 201
    book = response.get_json()["book"]
    assert book["title"] == payload["title"]
    assert book["author"] == payload["author"]
    assert book["published_year"] == payload["published_year"]
    assert book["is_borrowed"] is False
    assert set(book) == {
        "id",
        "title",
        "author",
        "category",
        "published_year",
        "is_borrowed",
        "borrower_name",
        "created_at",
    }
    assert client.get("/api/books").get_json()["books"] == [book]

    get_response = client.get(f"/api/books/{book['id']}")
    assert get_response.status_code == 200
    assert get_response.get_json()["book"] == book


def test_create_book_defaults_category_to_other(client):
    response = client.post(
        "/api/books",
        json={
            "title": "Uncategorized",
            "author": "Test Author",
            "published_year": 2000,
        },
    )

    assert response.status_code == 201
    assert response.get_json()["book"]["category"] == "Other"


@pytest.mark.parametrize("category", [123, []])
def test_create_book_rejects_non_string_category(client, category):
    response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "category": category,
            "published_year": 1965,
        },
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "Category must be a string"}


def test_create_book_rejects_invalid_payload(client):
    response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": "1965",
            "category": "Science Fiction",
        },
    )

    assert response.status_code == 400
    assert client.get("/api/books").get_json()["books"] == []


@pytest.mark.parametrize("year", [1899, datetime.now().year + 1])
def test_create_book_rejects_year_outside_allowed_range(client, year):
    response = client.post(
        "/api/books",
        json={
            "title": "Boundary Book",
            "author": "Test Author",
            "category": "Other",
            "published_year": year,
        },
    )

    assert response.status_code == 400
    assert response.is_json


@pytest.mark.parametrize("year", [1900, datetime.now().year])
def test_create_book_accepts_published_year_boundaries(client, year):
    response = client.post(
        "/api/books",
        json={
            "title": "Boundary Book",
            "author": "Test Author",
            "category": "Other",
            "published_year": year,
        },
    )

    assert response.status_code == 201
    assert response.get_json()["book"]["published_year"] == year


def test_create_book_rejects_missing_published_year(client):
    response = client.post(
        "/api/books",
        json={
            "title": "Boundary Book",
            "author": "Test Author",
            "category": "Other",
        },
    )

    assert response.status_code == 400
    assert response.is_json


def test_create_book_rejects_non_json_form_data(client):
    response = client.post(
        "/api/books",
        data={"title": "Dune"},
        content_type="application/x-www-form-urlencoded",
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Request body must be JSON"


def test_update_book_persists_changes(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]
    updated_payload = {
        "title": "Dune Messiah",
        "author": "Frank Herbert",
        "published_year": 1969,
        "category": "Science Fiction",
    }

    response = client.put(f"/api/books/{book_id}", json=updated_payload)

    assert response.status_code == 200
    updated_book = response.get_json()["book"]
    assert updated_book["title"] == updated_payload["title"]
    assert updated_book["published_year"] == updated_payload["published_year"]
    assert client.get(f"/api/books/{book_id}").get_json()["book"] == updated_book


def test_update_book_returns_404_for_missing_book(client):
    response = client.put(
        "/api/books/999",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )

    assert response.status_code == 404


def test_update_book_rejects_invalid_payload_without_changing_book(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    response = client.put(
        f"/api/books/{book_id}",
        json={
            "title": "Dune Messiah",
            "author": "Frank Herbert",
            "published_year": "1969",
            "category": "Science Fiction",
        },
    )

    assert response.status_code == 400
    book = client.get(f"/api/books/{book_id}").get_json()["book"]
    assert book["title"] == "Dune"
    assert book["published_year"] == 1965


def test_delete_book_removes_it(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    response = client.delete(f"/api/books/{book_id}")

    assert response.status_code == 204
    assert client.get(f"/api/books/{book_id}").status_code == 404
    assert client.get("/api/books").get_json()["books"] == []


def test_delete_book_returns_404_for_missing_book(client):
    response = client.delete("/api/books/999")

    assert response.status_code == 404


def test_delete_book_rejects_borrowed_book(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    with client.application.app_context():
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE books SET is_borrowed = 1, borrower_name = ? WHERE id = ?",
                ("Reader", book_id),
            )
            conn.commit()
        finally:
            conn.close()

    response = client.delete(f"/api/books/{book_id}")

    assert response.status_code == 409
    assert client.get(f"/api/books/{book_id}").get_json()["book"]["is_borrowed"] is True


def test_borrow_book_persists_borrower_and_marks_book_unavailable(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    response = client.post(
        f"/api/books/{book_id}/borrow",
        json={"borrower_name": "Reader"},
    )

    assert response.status_code == 200
    borrowed_book = response.get_json()["book"]
    assert borrowed_book["borrower_name"] == "Reader"
    assert borrowed_book["is_borrowed"] is True

    persisted_book = client.get(f"/api/books/{book_id}").get_json()["book"]
    assert persisted_book["borrower_name"] == "Reader"
    assert persisted_book["is_borrowed"] is True


def test_borrow_book_returns_conflict_if_already_borrowed(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]
    client.post(
        f"/api/books/{book_id}/borrow",
        json={"borrower_name": "Reader"},
    )

    response = client.post(
        f"/api/books/{book_id}/borrow",
        json={"borrower_name": "Another reader"},
    )

    assert response.status_code == 409
    assert client.get(f"/api/books/{book_id}").get_json()["book"][
        "borrower_name"
    ] == "Reader"


def test_borrow_book_returns_not_found_for_missing_book(client):
    response = client.post(
        "/api/books/999/borrow",
        json={"borrower_name": "Reader"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [{}, {"borrower_name": ""}, {"borrower_name": "  "}, {"borrower_name": 123}],
)
def test_borrow_book_rejects_invalid_borrower_name(client, payload):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    response = client.post(f"/api/books/{book_id}/borrow", json=payload)

    assert response.status_code == 400
    book = client.get(f"/api/books/{book_id}").get_json()["book"]
    assert book["is_borrowed"] is False
    assert book["borrower_name"] == ""


def test_return_book_clears_borrower_and_marks_book_available(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]
    borrow_response = client.post(
        f"/api/books/{book_id}/borrow",
        json={"borrower_name": "Reader"},
    )
    assert borrow_response.status_code == 200

    response = client.post(f"/api/books/{book_id}/return")

    assert response.status_code == 200
    returned_book = response.get_json()["book"]
    assert returned_book["is_borrowed"] is False
    assert returned_book["borrower_name"] == ""

    persisted_book = client.get(f"/api/books/{book_id}").get_json()["book"]
    assert persisted_book["is_borrowed"] is False
    assert persisted_book["borrower_name"] == ""


def test_return_book_returns_conflict_if_book_is_not_borrowed(client):
    create_response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "published_year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    response = client.post(f"/api/books/{book_id}/return")

    assert response.status_code == 409
    book = client.get(f"/api/books/{book_id}").get_json()["book"]
    assert book["is_borrowed"] is False
    assert book["borrower_name"] == ""


def test_return_book_returns_not_found_for_missing_book(client):
    response = client.post("/api/books/999/return")

    assert response.status_code == 404


@pytest.mark.parametrize("raw_id", ["9" * 40, "9" * 5000, str(2**63)])
def test_oversized_book_id_returns_400_instead_of_500(client, raw_id):
    valid_payload = {
        "title": "Dune",
        "author": "Frank Herbert",
        "published_year": 1965,
        "category": "Science Fiction",
    }

    responses = [
        client.get(f"/api/books/{raw_id}"),
        client.put(f"/api/books/{raw_id}", json=valid_payload),
        client.delete(f"/api/books/{raw_id}"),
        client.post(
            f"/api/books/{raw_id}/borrow",
            json={"borrower_name": "Reader"},
        ),
        client.post(f"/api/books/{raw_id}/return"),
    ]

    for response in responses:
        assert response.status_code == 400
        assert response.is_json
        assert response.get_json() == {
            "error": "Book id must be a positive integer"
        }


def test_validate_sort_params_uses_safe_defaults():
    assert validate_sort_params() == ("id", "desc")
    assert validate_sort_params("title") == ("title", "asc")


@pytest.mark.parametrize(
    ("sort_by", "sort_order"),
    [("unknown", "asc"), ("title", "sideways")],
)
def test_validate_sort_params_rejects_unsupported_values(sort_by, sort_order):
    with pytest.raises(ApiError):
        validate_sort_params(sort_by, sort_order)