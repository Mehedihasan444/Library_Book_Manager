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