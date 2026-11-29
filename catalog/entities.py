"""Modele katalogu książek (Lab 1).

Odpowiedniki klas z zadania:
    BaseModel -> BaseModel
    Product   -> Book
    Category  -> Tag

Na etapie Lab 1 dane są trzymane w pamięci, dlatego modele są zwykłymi
klasami Pythona (dataclass), a nie modelami ORM Django.
"""

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass(kw_only=True)
class BaseModel:
    """Abstrakcyjna klasa bazowa: identyfikacja i pola audytu."""

    id: int
    deleted: bool = False
    created_at: datetime
    created_by: UUID
    updated_at: datetime | None = None
    updated_by: UUID | None = None

    def __new__(cls, *args, **kwargs):
        if cls is BaseModel:
            raise TypeError("BaseModel jest klasą abstrakcyjną – nie można utworzyć jej instancji.")
        return super().__new__(cls)


@dataclass(kw_only=True)
class Tag(BaseModel):
    """Tag opisujący książkę (gatunek, temat), np. „fantasy”, „kryminał”."""

    name: str


@dataclass(kw_only=True)
class Book(BaseModel):
    """Książka w katalogu."""

    title: str
    author: str
    isbn: str
    publication_year: int | None = None
    description: str = ""
    cover_url: str | None = None
    tags: list[Tag] = field(default_factory=list)
