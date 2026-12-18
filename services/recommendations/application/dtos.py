"""DTO (Data Transfer Object) - to, co zwracamy na zewnątrz (zielona karteczka Read Model: karta książki / pula)."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RecommendationPoolDto:
    pool_id: UUID
    reader_id: UUID
    waiting_book_ids: tuple[UUID, ...]
    liked_book_ids: tuple[UUID, ...]
    can_undo: bool
