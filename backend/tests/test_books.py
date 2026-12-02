import pytest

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


def test_create_book_persists_and_can_be_retrieved(client):
    payload = {
        "title": "Dune",
        "author": "Frank Herbert",
        "year": 1965,
        "category": "Science Fiction",
    }

    response = client.post("/api/books", json=payload)

    assert response.status_code == 201
    book = response.get_json()["book"]
    assert book["title"] == payload["title"]
    assert book["author"] == payload["author"]
    assert book["year"] == payload["year"]
    assert book["is_available"] is True
    assert client.get("/api/books").get_json()["books"] == [book]

    get_response = client.get(f"/api/books/{book['id']}")
    assert get_response.status_code == 200
    assert get_response.get_json()["book"] == book


def test_create_book_rejects_invalid_payload(client):
    response = client.post(
        "/api/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "year": "1965",
            "category": "Science Fiction",
        },
    )

    assert response.status_code == 400
    assert client.get("/api/books").get_json()["books"] == []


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
            "year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]
    updated_payload = {
        "title": "Dune Messiah",
        "author": "Frank Herbert",
        "year": 1969,
        "category": "Science Fiction",
    }

    response = client.put(f"/api/books/{book_id}", json=updated_payload)

    assert response.status_code == 200
    updated_book = response.get_json()["book"]
    assert updated_book["title"] == updated_payload["title"]
    assert updated_book["year"] == updated_payload["year"]
    assert client.get(f"/api/books/{book_id}").get_json()["book"] == updated_book


def test_update_book_returns_404_for_missing_book(client):
    response = client.put(
        "/api/books/999",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "year": 1965,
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
            "year": 1965,
            "category": "Science Fiction",
        },
    )
    book_id = create_response.get_json()["book"]["id"]

    response = client.put(
        f"/api/books/{book_id}",
        json={
            "title": "Dune Messiah",
            "author": "Frank Herbert",
            "year": "1969",
            "category": "Science Fiction",
        },
    )

    assert response.status_code == 400
    book = client.get(f"/api/books/{book_id}").get_json()["book"]
    assert book["title"] == "Dune"
    assert book["year"] == 1965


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