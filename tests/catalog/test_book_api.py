"""Testy endpointów CRUD książek (Lab 1 – uzupełnienie ręcznych testów w Swagger/Postman)."""

import pytest
from rest_framework.test import APIClient

from catalog import repositories


@pytest.fixture(autouse=True)
def fresh_repositories():
    """Każdy test zaczyna od tych samych danych startowych."""
    repositories.reset_repositories()


@pytest.fixture
def client():
    return APIClient()


def new_book(**overrides):
    data = {"title": "Imperium", "author": "Ryszard Kapuściński", "isbn": "TEST-1", "tag_ids": [4]}
    data.update(overrides)
    return data


def test_list_books_returns_seeded_books(client):
    # Act
    response = client.get("/api/books/")

    # Assert
    assert response.status_code == 200
    assert [b["title"] for b in response.json()] == ["Ostatnie życzenie", "Kwestia ceny", "Lalka"]


def test_retrieve_book_existing_id_returns_book_with_tags(client):
    # Act
    response = client.get("/api/books/1/")

    # Assert
    assert response.status_code == 200
    assert response.json()["tags"][0]["name"] == "fantasy"


def test_retrieve_book_unknown_id_returns_404(client):
    # Act
    response = client.get("/api/books/999/")

    # Assert
    assert response.status_code == 404


def test_create_book_valid_data_returns_201_and_audit_fields(client):
    # Act
    response = client.post("/api/books/", new_book(), format="json")

    # Assert
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 4
    assert body["deleted"] is False
    assert body["created_by"] == "00000000-0000-0000-0000-000000000001"
    assert body["updated_at"] is None
    assert [t["name"] for t in body["tags"]] == ["reportaż"]


@pytest.mark.parametrize("missing_field", ["title", "author", "isbn"])
def test_create_book_missing_required_field_returns_400(client, missing_field):
    # Arrange
    data = new_book()
    del data[missing_field]

    # Act
    response = client.post("/api/books/", data, format="json")

    # Assert
    assert response.status_code == 400
    assert missing_field in response.json()


def test_create_book_unknown_tag_returns_400(client):
    # Act
    response = client.post("/api/books/", new_book(tag_ids=[99]), format="json")

    # Assert
    assert response.status_code == 400
    assert "tag_ids" in response.json()


def test_update_book_existing_id_returns_updated_book_with_audit(client):
    # Act
    response = client.put("/api/books/3/", new_book(title="Lalka (wyd. II)", tag_ids=[3]), format="json")

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Lalka (wyd. II)"
    assert body["updated_at"] is not None
    assert body["updated_by"] == "00000000-0000-0000-0000-000000000001"


def test_update_book_unknown_id_returns_404(client):
    # Act
    response = client.put("/api/books/999/", new_book(), format="json")

    # Assert
    assert response.status_code == 404


def test_delete_book_existing_id_hides_book_from_api(client):
    # Act
    delete_response = client.delete("/api/books/2/")

    # Assert
    assert delete_response.status_code == 204
    assert client.get("/api/books/2/").status_code == 404
    assert 2 not in [b["id"] for b in client.get("/api/books/").json()]


def test_delete_book_keeps_record_with_deleted_flag(client):
    # Act
    client.delete("/api/books/2/")

    # Assert – usunięcie jest logiczne: rekord nadal istnieje w repozytorium
    stored = repositories.book_repository._items[2]
    assert stored.deleted is True
