"""Repozytoria przechowujące dane w pamięci operacyjnej (Lab 1).

Dane giną po restarcie serwera. W Lab 4 repozytoria zostaną zastąpione
wersją korzystającą z bazy danych.
"""

import threading
from dataclasses import replace
from datetime import datetime, timezone
from typing import Any, Generic, TypeVar
from uuid import UUID

from django.conf import settings

from .entities import BaseModel, Book, Tag

T = TypeVar("T", bound=BaseModel)


def _now() -> datetime:
    return datetime.now(timezone.utc)


class InMemoryRepository(Generic[T]):
    """CRUD na słowniku w pamięci. Usuwanie jest logiczne (flaga `deleted`)."""

    def __init__(self, entity_class: type[T]) -> None:
        self._entity_class = entity_class
        self._lock = threading.Lock()
        self.clear()

    def clear(self) -> None:
        """Usuwa wszystkie dane i zeruje licznik identyfikatorów."""
        self._items: dict[int, T] = {}
        self._next_id = 1

    def list(self) -> list[T]:
        return [item for item in self._items.values() if not item.deleted]

    def get(self, entity_id: int) -> T | None:
        item = self._items.get(entity_id)
        if item is None or item.deleted:
            return None
        return item

    def add(self, user_id: UUID, **fields: Any) -> T:
        with self._lock:
            entity = self._entity_class(
                id=self._next_id,
                created_at=_now(),
                created_by=user_id,
                **fields,
            )
            self._items[entity.id] = entity
            self._next_id += 1
            return entity

    def update(self, entity_id: int, user_id: UUID, **fields: Any) -> T | None:
        with self._lock:
            current = self.get(entity_id)
            if current is None:
                return None
            updated = replace(current, **fields, updated_at=_now(), updated_by=user_id)
            self._items[entity_id] = updated
            return updated

    def delete(self, entity_id: int, user_id: UUID) -> bool:
        return self.update(entity_id, user_id, deleted=True) is not None


# Jedna instancja na cały proces serwera (odpowiednik rejestracji Singleton w .NET).
tag_repository = InMemoryRepository(Tag)
book_repository = InMemoryRepository(Book)


def reset_repositories() -> None:
    """Czyści oba repozytoria i wkłada dane startowe.

    Wywoływana raz przy starcie serwera (na dole pliku) oraz przed każdym testem,
    żeby testy nie wpływały na siebie nawzajem.

    Tytuły, numery ISBN i okładki pochodzą z Open Library (openlibrary.org).
    """
    tag_repository.clear()
    book_repository.clear()
    user_id = settings.SYSTEM_USER_ID

    fantasy = tag_repository.add(user_id, name="fantasy")
    kryminal = tag_repository.add(user_id, name="kryminał")
    klasyka = tag_repository.add(user_id, name="klasyka")
    tag_repository.add(user_id, name="reportaż")

    book_repository.add(
        user_id,
        title="Ostatnie życzenie",
        author="Andrzej Sapkowski",
        isbn="9788375780819",
        publication_year=1993,
        cover_url="https://covers.openlibrary.org/b/id/7360819-M.jpg",
        tags=[fantasy],
    )
    book_repository.add(
        user_id,
        title="Kwestia ceny",
        author="Zygmunt Miłoszewski",
        isbn="9788328072190",
        publication_year=2020,
        cover_url="https://covers.openlibrary.org/b/id/10327999-M.jpg",
        tags=[kryminal],
    )
    book_repository.add(
        user_id,
        title="Lalka",
        author="Bolesław Prus",
        isbn="9788306024326",
        publication_year=1890,
        cover_url="https://covers.openlibrary.org/b/id/912117-M.jpg",
        tags=[klasyka],
    )


reset_repositories()
