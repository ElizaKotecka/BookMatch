"""Testy modeli katalogu (Lab 1 – dziedziczenie z BaseModel)."""

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from catalog.entities import BaseModel, Book, Tag

AUDIT = {"id": 1, "created_at": datetime.now(timezone.utc), "created_by": uuid4()}


def test_base_model_direct_instantiation_raises_type_error():
    # Act & Assert
    with pytest.raises(TypeError):
        BaseModel(**AUDIT)


@pytest.mark.parametrize("model_class", [Book, Tag])
def test_model_inherits_from_base_model(model_class):
    # Assert
    assert issubclass(model_class, BaseModel)


def test_book_new_instance_has_default_audit_values():
    # Act
    book = Book(**AUDIT, title="Lalka", author="Bolesław Prus", isbn="9788306024326")

    # Assert
    assert book.deleted is False
    assert book.updated_at is None
    assert book.updated_by is None
    assert book.tags == []
